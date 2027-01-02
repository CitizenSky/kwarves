#!/usr/bin/env python3
"""False-alarm rate of the K-dwarf survey search: mirrored and shifted controls on a random sample of searched stars.

Rules fixed in special/evidence_matrix/README.md (step 1) before the first run. Experimental, read only: the
survey state (survey-state branch) is read from a local copy, nothing in production is written.

  run     draw the sample (fixed seed), download each star's light curves, search two controls with the
          unchanged survey search (survey/search.py, version checked), write one JSON per star
  summary count false alarms per star and per radius x period cell with 95 % intervals

For every star, the same light-curve products the survey used are loaded with survey/search.load_product, then
  MIRRORED  flux and SAP mirrored about the normalised baseline (f -> 2 - f): dips become bumps and bumps dips
  SHIFTED   flux, SAP and centroids of every data segment (gap > 2 d) circularly shifted by a random number of
            points; the points within 0.25 d of the junction are removed, so the flux step behaves like a data gap
            (special/hz_deep_search/calibration.shifted_star, applied per product)
Both keep the real noise and systematics and contain no coherent transit signal of the star. Every CANDIDATE signal
in a control is a false alarm; REVIEW signals and single/duo-transit candidates are counted apart. In the shifted
control a real periodic signal can survive inside one segment: a control signal within 1 % of the period (or 2x,
1/2) of a signal of the star's own survey record is counted as SURVIVING_REAL_PERIOD, not as a false alarm.

  python3 special/evidence_matrix/false_alarm_controls.py run --state survey.db --stars 200 --seed 20270101 \
      --workers 3 --out reports/evidence_matrix/false_alarms_pilot
  python3 special/evidence_matrix/false_alarm_controls.py summary reports/evidence_matrix/false_alarms_pilot

Large run (frozen sample, one job of several, resumable; README "Großer Lauf"):
  python3 special/evidence_matrix/false_alarm_controls.py run --sample special/evidence_matrix/data/false_alarm_sample_v1.json.gz \
      --shard 0/16 --minutes 300 --workers 4 --out results_dir
  python3 special/evidence_matrix/false_alarm_controls.py summary results_dir \
      --population special/evidence_matrix/data/population_v1.json --strata-from special/evidence_matrix/data/false_alarm_sample_v1.json.gz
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
import traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'survey'))
sys.path.insert(0, str(REPO / 'main'))

EXPECTED_VERSION = '1.4.0'
SEGMENT_GAP_DAYS = 2.0
JUNCTION_GAP_DAYS = 0.5
PERIOD_MATCH = 0.01
RADIUS_BINS = [0.7, 1.0, 1.5, 2.0, 3.0, 4.0]          # as dashboard/survey-completeness.json
PERIOD_BINS = [0.5, 3.0, 10.0, 30.0, 100.0, 200.0]
CONTROLS = ('MIRRORED', 'SHIFTED')


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


# ------------------------------------------------------------------------------------------ sample

def sample(state: Path, count: int, seed: int) -> list[dict]:
    """Random stars from all searched survey targets (state DONE, any result except NO_DATA), fixed seed."""
    conn = sqlite3.connect(f'file:{state}?mode=ro', uri=True)
    rows = conn.execute("SELECT tic, star, observations, result_status, result FROM targets "
                        "WHERE state='DONE' AND result_status != 'NO_DATA' ORDER BY tic").fetchall()
    conn.close()
    chosen = random.Random(seed).sample(rows, min(count, len(rows)))
    out = []
    for tic, star, obs, status, result in chosen:
        record = json.loads(result or '{}')
        out.append({'tic': int(tic), 'star': json.loads(star), 'observations': json.loads(obs or '[]'),
                    'surveyStatus': status, 'surveyVersion': record.get('version'),
                    'surveySignals': [{k: s.get(k) for k in ('status', 'period', 'epoch', 'duration')}
                                      for s in record.get('signals') or []]})
    return out


# ---------------------------------------------------------------------------------------- controls

def segments(t: np.ndarray) -> list[slice]:
    cuts = np.where(np.diff(t) > SEGMENT_GAP_DAYS)[0] + 1
    bounds = [0, *cuts.tolist(), len(t)]
    return [slice(a, b) for a, b in zip(bounds[:-1], bounds[1:])]


def mirrored(product: dict) -> dict:
    out = {**product, 'flux': 2.0 - product['flux']}
    if 'sap' in product:
        out['sap'] = 2.0 - product['sap']
    return out


def shifted(product: dict, rng: np.random.Generator) -> dict:
    t = product['time']
    keep, junctions = np.ones(len(t), bool), product.setdefault('_junctions', [])
    arrays = {k: product[k].copy() for k in ('flux', 'sap') if k in product}
    centroid = [c.copy() for c in product['centroid']] if product.get('centroid') is not None else None
    for seg in segments(t):
        n = seg.stop - seg.start
        shift = int(rng.integers(1, max(2, n)))
        for k in arrays:
            arrays[k][seg] = np.roll(arrays[k][seg], shift)
        if centroid is not None:
            for c in centroid:
                c[seg] = np.roll(c[seg], shift)
        junction = t[seg.start + shift] if shift < n else t[seg.stop - 1]
        keep[seg] &= np.abs(t[seg] - junction) > JUNCTION_GAP_DAYS / 2
        junctions.append(float(junction))
    out = {**product, 'time': t[keep], **{k: v[keep] for k, v in arrays.items()}}
    out['centroid'] = (centroid[0][keep], centroid[1][keep]) if centroid is not None else None
    return out


def same_period(p: float, q: float) -> bool:
    return any(abs(p - f * q) <= PERIOD_MATCH * f * q for f in (1.0, 2.0, 0.5))


def signals_of(record: dict, own: list[dict], control: str, junctions: list[float]) -> list[dict]:
    """CANDIDATE and REVIEW signals of a control. Diagnostic only (does not change the count): the share of the
    detected events within one day of a shift junction (the junction itself is a 0.5-d gap)."""
    out = []
    for s in record.get('signals') or []:
        if s.get('status') not in ('CANDIDATE', 'REVIEW'):
            continue
        survives = control == 'SHIFTED' and any(o.get('period') and same_period(s['period'], o['period']) for o in own)
        times = [e['time'] for e in s.get('events') or []]
        near = sum(1 for x in times if junctions and min(abs(x - j) for j in junctions) <= 1.0)
        out.append({'status': s['status'], 'survivingRealPeriod': survives, 'epoch': s.get('epoch'),
                    'eventTimes': times, 'eventsNearJunction': near if control == 'SHIFTED' else None,
                    **{k: s.get(k) for k in ('period', 'duration', 'depth', 'snr', 'sde', 'detectedEvents',
                                             'planetRadiusEarth', 'flags')}})
    return out


# -------------------------------------------------------------------------------------------- run

def one(target: dict, cache: str, out_dir: str, seed: int) -> dict:
    import config as C
    import inventory as I
    import search as S
    import tess_sector_lists as L
    tic, star = target['tic'], target['star']
    path = Path(out_dir) / f'TIC_{tic}.json'
    if path.is_file():
        done = json.loads(path.read_text())
        if done.get('status') != 'ERROR':       # a star that failed (e.g. MAST dropped the connection) is tried again
            return done
    folder = Path(cache) / f'TIC_{tic}'
    start = time.monotonic()
    result = {'tic': tic, 'searchVersion': C.VERSION, 'surveyStatus': target['surveyStatus'],
              'surveyVersion': target['surveyVersion'], 'tmag': star.get('tmag'), 'teff': star.get('teff'),
              'rstar': star.get('rstar'), 'distanceLy': star.get('distanceLy'),
              'sectorBin': target.get('sectorBin'), 'source': target.get('source')}
    try:
        products, errors = [], []
        for item in I.product_files(target['observations']):
            try:
                file = folder / item['filename']
                if not file.is_file():
                    try:
                        L.download(item['uri'], file)      # AWS copy first (SPOC, TESS-SPOC), then MAST
                    except Exception:
                        file = I.download(item, folder)     # the survey's own MAST download (QLP is not on AWS)
                products.append(S.load_product(file, tic, star.get('contratio')))
            except Exception as exc:
                errors.append({'sector': item.get('sector'), 'error': str(exc)[:200]})
        result['downloadSeconds'] = round(time.monotonic() - start, 1)
        result.update(sectors=sorted({p['sector'] for p in products}), providers=sorted({p['provider'] for p in products}),
                      productErrors=errors)
        if not products:
            result['status'] = 'NO_PRODUCTS'
        else:
            rng = np.random.default_rng([seed, tic])
            result['controls'] = {}
            for name in CONTROLS:
                t0 = time.monotonic()
                for p in products:
                    p['_junctions'] = []
                data = [mirrored(p) for p in products] if name == 'MIRRORED' else [shifted(p, rng) for p in products]
                junctions = [j for p in products for j in p['_junctions']]
                record = S.search_products(data, star)
                result['controls'][name] = {
                    'status': record.get('status'), 'signals': signals_of(record, target['surveySignals'], name, junctions),
                    'junctions': [round(j, 4) for j in junctions],
                    'single': {k: (record.get('singleTransit') or {}).get(k) for k in ('status', 'flags')},
                    'activityPrewhitened': bool((record.get('activity') or {}).get('prewhitened')),
                    'rotationDays': (record.get('activity') or {}).get('rotationDays'),
                    'seconds': round(time.monotonic() - t0, 1)}
            result['status'] = 'OK'
    except Exception as exc:   # reported, never counted as "no false alarm"
        result.update(status='ERROR', error=str(exc)[:300], trace=traceback.format_exc()[-1500:])
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    result['seconds'] = round(time.monotonic() - start, 1)
    path.write_text(json.dumps(result, indent=1, default=float) + '\n')
    return result


def run(args) -> int:
    import config as C
    if C.VERSION != EXPECTED_VERSION:
        raise SystemExit(f'survey search is {C.VERSION}, the pre-registered run needs {EXPECTED_VERSION}')
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    if args.sample:                      # large run: frozen sample, never survey-state
        frozen = load_sample(args.sample)
        from build_sample import code_hash
        if frozen['searchVersion'] != C.VERSION or frozen['searchCodeSha256'] != code_hash():
            raise SystemExit('search code differs from the frozen sample (version or SHA-256): not mixing versions')
        seed = int(frozen['seed'])
        i, n = (int(x) for x in args.shard.split('/'))
        targets = [t for t in frozen['sample'] if t['tic'] % n == i]
    else:                                # pilot: drawn from the state copy
        seed = args.seed
        targets = sample(args.state, args.stars, seed)
        (out / 'sample.json').write_text(json.dumps({'seed': seed, 'stars': [t['tic'] for t in targets],
                                                     'drawnAt': now(), 'state': str(args.state)}, indent=1) + '\n')
    todo = [t for t in targets if not finished(out / f"TIC_{t['tic']}.json")]
    start = time.monotonic()
    over = lambda: args.minutes is not None and time.monotonic() - start > args.minutes * 60
    done, pending, queue = 0, set(), list(todo)
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        while queue or pending:
            while queue and len(pending) < args.workers and not over():   # budget: no new star after --minutes
                pending.add(ex.submit(one, queue.pop(0), str(args.cache), str(out), seed))
            if not pending:
                break
            finished_now = next(as_completed(pending))
            pending.discard(finished_now)
            r = finished_now.result()
            done += 1
            c = r.get('controls') or {}
            print(f"[{done}/{len(todo)}] TIC {r['tic']}: {r.get('status')} {r.get('seconds')} s "
                  + ' '.join(f"{k}={v['status']}" for k, v in c.items()), flush=True)
    left = sum(1 for t in targets if not finished(out / f"TIC_{t['tic']}.json"))
    (out / f"run_{args.shard.replace('/', 'of')}.json").write_text(json.dumps(
        {'seed': seed, 'shard': args.shard, 'stars': len(targets), 'computedNow': done, 'left': left,
         'workers': args.workers, 'wallMinutes': round((time.monotonic() - start) / 60, 1), 'finishedAt': now()},
        indent=1) + '\n')
    print(f'shard {args.shard}: {len(targets)} stars, {done} computed now, {left} left')
    return 0


def load_sample(path: Path) -> dict:
    import gzip
    with gzip.open(path, 'rt', encoding='utf-8') as f:
        return json.load(f)


def finished(path: Path) -> bool:
    return path.is_file() and json.loads(path.read_text()).get('status') != 'ERROR'


# ---------------------------------------------------------------------------------------- summary

def clopper_pearson(k: int, n: int) -> list[float] | None:
    from scipy.stats import beta
    if n == 0:
        return None
    lo = 0.0 if k == 0 else float(beta.ppf(0.025, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k))
    return [round(lo, 4), round(hi, 4)]


def garwood(k: int, n: int) -> list[float] | None:
    """95 % interval of a Poisson count k per n stars."""
    from scipy.stats import chi2
    if n == 0:
        return None
    lo = 0.0 if k == 0 else chi2.ppf(0.025, 2 * k) / 2
    hi = chi2.ppf(0.975, 2 * k + 2) / 2
    return [round(lo / n, 4), round(hi / n, 4)]


def rates(stars: list[dict], control: str) -> dict:
    n = len(stars)
    cand = [sum(1 for s in r['controls'][control]['signals'] if s['status'] == 'CANDIDATE' and not s['survivingRealPeriod'])
            for r in stars]
    review = [sum(1 for s in r['controls'][control]['signals'] if s['status'] == 'REVIEW' and not s['survivingRealPeriod'])
              for r in stars]
    single = [1 if r['controls'][control]['status'] == 'SINGLE_TRANSIT_CANDIDATE' else 0 for r in stars]
    surviving = sum(1 for r in stars for s in r['controls'][control]['signals'] if s['survivingRealPeriod'])
    k_star = sum(1 for c in cand if c)
    return {'stars': n, 'candidateSignals': sum(cand), 'candidatesPerStar': round(sum(cand) / n, 4) if n else None,
            'candidatesPerStar95': garwood(sum(cand), n),
            'starsWithCandidate': k_star, 'starFraction95': clopper_pearson(k_star, n),
            'reviewSignals': sum(review), 'reviewPerStar95': garwood(sum(review), n),
            'singleTransitCandidates': sum(single), 'singlePerStar95': garwood(sum(single), n),
            'survivingRealPeriod': surviving}


def cells(stars: list[dict], control: str) -> list[dict]:
    sig = [s for r in stars for s in r['controls'][control]['signals']
           if s['status'] == 'CANDIDATE' and not s['survivingRealPeriod']]
    out = []
    for r_lo, r_hi in zip(RADIUS_BINS[:-1], RADIUS_BINS[1:]):
        for p_lo, p_hi in zip(PERIOD_BINS[:-1], PERIOD_BINS[1:]):
            k = sum(1 for s in sig if s.get('planetRadiusEarth') and r_lo <= s['planetRadiusEarth'] < r_hi
                    and p_lo <= s['period'] < p_hi)
            out.append({'radius': [r_lo, r_hi], 'period': [p_lo, p_hi], 'falseAlarms': k,
                        'perStar': round(k / len(stars), 5) if stars else None, 'perStar95': garwood(k, len(stars))})
    outside = len(sig) - sum(c['falseAlarms'] for c in out)
    return out + [{'radius': 'outside 0.7-4 R_earth or unknown', 'falseAlarms': outside}]


def strata(stars: list[dict], control: str) -> dict:
    def source(r):
        p = set(r.get('providers') or [])
        return 'SPOC only' if p == {'SPOC'} else 'with QLP' if 'QLP' in p else 'SPOC/TESS-SPOC'
    def nsec(r):
        n = len(r.get('sectors') or [])
        return '1' if n == 1 else '2-3' if n <= 3 else '4-9' if n <= 9 else '>=10'
    groups = {'source': source, 'sectors': nsec,
              'activity': lambda r: 'active (rotation removed)' if r['controls'][control]['activityPrewhitened'] else 'quiet'}
    out = {}
    for name, key in groups.items():
        buckets: dict[str, list] = {}
        for r in stars:
            buckets.setdefault(key(r), []).append(r)
        out[name] = {k: {kk: v for kk, v in rates(v, control).items()
                         if kk in ('stars', 'candidateSignals', 'candidatesPerStar95', 'starsWithCandidate', 'reviewSignals')}
                     for k, v in sorted(buckets.items())}
    return out


PERIOD_GROUPS = ((0.0, 10.0, '<10 d'), (10.0, 30.0, '10-30 d'), (30.0, float('inf'), '>=30 d'))
MIN_STRATUM = 20            # fewer sample stars: rate of the same sector bin (all sources), then the overall rate
BOOTSTRAP = 2000


def false_alarms(r: dict, control: str, group: str | None = None) -> int:
    return sum(1 for s in r['controls'][control]['signals'] if s['status'] == 'CANDIDATE' and not s['survivingRealPeriod']
               and (group is None or next(g for lo, hi, g in PERIOD_GROUPS if lo <= s['period'] < hi) == group))


def by_period(stars: list[dict], control: str) -> dict:
    return {g: {'falseAlarms': sum(false_alarms(r, control, g) for r in stars),
                'perStar95': garwood(sum(false_alarms(r, control, g) for r in stars), len(stars))}
            for _, _, g in PERIOD_GROUPS}


def expected(stars: list[dict], control: str, population: list[dict], group: str | None) -> float:
    """Post-stratified number of noise false alarms among the stars searched with 1.4.0."""
    total = sum(false_alarms(r, control, group) for r in stars) / len(stars)
    value = 0.0
    for cell in population:
        same = [r for r in stars if r['sectorBin'] == cell['sectorBin'] and r['source'] == cell['source']]
        if len(same) < MIN_STRATUM:
            same = [r for r in stars if r['sectorBin'] == cell['sectorBin']]
        rate = sum(false_alarms(r, control, group) for r in same) / len(same) if len(same) >= MIN_STRATUM else total
        value += cell['stars'] * rate
    return value


def extrapolation(stars: list[dict], control: str, population: list[dict]) -> dict:
    rng = np.random.default_rng(20270102)
    out = {}
    for group in (None, *[g for _, _, g in PERIOD_GROUPS]):
        point = expected(stars, control, population, group)
        boot = [expected([stars[i] for i in rng.integers(0, len(stars), len(stars))], control, population, group)
                for _ in range(BOOTSTRAP)]
        found = sum(c['candidateSignals'] if group is None else c['candidateSignalsByPeriod'][group] for c in population)
        out[group or 'all'] = {'expectedNoiseFalseAlarms': round(point, 1),
                               'expected95': [round(float(np.percentile(boot, 2.5)), 1), round(float(np.percentile(boot, 97.5)), 1)],
                               'candidateSignals140': found,
                               'noiseShare': round(point / found, 3) if found else None,
                               'noiseShare95': [round(float(np.percentile(boot, 2.5)) / found, 3),
                                                round(float(np.percentile(boot, 97.5)) / found, 3)] if found else None}
    return out


def attach_strata(rows: list[dict], source_path: Path | None) -> None:
    """Stratum of each star from its frozen observation list (sample file) or the survey state copy (pilot)."""
    from build_sample import stratum
    missing = [r for r in rows if not r.get('sectorBin')]
    if not missing or source_path is None:
        return
    if source_path.suffix == '.gz':
        obs = {t['tic']: t['observations'] for t in load_sample(source_path)['sample']}
    else:
        import sqlite3
        conn = sqlite3.connect(f'file:{source_path}?mode=ro', uri=True)
        obs = {int(t): json.loads(o or '[]') for t, o in conn.execute('SELECT tic, observations FROM targets')}
        conn.close()
    for r in missing:
        r.update(stratum(obs[r['tic']]))


def summary(args) -> int:
    out = Path(args.out)
    rows = [json.loads(p.read_text()) for p in sorted(out.glob('TIC_*.json'))]
    ok = [r for r in rows if r.get('status') == 'OK']
    attach_strata(ok, args.strata_from)
    drawn = len(load_sample(args.strata_from)['sample']) if args.strata_from and args.strata_from.suffix == '.gz' \
        else len(json.loads((out / 'sample.json').read_text())['stars'])
    res = {'generated': now(), 'starsDrawn': drawn,
           'starsWritten': len(rows), 'status': {s: sum(1 for r in rows if r.get('status') == s) for s in ('OK', 'NO_PRODUCTS', 'ERROR')},
           'surveyStatusOfSample': {s: sum(1 for r in ok if r['surveyStatus'] == s) for s in sorted({r['surveyStatus'] for r in ok})},
           'secondsPerStar': {'median': round(float(np.median([r['seconds'] for r in ok])), 1) if ok else None,
                              'mean': round(float(np.mean([r['seconds'] for r in ok])), 1) if ok else None,
                              'downloadMedian': round(float(np.median([r['downloadSeconds'] for r in ok])), 1) if ok else None},
           'controls': {c: {'rates': rates(ok, c), 'byPeriod': by_period(ok, c), 'cells': cells(ok, c),
                            'strata': strata(ok, c)} for c in CONTROLS}}
    if args.population:
        population = json.loads(args.population.read_text())['strata']
        res['populationStars140'] = sum(c['stars'] for c in population)
        for c in CONTROLS:
            res['controls'][c]['extrapolation140'] = extrapolation(ok, c, population)
    m, s = res['controls']['MIRRORED']['rates'], res['controls']['SHIFTED']['rates']
    a, b = m['candidatesPerStar95'], s['candidatesPerStar95']
    res['controlsAgree'] = bool(a and b and a[0] <= b[1] and b[0] <= a[1])
    (out / 'summary.json').write_text(json.dumps(res, indent=1, ensure_ascii=False) + '\n')
    print(json.dumps({k: v for k, v in res.items() if k != 'controls'}, indent=1, ensure_ascii=False))
    for c in CONTROLS:
        print(c, json.dumps(res['controls'][c]['rates'], ensure_ascii=False))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest='command', required=True)
    p = sub.add_parser('run')
    p.add_argument('--state', type=Path, help='survey state copy (pilot only)')
    p.add_argument('--sample', type=Path, help='frozen sample (large run)')
    p.add_argument('--shard', default='0/1', help='i/N: stars with tic %% N == i (large run)')
    p.add_argument('--minutes', type=float, help='no new star after this many minutes (resumable)')
    p.add_argument('--stars', type=int, default=200)
    p.add_argument('--seed', type=int, default=20270101)
    p.add_argument('--workers', type=int, default=3)
    p.add_argument('--cache', type=Path, default=Path.home() / 'astro_projects' / 'cache' / 'evidence_matrix_lc')
    p.add_argument('--out', required=True)
    p = sub.add_parser('summary')
    p.add_argument('out')
    p.add_argument('--population', type=Path, help='population_v1.json: post-stratified extrapolation to 1.4.0')
    p.add_argument('--strata-from', type=Path, help='frozen sample (.json.gz) or survey state copy for the strata')
    a = ap.parse_args(argv)
    return run(a) if a.command == 'run' else summary(a)


if __name__ == '__main__':
    raise SystemExit(main())
