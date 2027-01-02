#!/usr/bin/env python3
"""Step 2 of the evidence matrix: completeness of the survey search 1.4.0 (prepared, not run without approval).

Rules fixed in special/evidence_matrix/README.md (step 2) before any run. survey/injection_recovery.py is not changed;
its `inject` (box transit) and `recovered` (recovery rule) are reused so the result stays comparable to the production
table.

  freeze   draw the injection stars once from a survey-state copy (NO_SIGNAL, stellar parameters present, not in the
           false-alarm samples) -> data/injection_stars_v1.json.gz
  run      phase A (box transits, search 1.4.0) or phase B (limb-darkened batman transits incl. grazing, same stars
           and draws as A): --phase A|B --shard i/N --minutes M --out DIR
  table    completeness per radius x period cell with 95 % intervals; trials with 0 and with 1-3 transits in the
           data are reported in their own columns

Draws (per star 3, fixed per star: numpy seed [seed, TIC, k]): k = 0 is a broad draw as in production (radius
log-uniform 0.7-4 R_earth, period log-uniform 0.5-200 d); k = 1, 2 are fill draws with period log-uniform 100-200 d
(the cells with the fewest trials). Impact parameter uniform 0-0.8 in phase A (as production) and 0-(1 + k) in phase B.
"""
from __future__ import annotations

import argparse
import gzip
import json
import math
import random
import shutil
import sqlite3
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / 'survey'))
sys.path.insert(0, str(REPO / 'main'))
sys.path.insert(0, str(HERE))

SEARCH_VERSION = '1.4.0'
STARS_FILE = HERE / 'data' / 'injection_stars_v1.json.gz'
LD_TABLE = HERE / 'data' / 'claret2017_tess_ld.csv'     # Claret 2017 (A&A 600, A30), TESS band; must be fetched first
RADIUS_RANGE = (0.7, 4.0)
PERIOD_RANGE = (0.5, 200.0)
FILL_RANGE = (100.0, 200.0)
DRAWS_PER_STAR = 3
RADIUS_BINS = [0.7, 1.0, 1.5, 2.0, 3.0, 4.0]
PERIOD_BINS = [0.5, 3.0, 10.0, 30.0, 100.0, 200.0]
R_EARTH_PER_RSUN = 109.076


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


# ---------------------------------------------------------------------------------------------- freeze

def freeze(args) -> int:
    exclude = set()
    for p in args.exclude:
        if p.suffix == '.gz':
            with gzip.open(p, 'rt') as f:
                exclude |= {t['tic'] for t in json.load(f)['sample']}
        else:
            exclude |= {int(t) for t in json.loads(p.read_text())['stars']}
    conn = sqlite3.connect(f'file:{args.state}?mode=ro', uri=True)
    rows = conn.execute("SELECT tic, star, observations FROM targets WHERE state='DONE' AND result_status='NO_SIGNAL' "
                        "ORDER BY tic").fetchall()
    conn.close()
    pool = [(t, json.loads(s), json.loads(o or '[]')) for t, s, o in rows if int(t) not in exclude]
    pool = [r for r in pool if all(r[1].get(k) for k in ('rstar', 'mstar', 'teff'))]
    chosen = sorted(random.Random(args.seed).sample(pool, min(args.stars, len(pool))), key=lambda r: r[0])
    from build_sample import code_hash
    payload = {'schema': 1, 'generated': now(), 'seed': args.seed, 'stars': len(chosen), 'poolSize': len(pool),
               'searchVersion': SEARCH_VERSION, 'searchCodeSha256': code_hash(),
               'sample': [{'tic': int(t), 'star': s, 'observations': o} for t, s, o in chosen]}
    STARS_FILE.parent.mkdir(exist_ok=True)
    with gzip.open(STARS_FILE, 'wt', encoding='utf-8') as f:
        json.dump(payload, f, separators=(',', ':'))
    print({k: v for k, v in payload.items() if k != 'sample'})
    return 0


# ------------------------------------------------------------------------------------------------ draws

def draw(star: dict, seed: int, k: int, phase: str) -> dict:
    """Same physical draw in phase A and B (same random numbers); B only widens the impact parameter."""
    rng = np.random.default_rng([seed, int(star['tic']), k])
    u = rng.random(4)
    radius = math.exp(math.log(RADIUS_RANGE[0]) + u[0] * math.log(RADIUS_RANGE[1] / RADIUS_RANGE[0]))
    lo, hi = PERIOD_RANGE if k == 0 else FILL_RANGE
    period = math.exp(math.log(lo) + u[1] * math.log(hi / lo))
    rstar, mstar = float(star['rstar']), float(star['mstar'])
    ratio = radius / (rstar * R_EARTH_PER_RSUN)
    impact = u[2] * (0.8 if phase == 'A' else 1.0 + ratio)
    a_rstar = (mstar * (period / 365.25) ** 2) ** (1 / 3) * 215.032 / rstar
    # total duration of a circular orbit; grazing (b > 1 - k) transits are shorter and shallower (phase B model)
    if phase == 'A':     # production formula (survey/injection_recovery.draw), so phase A equals the box method
        central = 13 / 24 * (period / 365.25) ** (1 / 3) * (mstar / rstar ** 3) ** (-1 / 3)
        duration = central * math.sqrt(1 - impact ** 2)
    else:
        arg = math.sqrt(max(0.0, (1 + ratio) ** 2 - impact ** 2)) / a_rstar
        duration = period / math.pi * math.asin(min(1.0, arg))
    return {'drawType': 'broad' if k == 0 else 'fill100-200', 'radiusEarth': radius, 'periodDays': period,
            'impact': impact, 'rp': ratio, 'aRstar': a_rstar, 'durationDays': duration,
            'depth': ratio ** 2, 'phase': float(u[3])}


def limb_darkening(teff: float, logg: float | None) -> tuple[float, float]:
    """Quadratic TESS coefficients from the Claret 2017 table (nearest logg, linear in Teff). No table, no phase B."""
    if not LD_TABLE.is_file():
        raise SystemExit(f'{LD_TABLE.name} missing: phase B needs the Claret 2017 TESS table (VizieR J/A+A/600/A30)')
    import pandas as pd
    t = pd.read_csv(LD_TABLE)
    g = t.iloc[(t.logg - (logg or 4.5)).abs().argsort()].logg.iloc[0]
    t = t[t.logg == g].sort_values('teff')
    return float(np.interp(teff, t.teff, t.u1)), float(np.interp(teff, t.teff, t.u2))


def inject_batman(products: list[dict], trial: dict, u: tuple[float, float]) -> tuple[list[dict], list[float]]:
    import batman
    start = min(float(p['time'][0]) for p in products)
    epoch = start + trial['phase'] * trial['periodDays']
    params = batman.TransitParams()
    params.t0, params.per, params.rp, params.a = epoch, trial['periodDays'], trial['rp'], trial['aRstar']
    params.inc = math.degrees(math.acos(min(1.0, trial['impact'] / trial['aRstar'])))
    params.ecc, params.w, params.limb_dark, params.u = 0.0, 90.0, 'quadratic', list(u)
    out, times = [], set()
    for product in products:
        t = product['time']
        factor = batman.TransitModel(params, t, supersample_factor=7, exp_time=product['cadence_seconds'] / 86400).light_curve(params)
        item = {**product, 'flux': product['flux'] * factor}
        if 'sap' in product:
            item['sap'] = product['sap'] * factor
        out.append(item)
        inside = factor < 1.0
        times |= {round(float(epoch + n * trial['periodDays']), 4)
                  for n in np.unique(np.round((t[inside] - epoch) / trial['periodDays']))}
    trial['epoch'] = epoch
    return out, sorted(times)


# -------------------------------------------------------------------------------------------------- run

def one(entry: dict, seed: int, phase: str, cache: str, out_dir: str) -> dict:
    import inventory as I
    import injection_recovery as R
    import search as S
    import tess_sector_lists as L
    tic, star = entry['tic'], {**entry['star'], 'tic': entry['tic']}
    path = Path(out_dir) / f'TIC_{tic}_{phase}.json'
    if path.is_file():
        return json.loads(path.read_text())
    folder = Path(cache) / f'TIC_{tic}'
    result = {'tic': tic, 'phase': phase, 'searchVersion': SEARCH_VERSION, 'trials': []}
    try:
        products = []
        for item in I.product_files(entry['observations']):
            file = folder / item['filename']
            try:
                if not file.is_file():
                    try:
                        L.download(item['uri'], file)
                    except Exception:
                        file = I.download(item, folder)
                products.append(S.load_product(file, tic, star.get('contratio')))
            except Exception:
                continue
        if not products:
            result['status'] = 'NO_PRODUCTS'
        else:
            u = limb_darkening(float(star['teff']), star.get('logg')) if phase == 'B' else None
            for k in range(DRAWS_PER_STAR):
                trial = draw(star, seed, k, phase)
                if phase == 'A':
                    injected, times = R.inject(products, {**trial, 'durationDays': trial['durationDays']})
                    trial['epoch'] = min(float(p['time'][0]) for p in products) + trial['phase'] * trial['periodDays']
                else:
                    injected, times = inject_batman(products, trial, u)
                record = S.search_products(injected, star)
                trial.update(recovered=R.recovered(record, trial, times), transitsInData=len(times),
                             sectors=len({p['sector'] for p in products}), ld=u)
                result['trials'].append({k2: (round(v, 6) if isinstance(v, float) else v) for k2, v in trial.items()})
            result['status'] = 'OK'
    except SystemExit:
        raise
    except Exception as exc:     # a failed search is not a miss; the star is retried
        result.update(status='ERROR', error=str(exc)[:300])
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    if result['status'] != 'ERROR':
        path.write_text(json.dumps(result, indent=1) + '\n')
    return result


def run(args) -> int:
    import config as C
    from build_sample import code_hash
    with gzip.open(STARS_FILE, 'rt') as f:
        frozen = json.load(f)
    if C.VERSION != SEARCH_VERSION or frozen['searchCodeSha256'] != code_hash():
        raise SystemExit('search code differs from the frozen injection sample: not mixing versions')
    i, n = (int(x) for x in args.shard.split('/'))
    todo = [e for e in frozen['sample'] if e['tic'] % n == i and not (Path(args.out) / f"TIC_{e['tic']}_{args.phase}.json").is_file()]
    Path(args.out).mkdir(parents=True, exist_ok=True)
    start, pending, done = time.monotonic(), set(), 0
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        while todo or pending:
            while todo and len(pending) < args.workers and time.monotonic() - start < args.minutes * 60:
                pending.add(ex.submit(one, todo.pop(0), int(frozen['seed']), args.phase, str(args.cache), args.out))
            if not pending:
                break
            fut = next(as_completed(pending))
            pending.discard(fut)
            r = fut.result()
            done += 1
            print(f"TIC {r['tic']} {args.phase}: {r['status']} " + ' '.join(t['recovered'] for t in r.get('trials', [])), flush=True)
    print(f'phase {args.phase} shard {args.shard}: {done} stars now')
    return 0


# ------------------------------------------------------------------------------------------------ table

def wilson(k: int, n: int) -> list[float] | None:
    if n == 0:
        return None
    z = 1.96
    c = (k + z * z / 2) / (n + z * z)
    h = z * math.sqrt(k * (n - k) / n + z * z / 4) / (n + z * z)
    return [round(max(0.0, c - h), 3), round(min(1.0, c + h), 3)]


def table(args) -> int:
    trials = [t for p in Path(args.out).glob(f'TIC_*_{args.phase}.json') for t in json.loads(p.read_text())['trials']]
    cells = []
    for r_lo, r_hi in zip(RADIUS_BINS[:-1], RADIUS_BINS[1:]):
        for p_lo, p_hi in zip(PERIOD_BINS[:-1], PERIOD_BINS[1:]):
            inside = [t for t in trials if r_lo <= t['radiusEarth'] < r_hi and p_lo <= t['periodDays'] < p_hi]
            main = [t for t in inside if t['transitsInData'] >= 4]
            few = [t for t in inside if 1 <= t['transitsInData'] <= 3]
            found = lambda ts: sum(1 for t in ts if t['recovered'] != 'NONE')
            cells.append({'radius': [r_lo, r_hi], 'period': [p_lo, p_hi],
                          'trials4plus': len(main), 'recovered4plus': found(main), 'fraction4plus95': wilson(found(main), len(main)),
                          'trials1to3': len(few), 'recovered1to3': found(few), 'fraction1to3_95': wilson(found(few), len(few)),
                          'trialsAll': len(main) + len(few), 'fractionAll95': wilson(found(main) + found(few), len(main) + len(few)),
                          'noTransitInData': sum(1 for t in inside if t['transitsInData'] == 0)})
    out = {'generated': now(), 'phase': args.phase, 'searchVersion': SEARCH_VERSION, 'trials': len(trials), 'cells': cells,
           'recovered': {k: sum(1 for t in trials if t['recovered'] == k) for k in ('PERIODIC', 'ALIAS', 'SINGLE', 'NONE')}}
    (Path(args.out) / f'completeness_{args.phase}.json').write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps({k: v for k, v in out.items() if k != 'cells'}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest='command', required=True)
    p = sub.add_parser('freeze')
    p.add_argument('--state', type=Path, required=True)
    p.add_argument('--stars', type=int, default=2000)
    p.add_argument('--seed', type=int, default=20270103)
    p.add_argument('--exclude', type=Path, nargs='*', default=[])
    p = sub.add_parser('run')
    p.add_argument('--phase', choices=('A', 'B'), required=True)
    p.add_argument('--shard', default='0/1')
    p.add_argument('--minutes', type=float, default=300.0)
    p.add_argument('--workers', type=int, default=1)
    p.add_argument('--cache', type=Path, default=Path('work'))
    p.add_argument('--out', required=True)
    p = sub.add_parser('table')
    p.add_argument('--phase', choices=('A', 'B'), required=True)
    p.add_argument('--out', required=True)
    a = ap.parse_args()
    return {'freeze': freeze, 'run': run, 'table': table}[a.command](a)


if __name__ == '__main__':
    raise SystemExit(main())
