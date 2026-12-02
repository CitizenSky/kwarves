#!/usr/bin/env python3
"""Check every candidate's transit in TESS full-frame-image (FFI) light curves (TESS-SPOC or QLP).

Targets: candidates whose released sectors exist only as FFI (recheckStatus FFI_DATA_AVAILABLE, sectors
in ffiOnlySectors), or --tic. For each target the best FFI product per sector is downloaded from MAST
into a cache (resumable), and the candidate's transit is measured at its predicted times
(ffi_lightcurves.transit_check). Results go to special/ffi/ffi_results.json; stars whose products did
not change are not recomputed. Report only; no evidence points.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ffi_lightcurves import download, find_ffi_products, load_ffi_product, transit_check  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / 'special' / 'ffi' / 'ffi_results.json'
VERSION = '1.2.0'


def targets(dashboard: Path, tics: list[int] | None) -> list[dict[str, Any]]:
    rows = []
    for candidate in json.loads((dashboard / 'candidates-summary.json').read_text())['candidates']:
        if tics and int(candidate['tic']) not in tics:
            continue
        if not tics and candidate.get('recheckStatus') != 'FFI_DATA_AVAILABLE':
            continue
        path = dashboard / str(candidate.get('detailsPath') or f"candidate-details/TIC_{candidate['tic']}.json")
        detail = json.loads(path.read_text()) if path.is_file() else {}
        native = detail.get('nativeLightcurve') or {}
        metrics = (((detail.get('analysisIntegration') or {}).get('sources') or {}).get('native_v3') or {}).get('metrics') or {}
        if not all(native.get(k) for k in ('period', 'epoch', 'duration')):
            continue
        rows.append({'tic': int(candidate['tic']), 'sectors': candidate.get('ffiOnlySectors') or None,
                     'period': float(native['period']), 'epoch': float(native['epoch']),
                     'duration': float(native['duration']), 'depth': metrics.get('depth')})
    return rows


def contamination(tics: list[int]) -> dict[int, float]:
    """TIC contamination ratio (flux of neighbours / target) for the QLP dilution correction."""
    from ffi_lightcurves import _mast
    ratios: dict[int, float] = {}
    for start in range(0, len(tics), 400):
        rows = _mast({'service': 'Mast.Catalogs.Filtered.Tic', 'format': 'json',
                      'params': {'columns': 'ID,contratio', 'filters': [{'paramName': 'ID', 'values': tics[start:start + 400]}]}})
        for row in rows:
            if row.get('contratio') is not None:
                ratios[int(row['ID'])] = float(row['contratio'])
    return ratios


def compact(check: dict[str, Any]) -> dict[str, Any]:
    keep = ('verdict', 'predictedInData', 'measured', 'detected', 'depth', 'depthError', 'snr', 'expectedDepth',
            'depthRatio', 'timingSearch', 'flags')
    out = {k: check[k] for k in keep if k in check}
    out['events'] = [{'sector': e['sector'], 'time': e['time'], 'depthPpm': round(e['depth'] * 1e6) if e.get('depth') is not None else None,
                      'snr': round(e['snr'], 1) if e.get('snr') is not None else None, 'status': e['status']}
                     for e in check.get('events', [])][:40]
    return out


def cached_products(tic: int, previous: dict[str, Any] | None, cache: Path) -> list[dict[str, Any]] | None:
    """Products of an earlier run that are all still in the cache (offline recomputation)."""
    if not previous or not previous.get('productNames'):
        return None
    folder = cache / f'TIC_{tic}'
    if not all((folder / name).is_file() for name in previous['productNames']):
        return None
    provider = lambda name: 'QLP' if '_qlp_' in name else 'TESS-SPOC'
    return [{'filename': name, 'provider': provider(name), 'uri': None, 'sector': None} for name in previous['productNames']]


def process(target: dict[str, Any], cache: Path, previous: dict[str, Any] | None, offline: bool = False) -> dict[str, Any]:
    tic = target['tic']
    products = cached_products(tic, previous, cache) if offline else None
    if products is None:
        if offline and previous:
            return previous
        products = find_ffi_products(tic, target['sectors'])
    names = sorted(p['filename'] for p in products)
    if previous and previous.get('version') == VERSION and previous.get('productNames') == names and \
            previous.get('ephemeris') == [target['period'], target['epoch'], target['duration']] and \
            previous.get('contamination') == target.get('contratio'):
        return previous
    loaded, errors = [], []
    for product in products:
        try:
            loaded.append(load_ffi_product(download(product, cache / f'TIC_{tic}'), tic))
        except Exception as error:  # an unreadable product is reported, the others are still used
            errors.append({'product': product['filename'], 'error': str(error)})
    # SPOC depths are corrected for neighbour light; QLP light curves are not, so the expected QLP depth
    # is diluted by the TIC contamination ratio. (TESS-SPOC FFI light curves are corrected like SPOC.)
    expected = target['depth']
    contratio = target.get('contratio')
    if expected and contratio and loaded and all(p['provider'] == 'QLP' for p in loaded):
        expected = expected / (1 + contratio)
    check = transit_check(loaded, target['period'], target['epoch'], target['duration'], expected)
    analysed = sorted({p['sector'] for p in loaded})
    return {'tic': tic, 'version': VERSION, 'checkedAt': datetime.now(timezone.utc).isoformat(timespec='seconds'),
            'requestedSectors': target['sectors'], 'analysedSectors': analysed,
            'missingSectors': sorted(set(target['sectors'] or []) - set(analysed)),
            'providers': sorted({p['provider'] for p in loaded}), 'productNames': names, 'productErrors': errors,
            'ephemeris': [target['period'], target['epoch'], target['duration']], 'contamination': contratio,
            **compact(check), 'evidencePoints': 0}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--dashboard', type=Path, default=ROOT / 'dashboard')
    parser.add_argument('--cache', type=Path, default=ROOT.parent / 'ffi_cache')
    parser.add_argument('--results', type=Path, default=RESULTS)
    parser.add_argument('--tic', type=int, nargs='*')
    parser.add_argument('--limit', type=int)
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--offline', action='store_true', help='recompute from cached files only (no MAST queries)')
    args = parser.parse_args()
    selected = targets(args.dashboard, args.tic)[: args.limit] if args.limit else targets(args.dashboard, args.tic)
    if args.offline:
        ratios = {int(k): v.get('contamination') for k, v in (json.loads(args.results.read_text()).get('stars', {}) if args.results.is_file() else {}).items()}
    else:
        ratios = contamination([t['tic'] for t in selected])
    for target in selected:
        target['contratio'] = ratios.get(target['tic'])
    payload = json.loads(args.results.read_text()) if args.results.is_file() else {'schema': 1, 'stars': {}}
    stars = payload.setdefault('stars', {})
    args.results.parent.mkdir(parents=True, exist_ok=True)

    def save():
        payload.update(version=VERSION, generated=datetime.now(timezone.utc).isoformat(timespec='seconds'))
        tmp = args.results.with_suffix('.tmp')
        tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=1, allow_nan=False) + '\n')
        tmp.replace(args.results)

    done = 0
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futures = {pool.submit(process, t, args.cache, stars.get(str(t['tic'])), args.offline): t['tic'] for t in selected}
        for future in as_completed(futures):
            tic = futures[future]
            done += 1
            try:
                stars[str(tic)] = future.result()
                print(f"{done}/{len(selected)} TIC {tic}: {stars[str(tic)]['verdict']}", flush=True)
            except Exception as error:
                print(f'{done}/{len(selected)} TIC {tic}: ERROR {error}', flush=True)
            if done % 10 == 0:
                save()
    save()
    print('FFI check:', dict(Counter(s['verdict'] for s in stars.values())))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
