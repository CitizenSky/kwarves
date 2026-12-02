#!/usr/bin/env python3
"""Add the PLATO Input Catalogue context (LOPS2 field, cameras, noise, flags) to the dashboard data.

Reads special/plato/plato_pic_results.json (special/run_plato_pic.py --publish-summary) and writes
``platoPic`` / ``platoStatus`` to candidates-summary.json and the candidate-details files. Catalogue data
and a noise forecast, not a PLATO observation: evidence scores and matrix fields stay unchanged.
Without a results file nothing is changed. Runs as a stage of run_project_reassessment.py.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from publish_earth_similarity import PROTECTED_FIELDS
from publish_rv_feasibility import DASHBOARD

RESULTS = Path(__file__).resolve().parents[1] / 'special' / 'plato' / 'plato_pic_results.json'


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--dashboard', type=Path, default=DASHBOARD)
    parser.add_argument('--results', type=Path, default=RESULTS)
    args = parser.parse_args(argv)
    if not args.results.is_file():
        print(f'PLATO PIC: no results at {args.results}, nothing published')
        return 0
    results = json.loads(args.results.read_text(encoding='utf-8'))
    stars = results.get('stars', {})
    summary_path = args.dashboard / 'candidates-summary.json'
    payload = json.loads(summary_path.read_text(encoding='utf-8'))
    candidates = payload['candidates']
    before = [{field: c.get(field) for field in PROTECTED_FIELDS} for c in candidates]
    counts: dict[str, int] = {}
    for candidate in candidates:
        record = stars.get(str(candidate['tic']))
        if not record:
            continue
        compact = {k: v for k, v in record.items() if k != 'dr3_source_id'}
        candidate['platoPic'] = compact
        candidate['platoStatus'] = record['status']
        counts[record['status']] = counts.get(record['status'], 0) + 1
        path = args.dashboard / str(candidate.get('detailsPath') or f"candidate-details/TIC_{candidate['tic']}.json")
        if path.is_file():
            detail = json.loads(path.read_text(encoding='utf-8'))
            detail['platoPic'] = compact
            detail['platoStatus'] = record['status']
            path.write_text(json.dumps(detail, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    after = [{field: c.get(field) for field in PROTECTED_FIELDS} for c in candidates]
    if before != after:
        raise SystemExit('PLATO catalogue context must not change evidence scores or matrix fields.')
    payload.setdefault('summary', {})['platoPic'] = {
        'release': results.get('release'), 'counts': counts,
        'earthDetectable': sum(1 for c in candidates if (c.get('platoPic') or {}).get('earthDetectable'))}
    summary_path.write_text(json.dumps(payload, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    print('PLATO PIC published:', ', '.join(f'{k} {v}' for k, v in sorted(counts.items())))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
