#!/usr/bin/env python3
"""Freeze the sample of the large false-alarm run (step 1) and the population weights for the extrapolation.

Rules fixed in special/evidence_matrix/README.md ("Großer Lauf") before the run. Reads a local copy of the survey state
(survey-state branch) once; no job of the run reads survey-state again.

  python3 special/evidence_matrix/build_sample.py --state survey.db --stars 6623 --seed 20270102 \
      --exclude results/false_alarms_pilot_2027-01-01/sample.json

Writes
  data/false_alarm_sample_v1.json.gz   the stars: TIC, star parameters, frozen observation list (sector, provider,
                                       obsid), survey status/version/signals, stratum; plus the expected search version
                                       and the SHA-256 of the search code
  data/population_v1.json              per stratum (sectors x source): number of stars searched with 1.4.0 and their
                                       CANDIDATE signals, in total and per period bin
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import random
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
SEARCH_VERSION = '1.4.0'
SEARCH_CODE = ('survey/search.py', 'survey/config.py', 'main/photometry_v3.py', 'main/single_transit_search.py')
PERIOD_BINS = ((0.0, 10.0, '<10 d'), (10.0, 30.0, '10-30 d'), (30.0, float('inf'), '>=30 d'))


def sector_bin(n: int) -> str:
    return '1' if n <= 1 else '2-3' if n <= 3 else '4-9' if n <= 9 else '>=10'


def source(providers: set[str]) -> str:
    return 'SPOC only' if providers == {'SPOC'} else 'with QLP' if 'QLP' in providers else 'SPOC/TESS-SPOC'


def stratum(observations: list[dict]) -> dict:
    """Stratum from the frozen observation list (the survey's plan), not from the files that load later."""
    return {'sectorBin': sector_bin(len({o['sector'] for o in observations})),
            'source': source({o['provider'] for o in observations})}


def period_bin(p: float) -> str:
    return next(label for lo, hi, label in PERIOD_BINS if lo <= p < hi)


def code_hash() -> str:
    h = hashlib.sha256()
    for rel in SEARCH_CODE:
        h.update(rel.encode() + b'\0' + (REPO / rel).read_bytes())
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--state', type=Path, required=True)
    ap.add_argument('--stars', type=int, default=6623)
    ap.add_argument('--seed', type=int, default=20270102)
    ap.add_argument('--exclude', type=Path, nargs='*', default=[], help='sample.json files of earlier runs (pilot)')
    a = ap.parse_args()
    exclude = {int(t) for p in a.exclude for t in json.loads(p.read_text())['stars']}
    conn = sqlite3.connect(f'file:{a.state}?mode=ro', uri=True)
    rows = conn.execute("SELECT tic, star, observations, result_status, result FROM targets "
                        "WHERE state='DONE' AND result_status != 'NO_DATA' ORDER BY tic").fetchall()
    conn.close()
    population: dict[str, dict] = {}
    pool = []
    for tic, star, obs, status, result in rows:
        record = json.loads(result or '{}')
        observations = json.loads(obs or '[]')
        s = stratum(observations)
        if record.get('version') == SEARCH_VERSION:
            key = f"{s['sectorBin']}|{s['source']}"
            cell = population.setdefault(key, {**s, 'stars': 0, 'candidateSignals': 0,
                                                'candidateSignalsByPeriod': {b[2]: 0 for b in PERIOD_BINS}})
            cell['stars'] += 1
            for sig in record.get('signals') or []:
                if sig.get('status') == 'CANDIDATE':
                    cell['candidateSignals'] += 1
                    cell['candidateSignalsByPeriod'][period_bin(float(sig['period']))] += 1
        if int(tic) not in exclude:
            pool.append((tic, star, observations, status, record, s))
    chosen = random.Random(a.seed).sample(pool, min(a.stars, len(pool)))
    stars = [{'tic': int(tic), 'star': json.loads(star), 'observations': observations, 'surveyStatus': status,
              'surveyVersion': record.get('version'),
              'surveySignals': [{k: sig.get(k) for k in ('status', 'period', 'epoch', 'duration')}
                                for sig in record.get('signals') or []], **s}
             for tic, star, observations, status, record, s in sorted(chosen, key=lambda r: r[0])]
    meta = {'schema': 1, 'generated': datetime.now(timezone.utc).isoformat(timespec='seconds'), 'seed': a.seed,
            'stars': len(stars), 'poolSize': len(pool), 'excluded': len(exclude), 'state': a.state.name,
            'searchVersion': SEARCH_VERSION, 'searchCode': list(SEARCH_CODE), 'searchCodeSha256': code_hash()}
    data = HERE / 'data'
    data.mkdir(exist_ok=True)
    with gzip.open(data / 'false_alarm_sample_v1.json.gz', 'wt', encoding='utf-8') as f:
        json.dump({**meta, 'sample': stars}, f, separators=(',', ':'))
    (data / 'population_v1.json').write_text(json.dumps({**meta, 'stars': None, 'description':
        'Stars searched with 1.4.0 (state DONE, with data) and their CANDIDATE signals per stratum',
        'strata': sorted(population.values(), key=lambda c: (c['sectorBin'], c['source']))}, indent=1) + '\n')
    print(json.dumps(meta, indent=1))
    print('population 1.4.0:', sum(c['stars'] for c in population.values()), 'stars,',
          sum(c['candidateSignals'] for c in population.values()), 'CANDIDATE signals')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
