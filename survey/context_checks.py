#!/usr/bin/env python3
"""Gaia DR4 and public archive RVs (DACE) for the survey detections, as for the matrix candidates.

Gaia DR4: the same queries as special/run_all_gaia_dr4.py (DR3 -> DR4 association, gaia_source,
companion solutions, exoplanet candidates, eclipsing binary and Gaia transit context). The survey has
no published DR3 review, so only the DR4 result is shown; epoch astrometry is not run here.
DACE: the same cone search and RV statistics as special/harpsn/dace_rv_crossmatch.py.

Stars not checked yet, or checked more than ``--max-age-days`` ago (default 30: new archive releases),
are queried; ``--refresh`` checks all again. A
service that fails is reported and retried next run, never read as "nothing found". Writes
survey/data/context_checks.json (committed). Neither check adds evidence points.

  python3 survey/context_checks.py [--refresh] [--skip-gaia] [--skip-dace]
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
import traceback
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'special'))
sys.path.insert(0, str(ROOT / 'special' / 'harpsn'))
DETECTIONS = ROOT / 'survey' / 'data' / 'detections.json'
OUTPUT = ROOT / 'survey' / 'data' / 'context_checks.json'
GAIA_BATCH = 75


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def due(entry: dict | None, max_age_days: float, refresh: bool) -> bool:
    if refresh or not entry:
        return True
    checked = datetime.fromisoformat(entry['checkedAtUtc'])
    return datetime.now(timezone.utc) - checked > timedelta(days=max_age_days)


def stars(detections_path: Path) -> list[dict]:
    if not detections_path.is_file():
        return []
    out = []
    for detection in json.loads(detections_path.read_text(encoding='utf-8')).get('detections') or []:
        star = detection.get('star') or {}
        out.append({'tic': int(star.get('tic') or detection['tic']), 'gaia': star.get('gaiaDr3'),
                    'ra': star.get('ra'), 'dec': star.get('dec')})
    return out


def gaia_dr4(targets: list[dict], work: Path, endpoint: str) -> dict[str, dict]:
    """DR4 summary per TIC (TICs without a Gaia DR3 id get GAIA_SOURCE_UNRESOLVED)."""
    import run_all_gaia_dr4 as R
    R.TAP_ENDPOINT = R.ESA_ENDPOINT if endpoint == 'esa' else 'https://gaia.aip.de/tap/sync'
    schema = R.discover_schema(work)
    rows = [{'tic': t['tic'], 'period': None, 'dr3_source_id': str(t['gaia']) if t['gaia'] else None, 'dr3_status': None}
            for t in targets]
    result = {}
    for start in range(0, len(rows), GAIA_BATCH):
        R.process_batch(work, rows[start:start + GAIA_BATCH], start, schema, False)
        for row in rows[start:start + GAIA_BATCH]:
            report = json.loads((work / f"TIC_{row['tic']}" / 'gaia_dr4_review.json').read_text())
            result[str(row['tic'])] = {'checkedAtUtc': now(), 'endpoint': R.TAP_ENDPOINT,
                                       'dr4SourceId': report['dr4_source_id'], 'summary': report['summary']}
    return result


def dace(targets: list[dict]) -> tuple[dict[str, dict], list[dict]]:
    """DACE record per TIC (None = checked, no public data); failures are returned, not stored."""
    from dace_query.spectroscopy import Spectroscopy
    from dace_rv_crossmatch import record_for
    result, failures = {}, []
    for t in targets:
        if t['ra'] is None or t['dec'] is None:
            continue
        try:
            record = record_for(t['tic'], float(t['ra']), float(t['dec']), Spectroscopy)
            result[str(t['tic'])] = {'checkedAtUtc': now(), 'record': record}
        except Exception as exc:  # retried next run
            failures.append({'tic': t['tic'], 'error': f'{type(exc).__name__}: {str(exc)[:160]}'})
    return result, failures


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--detections', type=Path, default=DETECTIONS)
    parser.add_argument('--output', type=Path, default=OUTPUT)
    parser.add_argument('--work', type=Path, help='raw Gaia TAP responses (default: a temporary folder)')
    parser.add_argument('--endpoint', choices=['esa', 'aip'], default='esa')
    parser.add_argument('--refresh', action='store_true', help='check every star again')
    parser.add_argument('--max-age-days', type=float, default=30.0, help='check a star again after this many days')
    parser.add_argument('--skip-gaia', action='store_true')
    parser.add_argument('--skip-dace', action='store_true')
    args = parser.parse_args(argv)
    old = json.loads(args.output.read_text(encoding='utf-8')) if args.output.is_file() else {}
    gaia, rv = dict(old.get('gaiaDr4') or {}), dict(old.get('daceRv') or {})
    targets = stars(args.detections)
    errors = []

    todo = [t for t in targets if due(gaia.get(str(t['tic'])), args.max_age_days, args.refresh)]
    if todo and not args.skip_gaia:
        try:
            with tempfile.TemporaryDirectory() as temp:
                work = args.work or Path(temp)
                work.mkdir(parents=True, exist_ok=True)
                gaia.update(gaia_dr4(todo, work, args.endpoint))
        except Exception as exc:  # archive down: keep what we have, try again next run
            traceback.print_exc()
            errors.append({'service': 'gaia', 'error': f'{type(exc).__name__}: {str(exc)[:300]}'})
    todo = [t for t in targets if due(rv.get(str(t['tic'])), args.max_age_days, args.refresh)]
    if todo and not args.skip_dace:
        try:
            found, failures = dace(todo)
            rv.update(found)
            errors += [{'service': 'dace', **f} for f in failures]
        except ImportError as exc:
            errors.append({'service': 'dace', 'error': f'dace-query not installed: {exc}'})
        except Exception as exc:
            traceback.print_exc()
            errors.append({'service': 'dace', 'error': f'{type(exc).__name__}: {str(exc)[:300]}'})

    payload = {'schema': 1, 'generated': now(), 'errors': errors,
               'note': 'Gaia DR4 and public DACE RVs for survey detections. No evidence points.',
               'gaiaDr4': dict(sorted(gaia.items(), key=lambda kv: int(kv[0]))),
               'daceRv': dict(sorted(rv.items(), key=lambda kv: int(kv[0])))}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, ensure_ascii=False, indent=1, allow_nan=False) + '\n', encoding='utf-8')
    print(f'context checks: {len(targets)} detections, Gaia DR4 {len(gaia)}, DACE {len(rv)}, '
          f'{len(errors)} errors -> {args.output}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
