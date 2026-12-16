#!/usr/bin/env python3
"""Take new survey signals into the candidate matrix (Mac, database/planet_hunter.db).

Survey finds are not shown on their own in the dashboard; they enter the matrix like every other
candidate and are then measured, vetted and coloured by the normal run (run_project_reassessment.py).

Taken over: the strongest periodic signal (CANDIDATE, else REVIEW) of a survey star when
  - the catalogues were checked for the star (survey/data/context_checks.json) and the signal is
    NEW or a new period at a known system (OTHER_SIGNAL_KNOWN); known planets, TOIs and known
    false positives stay out,
  - the star is not in the matrix yet and no manual verdict marks this signal,
  - SPOC, TESS-SPOC or QLP light curves exist (the native reassessment reads these; QLP's systematics-removed
    flux takes the place of PDCSAP, and SPOC/TESS-SPOC are preferred where a sector has both).
Single, duo and multi transits (no periodic signal) take the same route: they enter with the period
hypothesis of the survey's single-transit analysis (single_transit_period) and are then measured, scored
and classified exactly like every other candidate. Nothing downstream treats them differently; a lone
event earns what the shared rules give one event (SIGNAL_NOT_ESTABLISHED -> NEEDS_MORE_DATA).

Default is a dry run that prints what would happen. With --apply:
  1. backups of the database, the manifest and the Gaia cache (database/backups/...),
  2. original light curves into tess_fits/survey/TIC_<tic>/ (where the reassessment looks),
  3. one row per star in candidates_v2 (status RECHECK, spc_class SURVEY_IMPORT), a manifest row and
     the Gaia coordinates; columns are filled only where the table or file has them.
Nothing is written when a required column cannot be filled. Running it twice adds nothing.
Afterwards: python3 main/run_project_reassessment.py
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import shutil
import sqlite3
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

SCRIPTS = Path(__file__).resolve().parents[1]
ROOT = Path(os.environ.get('ASTRO_PROJECT_ROOT', SCRIPTS.parent))
sys.path.insert(0, str(SCRIPTS / 'main'))
sys.path.insert(0, str(SCRIPTS / 'survey'))

DETECTIONS = SCRIPTS / 'survey' / 'data' / 'detections.json'
CONTEXT = SCRIPTS / 'survey' / 'data' / 'context_checks.json'
DB = ROOT / 'database' / 'planet_hunter.db'
MANIFEST = ROOT / 'level0_lichtjahre_10ly_bis_500' / 'manifest_all_candidates_by_distance.csv'
# stars without SPOC/TESS-SPOC/QLP light curves: not asked at MAST again for NO_SPOC_RECHECK_DAYS
# (new file name: the old survey_import_no_spoc.json listed QLP-only stars, which are taken over now)
NO_SPOC = SCRIPTS / 'main' / 'data' / 'survey_import_no_lightcurves.json'
NO_SPOC_RECHECK_DAYS = 30
GAIA_CACHE = SCRIPTS / 'dashboard' / 'gaia_coordinates_cache.csv'
FITS = ROOT / 'tess_fits' / 'survey'
BACKUPS = ROOT / 'database' / 'backups'
IMPORTABLE = ('NEW', 'OTHER_SIGNAL_KNOWN')
SIGNALS = {'CANDIDATE': 0, 'REVIEW': 1}
PROVIDERS = ('SPOC', 'TESS-SPOC', 'QLP')
SPC_CLASS = 'SURVEY_IMPORT'


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def number(value: Any) -> float | None:
    try:
        value = float(value)
    except (TypeError, ValueError):
        return None
    return value if math.isfinite(value) else None


def primary(detection: dict) -> dict | None:
    signals = [s for s in detection.get('signals') or [] if s.get('status') in SIGNALS]
    signals = [s for s in signals if all(number(s.get(k)) for k in ('period', 'epoch', 'duration'))]
    return sorted(signals, key=lambda s: (SIGNALS[s['status']], -(number(s.get('snr')) or 0)))[0] if signals else None


def single_transit_period(single: dict) -> float | None:
    """Period hypothesis for a survey single/duo/multi transit, consistent with the data.

    Single transit: the period inside the allowed ranges (no second transit hidden in the data) closest
    to the period expected from the transit duration. Duo/multi transit: the alias closest to that
    expected period; events without a common period: the expected period itself. Closest is measured in
    log period. None when the survey gave nothing to build a period from.
    """
    info = single.get('period') or {}
    expected = number(info.get('fromDurationDays')) or number((single.get('leadEvent') or {}).get('periodFromDurationDays'))
    aliases = [number(a.get('periodDays')) for a in info.get('aliases') or []]
    aliases = [a for a in aliases if a and a > 0]
    if aliases:
        return min(aliases, key=lambda a: abs(math.log(a / expected))) if expected and expected > 0 else min(aliases)
    if info.get('eventTimes'):
        # events with no common period (NO_CONSISTENT_PERIOD): the lead event with the period its duration implies
        return expected if expected and expected > 0 else None
    ranges = [(number(r[0]), number(r[1])) for r in info.get('allowedRanges') or [] if len(r) == 2]
    ranges = [(a, b) for a, b in ranges if a and b and 0 < a <= b]
    if not ranges:
        low = number(info.get('lowDays')) or number(info.get('minAllowedDays'))
        return low if low and low > 0 else None
    if not expected or expected <= 0:
        return ranges[0][0]
    return min((min(max(expected, a), b) for a, b in ranges), key=lambda p: abs(math.log(p / expected)))


def single_transit_signal(detection: dict) -> dict | None:
    """The survey single-transit result in the shape of a periodic signal (period = hypothesis)."""
    single = detection.get('singleTransit') or {}
    lead = single.get('leadEvent') or {}
    period = single_transit_period(single)
    epoch, duration = number(lead.get('time')), number(lead.get('durationDays'))
    if not (period and epoch and duration and duration > 0):
        return None
    events = len((single.get('period') or {}).get('eventTimes') or []) or (2 if single.get('status') == 'DUO_TRANSIT' else 1)
    return {'status': single.get('status') or 'SINGLE_TRANSIT', 'period': period, 'epoch': epoch, 'duration': duration,
            'depth': number(lead.get('depth')), 'snr': number(lead.get('snr')), 'coveredEvents': events,
            'detectedEvents': events, 'planetRadiusEarth': number(lead.get('planetRadiusEarth')),
            'flags': ['PERIOD_HYPOTHESIS', *(single.get('flags') or [])]}


def catalogue_status(tic: int, period: float, context: dict) -> str:
    """NOT_CHECKED unless the known-planet and TOI catalogues were read for this star."""
    from catalogs import classify
    entry = ((context.get('catalogs') or {}).get('stars') or {}).get(str(tic))
    if not entry or 'knownPlanets' not in entry or 'tois' not in entry:
        return 'NOT_CHECKED'
    return classify(period, entry.get('knownPlanets') or [], entry.get('tois') or [],
                    entry.get('eclipsingBinaries') or [])['status']


def select(detections: list[dict], context: dict, existing: set[int]) -> tuple[list[dict], list[dict]]:
    """(to import, skipped with reason) for the survey detections."""
    from manual_verdicts import find as manual_verdict
    chosen, skipped = [], []
    for detection in detections:
        star = detection.get('star') or {}
        tic = int(star.get('tic') or detection['tic'])
        signal = primary(detection)
        if signal is None and detection.get('singleTransit'):
            signal = single_transit_signal(detection)
        if signal is None:
            reason = 'NO_PERIOD_HYPOTHESIS' if detection.get('singleTransit') else 'NO_PERIODIC_SIGNAL'
        elif tic in existing:
            reason = 'ALREADY_IN_MATRIX'
        elif manual_verdict(tic, signal['period']):
            reason = 'MANUAL_VERDICT'
        else:
            status = catalogue_status(tic, float(signal['period']), context)
            reason = None if status in IMPORTABLE else f'CATALOGUE_{status}'
        if reason:
            skipped.append({'tic': tic, 'reason': reason})
        else:
            chosen.append({'tic': tic, 'star': star, 'signal': signal, 'version': detection.get('version'),
                           'sectors': detection.get('sectors') or [], 'flags': detection.get('flags') or []})
    return chosen, skipped


def row_values(item: dict) -> dict[str, Any]:
    """Values for candidates_v2 by column name (lower case); only existing columns are written."""
    from masterscript_v2 import compute_hz_class
    star, s = item['star'], item['signal']
    teff, rstar, mstar = number(star.get('teff')), number(star.get('rstar')), number(star.get('mstar'))
    depth = number(s.get('depth'))
    radius = number(s.get('planetRadiusEarth')) or (math.sqrt(depth) * rstar * 109.076 if depth and depth > 0 and rstar else None)
    hz = compute_hz_class(teff, rstar, float(s['period']), tic=item['tic'], mass=mstar)
    sectors = len(item['sectors'])
    notes = ';'.join(['SURVEY_IMPORT', f"SURVEY_V{item.get('version') or '?'}", f"SURVEY_{s['status']}",
                      'LOCAL_EVIDENCE_NOT_CONFIRMATION', *[f'SURVEY_FLAG_{f}' for f in s.get('flags') or []]])
    values = {
        'tic': item['tic'], 'gaia_id': str(star['gaiaDr3']) if star.get('gaiaDr3') else None,
        'best_period': float(s['period']), 'transit_time': float(s['epoch']), 'duration': float(s['duration']),
        'depth': depth, 'transit_snr': number(s.get('snr')), 'transit_count': s.get('coveredEvents'),
        'visible_transits': s.get('detectedEvents'), 'planet_radius_earth': radius,
        'teff': teff, 'stellar_radius': rstar, 'stellar_mass': mstar, 'logg': number(star.get('logg')),
        'distance_ly': number(star.get('distanceLy')), 'ra': number(star.get('ra')), 'dec': number(star.get('dec')),
        'tmag': number(star.get('tmag')), 'hz_class': hz, 'hz_status': hz,
        'status': 'RECHECK', 'spc_class': SPC_CLASS, 'notes': notes,
        'sector_count': sectors, 'clean_sector_count': sectors,
        'sector_quality_summary': 'SURVEY;SAP_PDCSAP=UNKNOWN',
        'is_fp': 0, 'fp_oe_flag': 0, 'fp_sec_flag': 0, 'fp_scatter_flag': 0, 'fp_baseline_flag': 0, 'fp_baseline_std_flag': 0,
    }
    return {k: v for k, v in values.items() if v is not None}


def not_yet_present(conn: sqlite3.Connection, items: list[dict]) -> tuple[list[dict], list[dict]]:
    """(stars still missing from candidates_v2, stars already there); also one row per star within items."""
    present = {int(r[0]) for r in conn.execute('SELECT TIC FROM candidates_v2')}
    keep, late = [], []
    for item in items:
        if int(item['tic']) in present:
            late.append(item)
        else:
            present.add(int(item['tic']))
            keep.append(item)
    return keep, late


def insert_rows(conn: sqlite3.Connection, items: list[dict]) -> list[tuple[str, dict]]:
    """Insert statements for candidates_v2. Raises before writing when a required column has no value."""
    columns = conn.execute('PRAGMA table_info(candidates_v2)').fetchall()
    if not columns:
        raise RuntimeError('table candidates_v2 not found')
    by_lower = {c[1].lower(): c for c in columns}
    required = [c[1] for c in columns if c[3] and c[4] is None and not (c[5] and c[2].upper() == 'INTEGER')]
    statements = []
    for item in items:
        values = {by_lower[k][1]: v for k, v in row_values(item).items() if k in by_lower}
        missing = [c for c in required if c not in values]
        if missing:
            raise RuntimeError(f"TIC {item['tic']}: candidates_v2 needs {missing}, which the survey does not provide")
        names = list(values)
        sql = f"INSERT INTO candidates_v2 ({', '.join(names)}) VALUES ({', '.join('?' for _ in names)})"
        statements.append((sql, [values[n] for n in names]))
    return statements


def manifest_rows(path: Path, items: list[dict]) -> tuple[list[str], list[dict]]:
    with path.open(newline='', encoding='utf-8') as handle:
        reader = csv.DictReader(handle)
        header, present = list(reader.fieldnames or []), {int(float(r['TIC'])) for r in reader if r.get('TIC')}
    if 'TIC' not in header:
        raise RuntimeError(f'{path} has no TIC column')
    rows = []
    for item in items:
        if item['tic'] in present:
            continue
        values = {**{k.lower(): v for k, v in row_values(item).items()}, 'tic': item['tic']}
        rows.append({h: values.get(h.lower(), '') for h in header})
    return header, rows


def gaia_rows(path: Path, items: list[dict]) -> list[dict]:
    present = set()
    if path.is_file():
        with path.open(newline='', encoding='utf-8') as handle:
            present = {r['source_id'] for r in csv.DictReader(handle)}
    out = []
    for item in items:
        star = item['star']
        if star.get('gaiaDr3') and str(star['gaiaDr3']) not in present and number(star.get('ra')) is not None:
            out.append({'source_id': str(star['gaiaDr3']), 'ra_deg': star['ra'], 'dec_deg': star['dec'],
                        'parallax_mas': star.get('parallaxMas') or '', 'pmra_masyr': '', 'pmdec_masyr': ''})
    return out


def download_originals(item: dict, folder: Path) -> list[Path]:
    import inventory as I
    observations = [o for o in I.inventory_batch([item['tic']]).get(item['tic'], []) if o.get('provider') in PROVIDERS]
    return [I.download(product, folder / f"TIC_{item['tic']}") for product in I.product_files(observations)]


def backup(paths: list[Path], folder: Path) -> Path:
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    target = folder / f'before-survey-import-{stamp}'
    target.mkdir(parents=True, exist_ok=True)
    for path in paths:
        if not path.is_file():
            continue
        if path.suffix == '.db':
            with sqlite3.connect(f'file:{path}?mode=ro', uri=True) as source, sqlite3.connect(target / path.name) as copy:
                source.backup(copy)
        else:
            shutil.copy2(path, target / path.name)
    return target


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--apply', action='store_true', help='write; without it only a dry run')
    parser.add_argument('--db', type=Path, default=DB)
    parser.add_argument('--manifest', type=Path, default=MANIFEST)
    parser.add_argument('--gaia-cache', type=Path, default=GAIA_CACHE)
    parser.add_argument('--detections', type=Path, default=DETECTIONS)
    parser.add_argument('--context', type=Path, default=CONTEXT)
    parser.add_argument('--fits', type=Path, default=FITS)
    parser.add_argument('--backups', type=Path, default=BACKUPS)
    parser.add_argument('--skip-download', action='store_true', help='light curves are already in --fits')
    parser.add_argument('--workers', type=int, default=4, help='parallel light-curve downloads')
    parser.add_argument('--max', type=int, default=0, help='at most this many signals per run (strongest first; 0 = all)')
    args = parser.parse_args(argv)

    detections = json.loads(args.detections.read_text(encoding='utf-8')).get('detections') or []
    context = json.loads(args.context.read_text(encoding='utf-8')) if args.context.is_file() else {}
    with sqlite3.connect(f'file:{args.db}?mode=ro', uri=True) as conn:
        existing = {int(r[0]) for r in conn.execute('SELECT TIC FROM candidates_v2')}
        chosen, skipped = select(detections, context, existing)
    # stars known to have no readable light curves are skipped until their recheck date
    no_spoc = json.loads(NO_SPOC.read_text()) if NO_SPOC.is_file() else {}
    cutoff = (datetime.now(timezone.utc) - timedelta(days=NO_SPOC_RECHECK_DAYS)).isoformat()
    for item in [c for c in chosen if no_spoc.get(str(c['tic']), '') > cutoff]:
        chosen.remove(item)
        skipped.append({'tic': item['tic'], 'reason': 'NO_SPOC_KNOWN'})
    # cap per run: strongest signals first (CANDIDATE before REVIEW, then SNR); the rest follows next run
    if args.max and len(chosen) > args.max:
        chosen.sort(key=lambda c: (c['signal'].get('status') != 'CANDIDATE', -(number(c['signal'].get('snr')) or 0)))
        for item in chosen[args.max:]:
            skipped.append({'tic': item['tic'], 'reason': 'NEXT_RUN'})
        chosen = chosen[:args.max]
    with sqlite3.connect(f'file:{args.db}?mode=ro', uri=True) as conn:
        insert_rows(conn, chosen)                    # schema check before anything is written
    header, manifest_new = manifest_rows(args.manifest, chosen)
    gaia_new = gaia_rows(args.gaia_cache, chosen)
    reasons: dict[str, int] = {}
    for s in skipped:
        reasons[s['reason']] = reasons.get(s['reason'], 0) + 1
    print(f'{len(chosen)} survey signals to take over, {len(skipped)} left out {reasons}')
    for item in chosen:
        s = item['signal']
        print(f"  TIC {item['tic']}: P={float(s['period']):.4f} d, SNR {number(s.get('snr')) or 0:.1f}, {s['status']}")
    if not args.apply:
        print('dry run - nothing written; add --apply to take them over')
        return 0
    if not chosen:
        return 0

    saved = backup([args.db, args.manifest, args.gaia_cache], args.backups)
    print(f'backups -> {saved}')
    ready, failed = [], []

    def fetch(item):
        try:
            files = [] if args.skip_download else download_originals(item, args.fits)
            if not args.skip_download and not files:
                raise RuntimeError('no SPOC/TESS-SPOC/QLP light curves')
            return item, None
        except Exception as exc:                     # the star is retried next time
            return item, exc

    # downloads wait on MAST; each star has its own folder, so several run at once (results keep their order)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        for item, exc in pool.map(fetch, chosen):
            if exc is None:
                ready.append(item)
            else:
                failed.append({'tic': item['tic'], 'error': f'{type(exc).__name__}: {exc}'})
                print(f"  TIC {item['tic']}: not taken over ({exc})", flush=True)
                if 'no SPOC/TESS-SPOC/QLP' in str(exc):
                    no_spoc[str(item['tic'])] = now()
    NO_SPOC.write_text(json.dumps(no_spoc, indent=0, sort_keys=True) + '\n')
    if not ready:
        print('nothing taken over')
        return 1 if failed else 0
    with sqlite3.connect(args.db, timeout=60) as conn:
        # re-check inside the write transaction: the downloads take up to an hour, and another import may have
        # taken the same stars meanwhile (2026-12-15: 1,076 stars ended up twice in candidates_v2)
        conn.execute('BEGIN IMMEDIATE')
        ready, late = not_yet_present(conn, ready)
        for item in late:
            skipped.append({'tic': item['tic'], 'reason': 'ALREADY_IN_MATRIX'})
        for sql, values in insert_rows(conn, ready):
            conn.execute(sql, values)
        conn.commit()
    if not ready:
        print('nothing taken over: all stars were taken over meanwhile')
        return 0
    _, manifest_new = manifest_rows(args.manifest, ready)
    with args.manifest.open('a', newline='', encoding='utf-8') as handle:
        csv.DictWriter(handle, fieldnames=header).writerows(manifest_new)
    gaia_new = gaia_rows(args.gaia_cache, ready)
    if gaia_new:
        new_file = not args.gaia_cache.is_file()
        with args.gaia_cache.open('a', newline='', encoding='utf-8') as handle:
            writer = csv.DictWriter(handle, fieldnames=['source_id', 'ra_deg', 'dec_deg', 'parallax_mas', 'pmra_masyr', 'pmdec_masyr'])
            if new_file:
                writer.writeheader()
            writer.writerows(gaia_new)
    report = {'importedAtUtc': now(), 'imported': [i['tic'] for i in ready], 'failed': failed, 'skipped': skipped,
              'backups': str(saved)}
    (saved / 'import-report.json').write_text(json.dumps(report, indent=1) + '\n')
    print(f'{len(ready)} taken over into the matrix, {len(failed)} failed. Next: python3 main/run_project_reassessment.py')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
