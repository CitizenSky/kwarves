#!/usr/bin/env python3
"""Injection and recovery: how complete is the survey search, by planet size and period?

Artificial transits are injected into the real light curves of survey stars that gave no signal, and
the unchanged search (survey/search.py) runs on them. A trial counts as recovered when the search
reports a CANDIDATE or REVIEW signal at the injected period (or twice/half of it: ALIAS) with a
transit at the injected epoch, or a single/duo-transit event at an injected transit time (SINGLE).

  run     inject and search (one job of several: --shard i/N), append trials to --output
  merge   combine the outputs of parallel jobs and write the completeness table

Injection: box-shaped transit, depth (Rp/R*)^2, duration of a circular orbit with a random impact
parameter 0-0.8 around the star (TIC radius and mass), radius log-uniform 0.7-4 R_earth, period
log-uniform 0.5-200 d, random phase. Limb darkening and ingress are ignored, so shallow grazing
transits are slightly easier here than in reality. The completeness table is a property of the
search; it adds no evidence points.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import shutil
import sqlite3
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as C  # noqa: E402

OUTPUT = C.DATA / 'injection_recovery.json'
DASHBOARD = C.ROOT / 'dashboard' / 'survey-completeness.json'
RADIUS_RANGE = (0.7, 4.0)
PERIOD_RANGE = (0.5, 200.0)
RADIUS_BINS = [0.7, 1.0, 1.5, 2.0, 3.0, 4.0]
PERIOD_BINS = [0.5, 3.0, 10.0, 30.0, 100.0, 200.0]
INJECTIONS_PER_STAR = 3
MAX_TRIALS_KEPT = 20000


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def draw(rng: random.Random, star: dict) -> dict[str, float]:
    radius = math.exp(rng.uniform(*map(math.log, RADIUS_RANGE)))
    period = math.exp(rng.uniform(*map(math.log, PERIOD_RANGE)))
    impact = rng.uniform(0.0, 0.8)
    rho = float(star['mstar']) / float(star['rstar']) ** 3
    central = 13 / 24 * (period / 365.25) ** (1 / 3) * rho ** (-1 / 3)
    return {'radiusEarth': radius, 'periodDays': period, 'impact': impact,
            'durationDays': central * math.sqrt(1 - impact ** 2),
            'depth': (radius / (float(star['rstar']) * 109.076)) ** 2, 'phase': rng.random()}


def inject(products: list[dict], trial: dict) -> tuple[list[dict], list[float]]:
    """Products with the transit multiplied in (PDCSAP and SAP alike) and the transit times in the data."""
    start = min(float(p['time'][0]) for p in products)
    epoch = start + trial['phase'] * trial['periodDays']
    out, times = [], set()
    for product in products:
        t = product['time']
        phase = (t - epoch + trial['periodDays'] / 2) % trial['periodDays'] - trial['periodDays'] / 2
        inside = np.abs(phase) < trial['durationDays'] / 2
        factor = np.where(inside, 1 - trial['depth'], 1.0)
        item = {**product, 'flux': product['flux'] * factor}
        if 'sap' in product:             # legacy QLP sectors have no second flux
            item['sap'] = product['sap'] * factor
        out.append(item)
        times |= {round(float(epoch + k * trial['periodDays']), 4) for k in np.unique(np.round((t[inside] - epoch) / trial['periodDays']))}
    trial['epoch'] = epoch
    return out, sorted(times)


def recovered(record: dict, trial: dict, times: list[float]) -> str:
    period, epoch, duration = trial['periodDays'], trial['epoch'], trial['durationDays']
    for signal in record.get('signals') or []:
        if signal.get('status') not in ('CANDIDATE', 'REVIEW'):
            continue
        for factor, label in ((1.0, 'PERIODIC'), (2.0, 'ALIAS'), (0.5, 'ALIAS')):
            if abs(signal['period'] - factor * period) <= 0.01 * factor * period:
                offset = (signal['epoch'] - epoch) % period
                if min(offset, period - offset) <= max(duration, signal['duration']):
                    return label
    single = record.get('singleTransit') or {}
    lead = (single.get('leadEvent') or {}).get('time')
    if single.get('status') in ('SINGLE_TRANSIT', 'DUO_TRANSIT', 'MULTI_TRANSIT') and lead is not None \
            and any(abs(lead - t) <= duration for t in times):
        return 'SINGLE'
    return 'NONE'


def pick_stars(state: Path, shard: tuple[int, int], count: int, seed: int) -> list[tuple[int, dict, list[dict]]]:
    conn = sqlite3.connect(f'file:{state}?mode=ro', uri=True)
    rows = conn.execute("SELECT tic, star, observations FROM targets WHERE state='DONE' AND result_status='NO_SIGNAL' "
                        "AND tic % ? = ?", (shard[1], shard[0])).fetchall()
    conn.close()
    random.Random(seed).shuffle(rows)
    out = []
    for tic, star, obs in rows:
        star = json.loads(star)
        if all(star.get(k) for k in ('rstar', 'mstar', 'teff')):
            out.append((tic, star, json.loads(obs or '[]')))
        if len(out) >= count:
            break
    return out


def run(args) -> int:
    import inventory as I
    import search as S
    shard = tuple(int(x) for x in args.shard.split('/'))
    seed = args.seed if args.seed is not None else int(time.time()) // 86400 * 100 + shard[0]
    rng = random.Random(seed)
    start = time.monotonic()
    trials = []
    for tic, star, observations in pick_stars(args.state, shard, args.stars, seed):
        if time.monotonic() - start > args.minutes * 60:
            break
        folder = args.cache / f'TIC_{tic}'
        try:
            products = []
            for item in I.product_files(observations):
                try:
                    products.append(S.load_product(I.download(item, folder), tic, star.get('contratio')))
                except Exception:
                    continue
        finally:
            shutil.rmtree(folder, ignore_errors=True)
        if not products:
            continue
        for _ in range(args.per_star):
            if time.monotonic() - start > args.minutes * 60:
                break
            trial = draw(rng, star)
            injected, times = inject(products, trial)
            try:
                record = S.search_products(injected, star)
                outcome = recovered(record, trial, times)
            except Exception as exc:  # a failed search is not a miss; it is left out
                print(f'TIC {tic}: search failed ({exc})', flush=True)
                continue
            trials.append({'tic': tic, 'version': C.VERSION, 'tmag': star.get('tmag'), 'rstar': star.get('rstar'),
                           'sectors': len({p['sector'] for p in products}), 'transitsInData': len(times),
                           **{k: round(v, 6) for k, v in trial.items()}, 'recovered': outcome,
                           'activity': (record.get('activity') or {}).get('prewhitened')})
            print(f"TIC {tic}: R={trial['radiusEarth']:.2f} P={trial['periodDays']:.2f} transits={len(times)} -> {outcome}", flush=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps({'schema': 1, 'generated': now(), 'seed': seed, 'trials': trials}, indent=1) + '\n')
    print(f'{len(trials)} injections -> {args.output}')
    return 0


def table(trials: list[dict]) -> list[dict]:
    """Recovered fraction per radius x period bin (periodic, alias or single-transit detection)."""
    cells = []
    for r_lo, r_hi in zip(RADIUS_BINS[:-1], RADIUS_BINS[1:]):
        for p_lo, p_hi in zip(PERIOD_BINS[:-1], PERIOD_BINS[1:]):
            inside = [t for t in trials if r_lo <= t['radiusEarth'] < r_hi and p_lo <= t['periodDays'] < p_hi]
            found = [t for t in inside if t['recovered'] != 'NONE']
            cells.append({'radius': [r_lo, r_hi], 'period': [p_lo, p_hi], 'trials': len(inside), 'recovered': len(found),
                          'fraction': round(len(found) / len(inside), 3) if inside else None})
    return cells


def merge(args) -> int:
    old = json.loads(args.output.read_text()) if args.output.is_file() else {}
    trials = list(old.get('trials') or [])
    for part in args.parts:
        if part.is_file():
            trials += json.loads(part.read_text()).get('trials') or []
    trials = trials[-MAX_TRIALS_KEPT:]
    # a transit that falls entirely into data gaps tells nothing about the search: counted apart
    current = [t for t in trials if t.get('version') == C.VERSION and t.get('transitsInData', 1) > 0]
    outside = sum(1 for t in trials if t.get('version') == C.VERSION and t.get('transitsInData', 1) == 0)
    payload = {'schema': 1, 'generated': now(), 'searchVersion': C.VERSION, 'trials': trials}
    args.output.write_text(json.dumps(payload, indent=1) + '\n')
    summary = {'schema': 1, 'generated': now(), 'searchVersion': C.VERSION, 'trials': len(current),
               'stars': len({t['tic'] for t in current}),
               'recovered': {k: sum(1 for t in current if t['recovered'] == k) for k in ('PERIODIC', 'ALIAS', 'SINGLE', 'NONE')},
               'noTransitInData': outside, 'radiusBins': RADIUS_BINS, 'periodBins': PERIOD_BINS, 'cells': table(current),
               'method': 'Box transits injected into real light curves of survey stars without a signal; '
                         'the unchanged search runs on them. Only trials with at least one transit in '
                         'the data are counted. No limb darkening. Not evidence.'}
    args.dashboard.write_text(json.dumps(summary, ensure_ascii=False, separators=(',', ':')) + '\n')
    print(f'{len(current)} trials of version {C.VERSION} ({len(trials)} kept) -> {args.output}, {args.dashboard}')
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('run')
    p.add_argument('--state', type=Path, default=C.DEFAULT_STATE)
    p.add_argument('--shard', default='0/1')
    p.add_argument('--stars', type=int, default=200)
    p.add_argument('--per-star', type=int, default=INJECTIONS_PER_STAR)
    p.add_argument('--minutes', type=float, default=60.0)
    p.add_argument('--seed', type=int)
    p.add_argument('--cache', type=Path, default=C.DEFAULT_CACHE)
    p.add_argument('--output', type=Path, required=True)
    p = sub.add_parser('merge')
    p.add_argument('parts', type=Path, nargs='*')
    p.add_argument('--output', type=Path, default=OUTPUT)
    p.add_argument('--dashboard', type=Path, default=DASHBOARD)
    args = parser.parse_args(argv)
    return run(args) if args.command == 'run' else merge(args)


if __name__ == '__main__':
    raise SystemExit(main())
