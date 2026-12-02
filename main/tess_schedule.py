#!/usr/bin/env python3
"""TESS sector schedule and per-star camera footprint from tess-point.

Replaces the old planning heuristic of build_dashboard_data.py (a hard-coded table that ended with
Sector 107 and "same 13-sector phase" as a proxy for future coverage). Here:

- the schedule comes from tess-point's pointing table (sector mid-times; start and end are the
  midpoints between neighbouring sectors). Pointings after the current year are provisional.
- whether a star falls on silicon in a sector is computed with tess-point for its Gaia coordinates.
- special pointings (sector numbers >= 1000, e.g. 1751 for the 3I/ATLAS campaign in January 2026) are
  real observations, labelled and kept out of the numbered schedule.

Recheck status per star (most actionable first):
  LIVE_NOW             the star is on silicon in the running sector
  WAITING_DATA         a covering sector has ended, data release (end + lag) is still pending
  FFI_DATA_AVAILABLE   a covering sector is released but not in observedSectors: the star was only in the
                       full-frame images (no SPOC 2-min light curve; checked on a MAST sample 2026-12-02).
                       Our pipeline does not read FFI light curves yet.
  UPCOMING             a future sector covers the star
  NO_PLANNED_RECHECK   no covering sector in the known schedule
"""
from __future__ import annotations

from datetime import date, timedelta
from typing import Any, Iterable

DATA_RELEASE_LAG_DAYS = 21
FIRST_SCHEDULE_SECTOR = 97          # the dashboard plans from Year 8 onwards
SPECIAL_SECTOR_MIN = 1000
SPECIAL_SECTOR_LABELS = {1751: '3I/ATLAS campaign'}
RECHECK_STATUSES = ('LIVE_NOW', 'WAITING_DATA', 'FFI_DATA_AVAILABLE', 'UPCOMING', 'NO_PLANNED_RECHECK')


def _jd_to_date(jd: float) -> date:
    return date(2000, 1, 1) + timedelta(days=float(jd) - 2451544.5)


def build_schedule(first_sector: int = FIRST_SCHEDULE_SECTOR) -> dict[str, Any]:
    """Numbered sectors with start/end dates and boresight, plus special pointings."""
    import tess_stars2px as tp
    pointing = tp.TESS_Spacecraft_Pointing_Data()
    rows = sorted(zip((int(s) for s in pointing.sectors), pointing.midtimes, pointing.ras, pointing.decs, pointing.rolls))
    numbered = [r for r in rows if r[0] < SPECIAL_SECTOR_MIN]
    special = [r for r in rows if r[0] >= SPECIAL_SECTOR_MIN]
    sectors = []
    for i, (sector, mid, ra, dec, roll) in enumerate(numbered):
        if sector < first_sector:
            continue
        previous = numbered[i - 1][1] if i else mid - 13.7
        following = numbered[i + 1][1] if i + 1 < len(numbered) else mid + 13.7
        sectors.append({'sector': sector, 'start': _jd_to_date((previous + mid) / 2).isoformat(),
                        'end': _jd_to_date((mid + following) / 2).isoformat(), 'ra': round(float(ra), 4),
                        'dec': round(float(dec), 4), 'roll': round(float(roll), 4),
                        'hemisphere': 'north' if dec > 0 else 'south'})
    specials = [{'sector': s, 'mid': _jd_to_date(mid).isoformat(), 'label': SPECIAL_SECTOR_LABELS.get(s, 'special pointing'),
                 'ra': round(float(ra), 4), 'dec': round(float(dec), 4)} for s, mid, ra, dec, _ in special]
    return {'source': f'tess-point {getattr(tp, "__version__", "")}'.strip(), 'maxSector': int(tp.max_sector),
            'sectors': sectors, 'special': specials}


def footprint(stars: Iterable[dict], schedule: dict[str, Any]) -> dict[int, list[int]]:
    """Scheduled numbered sectors (>= first schedule sector) in which each star lands on a CCD."""
    import numpy as np
    import tess_stars2px as tp
    stars = [s for s in stars if s.get('ra') is not None and s.get('dec') is not None]
    if not stars:
        return {}
    ids = np.array([int(s['tic']) for s in stars])
    out = tp.tess_stars2px_function_entry(ids, np.array([float(s['ra']) for s in stars]),
                                          np.array([float(s['dec']) for s in stars]))
    out_id, out_sector = out[0], out[3]
    scheduled = {row['sector'] for row in schedule['sectors']}
    result: dict[int, set[int]] = {int(s['tic']): set() for s in stars}
    for tic, sector in zip(out_id, out_sector):
        if int(sector) in scheduled:
            result[int(tic)].add(int(sector))
    return {tic: sorted(sectors) for tic, sectors in result.items()}


def recheck_model(observed: Iterable[int], covering: Iterable[int], schedule: dict[str, Any], today: date,
                  lag_days: int = DATA_RELEASE_LAG_DAYS) -> dict[str, Any]:
    by_sector = {row['sector']: row for row in schedule['sectors']}
    observed = {int(s) for s in observed}
    rows = [by_sector[s] for s in sorted(set(covering)) if s in by_sector]
    for row in rows:
        start, end = date.fromisoformat(row['start']), date.fromisoformat(row['end'])
        row['_phase'] = 'planned' if today < start else 'running' if today <= end else 'completed'
        row['_released'] = row['_phase'] == 'completed' and today >= end + timedelta(days=lag_days)
    live = [r for r in rows if r['_phase'] == 'running']
    ffi_only = [r for r in rows if r['_released'] and r['sector'] not in observed]
    waiting = [r for r in rows if r['_phase'] == 'completed' and not r['_released'] and r['sector'] not in observed]
    upcoming = [r for r in rows if r['_phase'] == 'planned']
    if live:
        status, focus = 'LIVE_NOW', live[0]
    elif waiting:
        status, focus = 'WAITING_DATA', waiting[-1]
    elif ffi_only:
        status, focus = 'FFI_DATA_AVAILABLE', ffi_only[-1]
    elif upcoming:
        status, focus = 'UPCOMING', upcoming[0]
    else:
        status, focus = 'NO_PLANNED_RECHECK', None
    released_at = (date.fromisoformat(focus['end']) + timedelta(days=lag_days)).isoformat() if focus else ''
    return {
        'plannedSectors': [r['sector'] for r in rows],
        'plannedSectorDetails': [{'sector': r['sector'], 'start': r['start'], 'end': r['end'],
                                  'phase': r['_phase']} for r in rows],
        'currentSector': live[0]['sector'] if live else None,
        'nextPlannedSector': upcoming[0]['sector'] if upcoming else None,
        'latestPlannedSector': rows[-1]['sector'] if rows else None,
        'ffiOnlySectors': [r['sector'] for r in ffi_only],
        'recheckStatus': status,
        'estimatedDataAvailable': released_at,
        'recheckSource': 'tess-point footprint',
    }


def special_sectors(observed: Iterable[int], schedule: dict[str, Any]) -> list[dict[str, Any]]:
    labels = {row['sector']: row for row in schedule['special']}
    return [{'sector': s, 'label': labels.get(s, {}).get('label', 'special pointing'), 'mid': labels.get(s, {}).get('mid')}
            for s in sorted(int(x) for x in observed) if s >= SPECIAL_SECTOR_MIN]
