#!/usr/bin/env python3
"""Target catalogue of the K-dwarf survey: every TIC K dwarf within 500 light years.

Selection (survey/config.py): Teff 3900-5300 K, log g 4.2-5.2 (main sequence), parallax >= 6.523 mas
(<= 500 ly), Tmag <= 13.5, no TIC artefacts/duplicates. The TIC is queried in Teff blocks x declination
bands so that no single query is truncated; every block is checked against a COUNT query, a block that
returns fewer rows than counted fails the build instead of leaving a silent hole in the sky.

Output: survey/data/targets.csv.gz, sorted by distance (nearest first = processing order).
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import math
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as C  # noqa: E402

MAST = 'https://mast.stsci.edu/api/v0/invoke'
FIELDS = ['tic', 'ra', 'dec', 'distanceLy', 'parallaxMas', 'tmag', 'teff', 'logg', 'rstar', 'mstar', 'rho',
          'contratio', 'gaiaDr3', 'priority']


def mast(request: dict, timeout: int = 300, retries: int = 4) -> list[dict]:
    data = urllib.parse.urlencode({'request': json.dumps(request)}).encode()
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(MAST, data=data, timeout=timeout) as response:
                return json.loads(response.read())['data']
        except Exception:
            if attempt == retries - 1:
                raise
            time.sleep(10 * (attempt + 1))
    return []


def block_filters(teff: tuple[float, float], dec: tuple[float, float]) -> list[dict]:
    return [{'paramName': 'Teff', 'values': [{'min': teff[0], 'max': teff[1]}]},
            {'paramName': 'logg', 'values': [{'min': C.LOGG_RANGE[0], 'max': C.LOGG_RANGE[1]}]},
            {'paramName': 'plx', 'values': [{'min': C.MIN_PARALLAX_MAS, 'max': 1e5}]},
            {'paramName': 'Tmag', 'values': [{'min': -5, 'max': C.TMAG_MAX}]},
            {'paramName': 'dec', 'values': [{'min': dec[0], 'max': dec[1]}]}]


def query_block(teff: tuple[float, float], dec: tuple[float, float]) -> list[dict]:
    filters = block_filters(teff, dec)
    expected = mast({'service': 'Mast.Catalogs.Filtered.Tic', 'format': 'json',
                     'params': {'columns': 'COUNT_BIG(*)', 'filters': filters}})[0]['Column1']
    rows = mast({'service': 'Mast.Catalogs.Filtered.Tic', 'format': 'json', 'pagesize': 100000, 'page': 1,
                 'params': {'columns': ','.join(C.TIC_COLUMNS), 'filters': filters}})
    if len(rows) < expected:
        raise RuntimeError(f'TIC block Teff {teff} Dec {dec}: {len(rows)} rows, {expected} expected (truncated)')
    return rows


def _num(value: Any) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def to_target(row: dict) -> dict | None:
    """Normalise a TIC row; boundaries are applied again (inclusive/exclusive edges of the blocks)."""
    if str(row.get('disposition') or '').upper() in {'ARTIFACT', 'DUPLICATE', 'SPLIT'}:
        return None
    teff, logg, plx, tmag = (_num(row.get(k)) for k in ('Teff', 'logg', 'plx', 'Tmag'))
    if None in (teff, logg, plx, tmag):
        return None
    if not (C.TEFF_RANGE[0] <= teff <= C.TEFF_RANGE[1] and C.LOGG_RANGE[0] <= logg <= C.LOGG_RANGE[1]
            and plx >= C.MIN_PARALLAX_MAS and tmag <= C.TMAG_MAX):
        return None
    distance = 1000.0 / plx * C.LY_PER_PC
    return {'tic': int(row['ID']), 'ra': _num(row.get('ra')), 'dec': _num(row.get('dec')),
            'distanceLy': round(distance, 2), 'parallaxMas': plx, 'tmag': tmag, 'teff': teff, 'logg': logg,
            'rstar': _num(row.get('rad')), 'mstar': _num(row.get('mass')), 'rho': _num(row.get('rho')),
            'contratio': _num(row.get('contratio')), 'gaiaDr3': row.get('GAIA') or None}


def build(workers: int = 4) -> list[dict]:
    teff_blocks, low = [], C.TEFF_RANGE[0]
    while low < C.TEFF_RANGE[1]:
        teff_blocks.append((low, min(low + C.TEFF_STEP, C.TEFF_RANGE[1])))
        low += C.TEFF_STEP
    blocks = [(t, d) for t in teff_blocks for d in C.DEC_BANDS]
    targets: dict[int, dict] = {}
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for done, rows in enumerate(pool.map(lambda block: query_block(*block), blocks), 1):
            for row in rows:
                target = to_target(row)
                if target:
                    targets[target['tic']] = target
            print(f'{done}/{len(blocks)} blocks, {len(targets)} targets', flush=True)
    ordered = sorted(targets.values(), key=lambda t: (t['distanceLy'], t['tic']))
    for rank, target in enumerate(ordered, 1):
        target['priority'] = rank
    return ordered


def write(targets: list[dict], path: Path = C.TARGETS_FILE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix('.tmp')
    with gzip.open(tmp, 'wt', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(targets)
    tmp.replace(path)


def read(path: Path = C.TARGETS_FILE) -> list[dict]:
    numeric = {'ra', 'dec', 'distanceLy', 'parallaxMas', 'tmag', 'teff', 'logg', 'rstar', 'mstar', 'rho', 'contratio'}
    with gzip.open(path, 'rt', newline='') as handle:
        rows = []
        for row in csv.DictReader(handle):
            out = {k: (_num(v) if k in numeric else v or None) for k, v in row.items()}
            out['tic'], out['priority'] = int(row['tic']), int(row['priority'])
            rows.append(out)
        return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--output', type=Path, default=C.TARGETS_FILE)
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    targets = build(args.workers)
    write(targets, args.output)
    within = lambda ly: sum(t['distanceLy'] <= ly for t in targets)
    print(f'{len(targets)} K dwarfs <= {C.MAX_DISTANCE_LY:.0f} ly ({within(100)} <= 100 ly, {within(150)} <= 150 ly, '
          f'{within(300)} <= 300 ly) -> {args.output}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
