#!/usr/bin/env python3
"""Add Gaia DR4 results and the DR3/DR4 comparison to the published dashboard data.

Reads special/gaia_dr4/gaia_dr4_results.json (written by special/run_all_gaia_dr4.py --publish-summary)
and writes ``gaiaDr4`` (compact) and ``gaiaReleaseComparison`` to candidates-summary.json and the
candidate-details files. The comparison is recomputed against the DR3 result that is currently
published, so DR3 updates are picked up. DR3 fields, evidence scores and matrix fields stay unchanged;
nothing here adds evidence points. Without a results file nothing is changed.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from publish_earth_similarity import PROTECTED_FIELDS
from publish_rv_feasibility import DASHBOARD

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'special'))
from gaia_dr4_astrometry import compare_releases  # noqa: E402

RESULTS = ROOT / 'special' / 'gaia_dr4' / 'gaia_dr4_results.json'
GUARDED = PROTECTED_FIELDS + ('gaiaAstrometryStatus',)


def compact(summary: dict[str, Any], epoch: dict[str, Any] | None) -> dict[str, Any]:
    context = summary.get('context') or {}
    masses = [m for m in context.get('companion_masses') or [] if m.get('m2_solar') is not None]
    return {
        'status': summary.get('status'),
        'sourceId': summary.get('source_id'),
        'ruwe': summary.get('ruwe'),
        'excessNoiseMas': summary.get('astrometric_excess_noise_mas'),
        'solutionCount': len(summary.get('nss_solutions') or []),
        'solutionPeriodsDays': [s['period_days'] for s in summary.get('nss_solutions') or [] if s.get('period_days')][:6],
        'solutionTables': sorted({s['table'] for s in summary.get('nss_solutions') or []}),
        'planetCandidates': [{k: p.get(k) for k in ('candidate_id', 'confirmed_id', 'solution_type', 'known_system')}
                             for p in summary.get('planet_candidates') or []],
        'eclipsingBinaryPeriodsDays': [e['period_days'] for e in context.get('eclipsing_binary') or [] if e.get('period_days')],
        'gaiaTransits': context.get('gaia_transit') or [],
        'rotationPeriodDays': next((p for p in context.get('rotation_period_days') or [] if p), None),
        'companionMassMaxSolar': max((m['m2_solar'] for m in masses), default=None),
        'association': {k: (summary.get('association') or {}).get(k) for k in ('status', 'match_count', 'probable_match')}
                       if summary.get('association') else None,
        'epoch': {k: epoch.get(k) for k in ('status', 'best_period_days', 'photocentre_amplitude_mas',
                                             'false_alarm_probability', 'unit_weight_error', 'n_measurements',
                                             'time_span_days')}
                 if epoch else None,
        'evidencePoints': 0,
    }


def dr3_summary(detail: dict[str, Any]) -> dict[str, Any] | None:
    metrics = (((detail.get('analysisIntegration') or {}).get('sources') or {}).get('gaia_dr3') or {}).get('metrics')
    return metrics if metrics and metrics.get('status') else None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--dashboard', type=Path, default=DASHBOARD)
    parser.add_argument('--results', type=Path, default=RESULTS)
    args = parser.parse_args(argv)
    if not args.results.is_file():
        print(f'Gaia DR4: no results at {args.results}, nothing published')
        return 0
    stars = json.loads(args.results.read_text(encoding='utf-8')).get('stars', {})
    summary_path = args.dashboard / 'candidates-summary.json'
    payload = json.loads(summary_path.read_text(encoding='utf-8'))
    candidates = payload['candidates']
    before = [{field: c.get(field) for field in GUARDED} for c in candidates]
    counts: dict[str, int] = {}
    for candidate in candidates:
        record = stars.get(str(candidate['tic']))
        if not record:
            continue
        detail_path = args.dashboard / str(candidate.get('detailsPath') or f"candidate-details/TIC_{candidate['tic']}.json")
        detail = json.loads(detail_path.read_text(encoding='utf-8')) if detail_path.is_file() else {}
        comparison = compare_releases(dr3_summary(detail), record['summary'], candidate.get('period'))
        view = compact(record['summary'], record.get('epoch'))
        candidate['gaiaDr4'] = view
        candidate['gaiaReleaseComparison'] = comparison
        counts[comparison['status']] = counts.get(comparison['status'], 0) + 1
        if detail_path.is_file():
            detail['gaiaDr4'] = {**view, 'record': record}
            detail['gaiaReleaseComparison'] = comparison
            detail_path.write_text(json.dumps(detail, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    after = [{field: c.get(field) for field in GUARDED} for c in candidates]
    if before != after:
        raise SystemExit('Gaia DR4 must not change DR3 fields, evidence scores or matrix fields.')
    payload.setdefault('summary', {})['gaiaReleaseComparison'] = counts
    summary_path.write_text(json.dumps(payload, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    print('Gaia DR3/DR4 comparison published:', ', '.join(f'{k} {v}' for k, v in sorted(counts.items())) or 'none')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
