#!/usr/bin/env python3
"""Recompute the TESS recheck planning of every candidate from tess-point and publish it.

Runs after dashboard/build_dashboard_data.py and overrides its recheck fields (plannedSectors,
plannedSectorDetails, currentSector, nextPlannedSector, latestPlannedSector, recheckStatus,
estimatedDataAvailable) with the schedule and camera footprint from main/tess_schedule.py. Adds
ffiOnlySectors and specialSectors (e.g. the 3I/ATLAS pointing 1751). Evidence and matrix fields stay
unchanged. Needs tess-point (pip install tess-point); without it the step is skipped and the
build_dashboard_data.py values stay.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import date
from pathlib import Path

from publish_earth_similarity import PROTECTED_FIELDS
from publish_rv_feasibility import DASHBOARD
from tess_schedule import RECHECK_STATUSES, build_schedule, footprint, recheck_model, special_sectors

RECHECK_FIELDS = ('plannedSectors', 'plannedSectorDetails', 'currentSector', 'nextPlannedSector', 'latestPlannedSector',
                  'ffiOnlySectors', 'recheckStatus', 'estimatedDataAvailable', 'recheckSource')
SUMMARY_COUNTS = {'LIVE_NOW': 'recheckLiveNow', 'UPCOMING': 'recheckUpcoming', 'WAITING_DATA': 'recheckWaitingData',
                  'NO_PLANNED_RECHECK': 'recheckNotPlanned', 'FFI_DATA_AVAILABLE': 'recheckFfiDataAvailable'}


def coordinates(detail: dict) -> tuple[float | None, float | None]:
    metrics = (((detail.get('analysisIntegration') or {}).get('sources') or {}).get('gaia_dr3') or {}).get('metrics') or {}
    ra, dec = metrics.get('ra_deg'), metrics.get('dec_deg')
    if ra is None or dec is None:
        ra, dec = detail.get('raDeg'), detail.get('decDeg')
    return ra, dec


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--dashboard', type=Path, default=DASHBOARD)
    parser.add_argument('--today', type=date.fromisoformat, default=date.today())
    args = parser.parse_args(argv)
    try:
        schedule = build_schedule()
    except ImportError:
        print('TESS recheck: tess-point not installed (pip install tess-point), planning left unchanged')
        return 0
    summary_path = args.dashboard / 'candidates-summary.json'
    payload = json.loads(summary_path.read_text(encoding='utf-8'))
    candidates = payload['candidates']
    details, stars = {}, []
    for candidate in candidates:
        path = args.dashboard / str(candidate.get('detailsPath') or f"candidate-details/TIC_{candidate['tic']}.json")
        detail = json.loads(path.read_text(encoding='utf-8')) if path.is_file() else {}
        details[candidate['tic']] = (path, detail)
        ra, dec = coordinates(detail)
        stars.append({'tic': candidate['tic'], 'ra': ra, 'dec': dec})
    covering = footprint(stars, schedule)
    before = [{field: c.get(field) for field in PROTECTED_FIELDS} for c in candidates]
    counts: Counter = Counter()
    for candidate in candidates:
        if candidate.get('investigationStatus') in ('COMPLETED_CONFIRMED', 'COMPLETED_FALSE_POSITIVE'):
            counts[candidate.get('recheckStatus')] += 1
            continue  # closed investigations keep their COMPLETED status
        # sectors already analysed from FFI light curves (publish_ffi_check.py) count as observed
        analysed = list(candidate.get('observedSectors') or []) + list((candidate.get('ffiCheck') or {}).get('analysedSectors') or [])
        model = recheck_model(analysed, covering.get(candidate['tic'], []), schedule, args.today)
        special = special_sectors(candidate.get('observedSectors') or [], schedule)
        path, detail = details[candidate['tic']]
        for target in (candidate, detail):
            for field in RECHECK_FIELDS:
                target[field] = model[field]
            target['specialSectors'] = special
        counts[model['recheckStatus']] += 1
        if path.is_file():
            path.write_text(json.dumps(detail, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    after = [{field: c.get(field) for field in PROTECTED_FIELDS} for c in candidates]
    if before != after:
        raise SystemExit('TESS recheck planning must not change evidence scores or matrix fields.')
    summary = payload.setdefault('summary', {})
    for status, key in SUMMARY_COUNTS.items():
        summary[key] = counts.get(status, 0)
    summary['tessSchedule'] = {'source': schedule['source'], 'maxSector': schedule['maxSector'], 'today': args.today.isoformat()}
    summary_path.write_text(json.dumps(payload, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    print('TESS recheck:', ', '.join(f'{k} {counts.get(k, 0)}' for k in (*RECHECK_STATUSES, 'COMPLETED')))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
