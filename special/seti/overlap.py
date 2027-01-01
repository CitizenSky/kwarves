#!/usr/bin/env python3
"""SETI module S0: which of our stars were observed by Breakthrough Listen (metadata only, no observation data).

Rules fixed in special/seti/README.md before the run. Reads the public Breakthrough Listen open-data API and the TIC
at MAST; writes catalogue caches to reports/seti/ (outside the repo) and special/seti/results/overlap.csv.

  archive   fetch the file catalogue of the archive with sky-tiling cone searches (cached per tile)
  tic       proper motions of our stars from the TIC (cached)
  overlap   match, group into observations, ON/OFF sequences, occultation windows -> results/overlap.csv
"""
from __future__ import annotations

import argparse
import json
import math
import time
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
CACHE = REPO.parent / 'reports' / 'seti'
API = 'http://seti.berkeley.edu/opendata/api/query-files'
MAST = 'https://mast.stsci.edu/api/v0/invoke'
UA = 'kwarves-seti-s0/1.0'
TILE_RADIUS = 15.0
TILE_STEP = 20.0
TARGET_ARCMIN = 1.0
ONOFF_WINDOW_H = 2.0
RADIO = ('GBT', 'Parkes')
HZ_CLASSES = ('KONSERVATIVE_HZ', 'OPT_HZ_INNEN', 'OPT_HZ_AUSSEN')


def get(url: str, data: bytes | None = None, timeout: float = 300.0) -> bytes:
    req = urllib.request.Request(url, data=data, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


# ------------------------------------------------------------------------------------------ archive

def tiles() -> list[tuple[float, float]]:
    out = [(0.0, 90.0), (0.0, -90.0)]
    for dec in np.arange(-80.0, 80.1, TILE_STEP):
        n = max(1, math.ceil(360.0 * math.cos(math.radians(dec)) / TILE_STEP))
        out += [(round(360.0 * i / n, 3), float(dec)) for i in range(n)]
    return out


SPLIT_AT = 9000             # a query this full may have hit the API cap of 10,000 files
MIN_RADIUS = 0.2


def cone(ra: float, dec: float, radius: float) -> list[dict] | None:
    q = urllib.parse.urlencode({'target': '', 'pos-ra': ra, 'pos-dec': dec, 'pos-rad': radius})
    for attempt in range(3):
        try:
            payload = json.loads(get(f'{API}?{q}'))
            if payload.get('result') == 'success':
                return payload['data']
            print(f'cone {ra},{dec},{radius}: {payload.get("message")}', flush=True)
            return None
        except Exception as exc:
            print(f'cone {ra},{dec},{radius}: {exc} (attempt {attempt + 1})', flush=True)
            time.sleep(30)
    return None


def split(folder: Path, ra: float, dec: float, radius: float) -> None:
    """Cover a cone of `radius` with sub-cones of a third of the radius (grid step r/3 * 1.4 keeps full cover)."""
    sub = radius / 3.0
    step = sub * 1.4
    n = int(math.ceil(radius / step)) + 1
    for i in range(-n, n + 1):
        d = dec + i * step
        if abs(d) > 90:
            continue
        m = int(math.ceil(radius / (step / max(0.05, math.cos(math.radians(d)))))) + 1
        for j in range(-m, m + 1):
            r = (ra + j * step / max(0.05, math.cos(math.radians(d)))) % 360
            if sep_arcmin(ra, dec, r, d) / 60.0 > radius + sub:
                continue
            path = folder / f'sub_{r:08.4f}_{d:+08.4f}_{sub:.3f}.json'
            if path.is_file():
                data = json.loads(path.read_text())
            else:
                data = cone(round(r, 4), round(d, 4), sub)
                if data is None:
                    print(f'sub-cone {r:.3f},{d:.3f},{sub:.3f}: not reachable, left out', flush=True)
                    continue
                path.write_text(json.dumps(data))
                time.sleep(1)
            print(f'sub-cone {r:.3f},{d:.3f} r={sub:.3f}: {len(data)} files', flush=True)
            if len(data) >= SPLIT_AT and sub > MIN_RADIUS:
                split(folder, r, d, sub)
            elif len(data) >= SPLIT_AT:
                print(f'sub-cone {r:.3f},{d:.3f}: still {len(data)} files at the smallest radius (may be capped)', flush=True)


def archive(args) -> int:
    folder = CACHE / 'archive'
    folder.mkdir(parents=True, exist_ok=True)
    grid = tiles()
    for i, (ra, dec) in enumerate(grid, 1):
        path = folder / f'tile_{ra:07.3f}_{dec:+06.1f}.json'
        if path.is_file():
            continue
        q = urllib.parse.urlencode({'target': '', 'pos-ra': ra, 'pos-dec': dec, 'pos-rad': TILE_RADIUS})
        for attempt in range(3):
            try:
                payload = json.loads(get(f'{API}?{q}'))
                break
            except Exception as exc:
                print(f'tile {ra},{dec}: {exc} (attempt {attempt + 1})', flush=True)
                time.sleep(30)
        else:
            print(f'tile {ra},{dec}: not reachable, left out', flush=True)
            continue
        if payload.get('result') != 'success':
            print(f'tile {ra},{dec}: {payload.get("message")}', flush=True)
            continue
        path.write_text(json.dumps(payload['data']))
        print(f'[{i}/{len(grid)}] tile {ra},{dec}: {len(payload["data"])} files', flush=True)
        time.sleep(2)
    # the API returns at most 10,000 files per query: dense tiles are split into smaller cones, recursively
    for p in sorted(folder.glob('tile_*.json')):
        if len(json.loads(p.read_text())) >= SPLIT_AT:
            _, ra, dec = p.stem.split('_')
            split(folder, float(ra), float(dec), TILE_RADIUS)
    files = {}
    for p in folder.glob('*.json'):
        for f in json.loads(p.read_text()):
            files[f['id']] = f
    out = CACHE / 'archive_files.json'
    out.write_text(json.dumps(list(files.values())))
    print(f'{len(files)} unique files from {len(list(folder.glob("tile_*.json")))} of {len(grid)} tiles -> {out}')
    return 0


# ---------------------------------------------------------------------------------------------- stars

def our_stars() -> pd.DataFrame:
    s = json.loads((REPO / 'dashboard' / 'candidates-summary.json').read_text())['candidates']
    rows = []
    for c in s:
        if c.get('investigationStatus') not in ('ACTIVE', 'COMPLETED_CONFIRMED'):
            continue
        rows.append({'tic': int(c['tic']), 'ra': c.get('raDeg'), 'dec': c.get('decDeg'), 'distanceLy': c.get('distance'),
                     'hz': c.get('hz'), 'status': c.get('investigationStatus'), 'period': c.get('signalPeriodDays') or c.get('period'),
                     'planets': ';'.join(c.get('cataloguePlanetNames') or []), 'detailsPath': c.get('detailsPath'),
                     'sectors': c.get('observedSectors')})
    return pd.DataFrame(rows)


def tic(args) -> int:
    stars = our_stars()
    out = CACHE / 'tic_pm.csv'
    done = pd.read_csv(out) if out.is_file() else pd.DataFrame(columns=['ID', 'ra', 'dec', 'pmRA', 'pmDEC'])
    todo = sorted(set(stars.tic) - set(done.ID.astype(int)))
    rows = [done]
    for i in range(0, len(todo), 100):      # 500 IDs per request were dropped by MAST
        ids = todo[i:i + 100]
        req = {'service': 'Mast.Catalogs.Filtered.Tic', 'format': 'json', 'pagesize': 1000,
               'params': {'columns': 'ID,ra,dec,pmRA,pmDEC', 'filters': [{'paramName': 'ID', 'values': [str(t) for t in ids]}]}}
        for attempt in range(4):
            try:
                data = json.loads(get(MAST, urllib.parse.urlencode({'request': json.dumps(req)}).encode()))['data']
                break
            except Exception as exc:
                print(f'MAST: {exc} (attempt {attempt + 1})', flush=True)
                time.sleep(20)
        else:
            print('MAST not reachable, stopping; cached part kept', flush=True)
            break
        rows.append(pd.DataFrame(data)[['ID', 'ra', 'dec', 'pmRA', 'pmDEC']])
        print(f'TIC {i + len(ids)}/{len(todo)}', flush=True)
        time.sleep(1)
    pd.concat(rows).drop_duplicates('ID').to_csv(out, index=False)
    print(f'-> {out}')
    return 0


# --------------------------------------------------------------------------------------------- overlap

def fwhm_arcmin(telescope: str, freq_mhz: float) -> float | None:
    f = freq_mhz / 1000.0 if freq_mhz else None
    if not f:
        return None
    return 12.6 / f if telescope == 'GBT' else 14.1 * 1.4 / f if telescope == 'Parkes' else None


def band(telescope: str, freq_mhz: float) -> str:
    f = (freq_mhz or 0) / 1000.0
    if telescope == 'APF':
        return 'optical'
    for name, lo, hi in (('L', 1.0, 2.0), ('S', 2.0, 4.0), ('C', 4.0, 8.0), ('X', 8.0, 12.0), ('Ku', 12.0, 18.0)):
        if lo <= f < hi:
            return name
    return f'{f:.2f} GHz'


def sep_arcmin(ra1, dec1, ra2, dec2):
    r1, d1, r2, d2 = map(np.radians, (ra1, dec1, ra2, dec2))
    c = np.sin(d1) * np.sin(d2) + np.cos(d1) * np.cos(d2) * np.cos(r1 - r2)
    return np.degrees(np.arccos(np.clip(c, -1, 1))) * 60.0


def propagate(ra, dec, pmra, pmdec, mjd):
    """J2000 TIC position to the observation epoch (proper motion in mas/yr; linear, fine for decades)."""
    years = (mjd - 51544.5) / 365.25
    pmra, pmdec = np.nan_to_num(pmra), np.nan_to_num(pmdec)
    d = dec + pmdec * years / 3.6e6
    r = ra + pmra * years / 3.6e6 / np.cos(np.radians(dec))
    return r, d


def overlap(args) -> int:
    files = pd.DataFrame(json.loads((CACHE / 'archive_files.json').read_text()))
    files['band'] = [band(t, f) for t, f in zip(files.telescope, files.center_freq)]
    stars = our_stars().merge(pd.read_csv(CACHE / 'tic_pm.csv').rename(columns={'ID': 'tic', 'ra': 'ticRa', 'dec': 'ticDec'}),
                              on='tic', how='left')
    stars['ra0'] = stars.ticRa.fillna(stars.ra)
    stars['dec0'] = stars.ticDec.fillna(stars.dec)
    fr, fd = np.radians(files.ra.values), np.radians(files.decl.values)
    fxyz = np.c_[np.cos(fd) * np.cos(fr), np.cos(fd) * np.sin(fr), np.sin(fd)]
    hits = []
    for s in stars.itertuples():
        r, d = np.radians(s.ra0), np.radians(s.dec0)
        v = np.array([np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)])
        near = np.where(fxyz @ v > math.cos(math.radians(0.5)))[0]   # 30' pre-selection
        for i in near:
            f = files.iloc[i]
            ra_t, dec_t = propagate(s.ra0, s.dec0, s.pmRA, s.pmDEC, f.mjd)
            sep = float(sep_arcmin(ra_t, dec_t, f.ra, f.decl))
            half = (fwhm_arcmin(f.telescope, f.center_freq) or 0) / 2
            kind = 'TARGET' if sep <= TARGET_ARCMIN else 'IN_BEAM' if sep <= half else None
            if kind:
                hits.append({'tic': s.tic, 'kind': kind, 'sepArcmin': round(sep, 2), 'fileId': int(f.id), 'target': f.target,
                             'telescope': f.telescope, 'band': f.band, 'centerFreqMHz': f.center_freq, 'mjd': f.mjd,
                             'fileType': f.file_type, 'sizeBytes': int(f['size'] or 0), 'url': f.url,
                             'pmKnown': bool(np.isfinite(s.pmRA) and np.isfinite(s.pmDEC))})
    h = pd.DataFrame(hits)
    h.to_csv(CACHE / 'file_hits.csv', index=False)
    print(f'{len(h)} file hits for {h.tic.nunique() if len(h) else 0} stars')
    obs = observations(h, files, stars)
    out = HERE / 'results'
    out.mkdir(exist_ok=True)
    obs.to_csv(out / 'overlap.csv', index=False)
    report = summarise(obs)
    (out / 'overlap_summary.json').write_text(json.dumps(report, indent=1, ensure_ascii=False) + '\n')
    print(json.dumps(report, indent=1, ensure_ascii=False))
    return 0


SCAN_MINUTES = 5.0          # Breakthrough Listen cadence scans are 5 min (Price et al. 2020); the archive has no exposure


def scans(frame: pd.DataFrame) -> pd.DataFrame:
    """One row per pointing in time (files of several compute nodes or resolutions within 1 min collapse)."""
    f = frame.sort_values('mjd').copy()
    f['scan'] = (f.mjd.diff().fillna(1) * 1440 > 1.0).cumsum()
    return f.groupby('scan').agg(mjd=('mjd', 'min'), target=('target', 'first')).reset_index(drop=True)


def onoff(on_target: str, window: pd.DataFrame) -> tuple[int, int, bool, tuple[float, float]]:
    """ON/OFF scans around an observation; complete when >= 3 ON scans each followed by an OFF scan. Also returns
    the time span from the first ON scan to the end of the OFF scan after the last ON scan (the cadence itself)."""
    seq = scans(window)
    labels = ['ON' if t == on_target else 'OFF' for t in seq.target]
    on, off = labels.count('ON'), labels.count('OFF')
    transitions = sum(1 for a, b in zip(labels, labels[1:]) if a == 'ON' and b == 'OFF')
    idx = [i for i, l in enumerate(labels) if l == 'ON']
    if not idx:
        return on, off, False, (0.0, 0.0)
    last = min(idx[-1] + 1, len(seq) - 1)
    span = (float(seq.mjd.iloc[idx[0]]), float(seq.mjd.iloc[last]) + SCAN_MINUTES / 1440)
    return on, off, transitions >= 3, span


def fine(url: str, file_type: str) -> bool:
    """Product for a narrow-band (Doppler drift) search: high frequency resolution HDF5 (.0000) or filterbank."""
    return '.0000.' in str(url) or str(file_type).lower() == 'filterbank'


NASA_TAP = 'https://exoplanetarchive.ipac.caltech.edu/TAP/sync'


def nasa_ephemeris(planet: str) -> dict | None:
    """Default solution of a confirmed planet (NASA Exoplanet Archive, ps): period, mid-transit time, errors."""
    q = ("select pl_orbper,pl_orbpererr1,pl_tranmid,pl_tranmiderr1,pl_trandur from ps where default_flag=1 "
         f"and pl_name='{planet}'")
    try:
        rows = json.loads(get(NASA_TAP + '?' + urllib.parse.urlencode({'query': q, 'format': 'json'}), timeout=120))
    except Exception:
        return None
    return rows[0] if rows and rows[0].get('pl_tranmid') else None


def occultation(star, mjd_start: float, mjd_end: float) -> dict:
    """Secondary-eclipse window (planet behind the star) for a circular orbit, with the pre-registered uncertainty.
    Confirmed planets use the NASA Exoplanet Archive ephemeris, own candidates the pre-registered estimate."""
    if star.status == 'COMPLETED_CONFIRMED' and star.planets:
        e = nasa_ephemeris(str(star.planets).split(';')[0])
        if e and e.get('pl_orbpererr1') is not None and e.get('pl_tranmiderr1') is not None:
            period, t14 = float(e['pl_orbper']), float(e['pl_trandur']) / 24.0
            epoch_mjd = float(e['pl_tranmid']) - 2400000.5
            sigma_t0, sigma_p = float(e['pl_tranmiderr1']), float(e['pl_orbpererr1'])
            return window(epoch_mjd, period, t14, sigma_t0, sigma_p, mjd_start, mjd_end, 'NASA Exoplanet Archive (ps, default)')
    try:
        detail = json.loads((REPO / 'dashboard' / star.detailsPath).read_text())
        epoch_btjd = float(detail['nativeLightcurve']['epoch'])
        t14 = float(detail.get('durationHours') or detail['nativeLightcurve']['duration'] * 24) / 24.0
        period = float(star.period)
    except Exception:
        return {'occultation': 'NO_EPHEMERIS'}
    epoch_mjd = epoch_btjd + 2457000.0 - 2400000.5          # BTJD -> MJD (barycentric correction < 9 min ignored)
    sectors = star.sectors or []
    cycles = max(1.0, (max(sectors) - min(sectors)) * 27.4 / period) if sectors else 1.0
    sigma_t0, sigma_p = t14 / 4.0, t14 / (2.0 * cycles)
    return window(epoch_mjd, period, t14, sigma_t0, sigma_p, mjd_start, mjd_end, 'own estimate (pre-registered)')


def window(epoch_mjd, period, t14, sigma_t0, sigma_p, mjd_start, mjd_end, source) -> dict:
    mid = (mjd_start + mjd_end) / 2
    n = round((mid - epoch_mjd) / period - 0.5)
    centre = epoch_mjd + (n + 0.5) * period
    sigma = math.hypot(sigma_t0, abs(n) * sigma_p)
    overlap_days = max(0.0, min(mjd_end, centre + t14 / 2) - max(mjd_start, centre - t14 / 2))
    usable = sigma < t14
    return {'occultation': 'IN_WINDOW' if usable and overlap_days > 0 else 'OUTSIDE' if usable else 'UNCERTAIN',
            'occultationCentreMjd': round(centre, 4), 'occultationSigmaH': round(sigma * 24, 2), 't14H': round(t14 * 24, 2),
            'cyclesSinceEpoch': int(n), 'ephemeris': source}


def observations(h: pd.DataFrame, files: pd.DataFrame, stars: pd.DataFrame) -> pd.DataFrame:
    if h.empty:
        return pd.DataFrame()
    by_star = stars.set_index('tic')
    h = h.copy()
    h['day'] = np.floor(h.mjd).astype(int)
    rows = []
    for (tic, tel, bnd, day, kind), g in h.groupby(['tic', 'telescope', 'band', 'day', 'kind']):
        target = g.target.mode().iloc[0]
        t0, t1 = g.mjd.min(), g.mjd.max()
        w = files[(files.telescope == tel) & (files.band == bnd)
                  & (files.mjd >= t0 - ONOFF_WINDOW_H / 24) & (files.mjd <= t1 + ONOFF_WINDOW_H / 24)]
        on, off, complete, span = onoff(target, w) if tel in RADIO else (len(scans(g)), 0, False, (t0, t1))
        # files of the cadence: ON scans of this target and the OFF scans between and right after them (other
        # targets of the same session); other beams or projects at the same time are not counted
        inside = w[(w.mjd >= span[0] - 0.5 / 1440) & (w.mjd <= span[1])]
        off_targets = set(scans(inside).target) - {target}
        cadence = inside[inside.target.isin(off_targets | {target})]
        s = by_star.loc[tic]
        row = {'tic': tic, 'kind': kind, 'status': s.status, 'planets': s.planets, 'distanceLy': s.distanceLy, 'hz': s.hz,
               'telescope': tel, 'band': bnd, 'centerFreqMHz': round(float(g.centerFreqMHz.median()), 1),
               'mjdStart': round(t0, 5), 'mjdEnd': round(t1 + SCAN_MINUTES / 1440, 5),
               'date': pd.Timestamp(t0 + 2400000.5 - 2440587.5, unit='D').strftime('%Y-%m-%d'),
               'onScans': on, 'offScans': off, 'durationMinEstimate': on * SCAN_MINUTES, 'completeOnOff': complete,
               'target': target, 'minSepArcmin': float(g.sepArcmin.min()), 'pmKnown': bool(g.pmKnown.all()),
               'fileTypes': ';'.join(sorted(set(g.fileType))), 'files': len(g), 'sizeGB': round(g.sizeBytes.sum() / 1e9, 2),
               'fineSizeGB': round(sum(b for b, u, t in zip(g.sizeBytes, g.url, g.fileType) if fine(u, t)) / 1e9, 2),
               'cadenceFineSizeGB': round(sum(b for b, u, t in zip(cadence['size'], cadence.url, cadence.file_type) if fine(u, t)) / 1e9, 2),
               'smallestFileGB': round(g.sizeBytes.min() / 1e9, 3), 'exampleUrl': g.url.iloc[0]}
        row.update(occultation(s, t0, t1 + SCAN_MINUTES / 1440) if s.period else {'occultation': 'NO_PERIOD'})
        rows.append(row)
    return pd.DataFrame(rows).sort_values(['tic', 'mjdStart'])


def summarise(obs: pd.DataFrame) -> dict:
    if obs.empty:
        return {'stars': 0}
    radio = obs[obs.telescope.isin(RADIO)]
    usable = radio[radio.completeOnOff]
    hz = lambda f: int(f[f.hz.isin(HZ_CLASSES)].tic.nunique())
    return {'starsAny': int(obs.tic.nunique()), 'starsRadio': int(radio.tic.nunique()),
            'starsRadioTarget': int(radio[radio.kind == 'TARGET'].tic.nunique()),
            'starsRadioInBeamOnly': int(radio.tic.nunique() - radio[radio.kind == 'TARGET'].tic.nunique()),
            'starsOptical': int(obs[obs.telescope == 'APF'].tic.nunique()),
            'starsCompleteOnOff': int(usable.tic.nunique()), 'starsCompleteOnOffHz': hz(usable),
            'starsCompleteOnOffConfirmed': int(usable[usable.status == 'COMPLETED_CONFIRMED'].tic.nunique()),
            'observationsRadio': int(len(radio)), 'observationsCompleteOnOff': int(len(usable)),
            'occultationsInWindow': int((usable.occultation == 'IN_WINDOW').sum()),
            'occultation': usable.occultation.value_counts().to_dict(),
            'bands': radio.band.value_counts().to_dict(), 'telescopes': radio.telescope.value_counts().to_dict(),
            'sizeGBRadioAll': round(float(radio.sizeGB.sum()), 1), 'fineSizeGBComplete': round(float(usable.fineSizeGB.sum()), 1),
            'cadenceFineSizeGBComplete': round(float(usable.cadenceFineSizeGB.sum()), 1),
            'stopRule': 'continue' if usable.tic.nunique() >= 10 else 'stop (< 10 stars with usable data)'}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest='command', required=True)
    for name in ('archive', 'tic', 'overlap'):
        sub.add_parser(name)
    a = ap.parse_args()
    return {'archive': archive, 'tic': tic, 'overlap': overlap}[a.command](a)


if __name__ == '__main__':
    raise SystemExit(main())
