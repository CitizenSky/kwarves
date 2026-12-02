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
BLEND_QUALITY = {'RUWE_GT_3_6', 'EXCESS_NOISE', 'IPD_MULTI_PEAK', 'IPD_GOF_HARMONIC', 'IPD_ODD_WINDOW', 'BLEND_BETA',
                 'BP_RP_EXCESS'}
ORBIT_BINARY = {'ECLIPSING_BINARY', 'ASTROMETRIC_BINARY', 'SPECTROSCOPIC_BINARY'}
RADIUS_TOLERANCE = 0.10


def review_hints(record: dict, candidate: dict, detail: dict) -> list[dict]:
    """Review hints from the PIC for our transit hypothesis. They never add evidence points."""
    hints: list[dict] = []
    if record.get('status') == 'NOT_IN_PIC':
        return hints
    nss = set(record.get('nss') or [])
    if 'WIDE_BINARY' in nss:
        hints.append({'code': 'PIC_WIDE_BINARY_DILUTION'})
    if nss & ORBIT_BINARY:
        hints.append({'code': 'PIC_ORBIT_BINARY', 'types': sorted(nss & ORBIT_BINARY)})
    blend = sorted(set(record.get('gaiaQuality') or []) & BLEND_QUALITY)
    if blend:
        hints.append({'code': 'PIC_GAIA_BLEND_OR_QUALITY', 'types': blend})
    if record.get('variable'):
        hints.append({'code': 'PIC_VARIABLE'})
    planets = record.get('knownPlanets') or []
    if planets:
        code = 'PIC_KNOWN_PLANET_NOT_IN_OUR_CATALOGUE' if candidate.get('catalogueStatus') in (None, 'NO_MATCH') \
            else 'PIC_KNOWN_PLANET_HOST'
        hints.append({'code': code, 'types': planets})
    ours, pic = detail.get('starRadius'), record.get('radiusSun')
    if ours and pic and abs(pic - ours) / ours > RADIUS_TOLERANCE:
        rp = detail.get('radius')
        hints.append({'code': 'PIC_STELLAR_RADIUS_DIFFERS', 'oursSun': round(ours, 3), 'picSun': round(pic, 3),
                      'planetRadiusWithPicEarth': round(rp * pic / ours, 2) if rp else None})
    return hints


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
    hint_count = 0
    for candidate in candidates:
        record = stars.get(str(candidate['tic']))
        if not record:
            continue
        path = args.dashboard / str(candidate.get('detailsPath') or f"candidate-details/TIC_{candidate['tic']}.json")
        detail = json.loads(path.read_text(encoding='utf-8')) if path.is_file() else {}
        compact = {k: v for k, v in record.items() if k != 'dr3_source_id'}
        compact['reviewHints'] = review_hints(record, candidate, detail)
        candidate['platoPic'] = compact
        candidate['platoStatus'] = record['status']
        counts[record['status']] = counts.get(record['status'], 0) + 1
        hint_count += bool(compact['reviewHints'])
        if path.is_file():
            detail['platoPic'] = compact
            detail['platoStatus'] = record['status']
            path.write_text(json.dumps(detail, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    after = [{field: c.get(field) for field in PROTECTED_FIELDS} for c in candidates]
    if before != after:
        raise SystemExit('PLATO catalogue context must not change evidence scores or matrix fields.')
    payload.setdefault('summary', {})['platoPic'] = {
        'release': results.get('release'), 'counts': counts, 'withReviewHints': hint_count,
        'earthDetectable': sum(1 for c in candidates if (c.get('platoPic') or {}).get('earthDetectable'))}
    summary_path.write_text(json.dumps(payload, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    print('PLATO PIC published:', ', '.join(f'{k} {v}' for k, v in sorted(counts.items())))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
