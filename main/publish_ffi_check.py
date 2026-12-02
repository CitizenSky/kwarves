#!/usr/bin/env python3
"""Add the FFI transit check (TESS-SPOC / QLP full-frame light curves) to the dashboard data.

Reads special/ffi/ffi_results.json (main/run_ffi_check.py) and writes ``ffiCheck`` / ``ffiCheckVerdict``
to candidates-summary.json (compact) and the candidate-details files (with the per-event list).
Evidence scores and matrix fields stay unchanged. Without a results file nothing is changed.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from publish_earth_similarity import PROTECTED_FIELDS
from publish_rv_feasibility import DASHBOARD

RESULTS = Path(__file__).resolve().parents[1] / 'special' / 'ffi' / 'ffi_results.json'
SUMMARY_KEYS = ('verdict', 'analysedSectors', 'missingSectors', 'providers', 'measured', 'detected', 'depthRatio',
                'snr', 'flags', 'checkedAt', 'evidencePoints')


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--dashboard', type=Path, default=DASHBOARD)
    parser.add_argument('--results', type=Path, default=RESULTS)
    args = parser.parse_args(argv)
    if not args.results.is_file():
        print(f'FFI check: no results at {args.results}, nothing published')
        return 0
    stars = json.loads(args.results.read_text(encoding='utf-8')).get('stars', {})
    summary_path = args.dashboard / 'candidates-summary.json'
    payload = json.loads(summary_path.read_text(encoding='utf-8'))
    candidates = payload['candidates']
    before = [{field: c.get(field) for field in PROTECTED_FIELDS} for c in candidates]
    counts: Counter = Counter()
    for candidate in candidates:
        record = stars.get(str(candidate['tic']))
        if not record:
            continue
        compact = {k: record.get(k) for k in SUMMARY_KEYS if k in record}
        if record.get('timingSearch'):
            compact['shiftDays'] = round(record['timingSearch']['shiftDays'], 4)
        candidate['ffiCheck'] = compact
        candidate['ffiCheckVerdict'] = record['verdict']
        counts[record['verdict']] += 1
        path = args.dashboard / str(candidate.get('detailsPath') or f"candidate-details/TIC_{candidate['tic']}.json")
        if path.is_file():
            detail = json.loads(path.read_text(encoding='utf-8'))
            detail['ffiCheck'] = {**compact, 'record': record}
            detail['ffiCheckVerdict'] = record['verdict']
            path.write_text(json.dumps(detail, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    after = [{field: c.get(field) for field in PROTECTED_FIELDS} for c in candidates]
    if before != after:
        raise SystemExit('FFI check must not change evidence scores or matrix fields.')
    payload.setdefault('summary', {})['ffiCheck'] = dict(counts)
    summary_path.write_text(json.dumps(payload, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    print('FFI check published:', ', '.join(f'{k} {v}' for k, v in sorted(counts.items())))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
