"""Known planets, TOIs and eclipsing binaries for survey detections.

Sources (each fetched once per run; a failed source is reported and never read as "not known"):
- NASA Exoplanet Archive ``pscomppars``: confirmed planets with TIC id, period and radius.
- NASA Exoplanet Archive ``toi``: TESS Objects of Interest with the TFOPWG disposition
  (CP/KP confirmed or known planet, PC/APC candidate, FP/FA false positive or alarm).
- TESS eclipsing binary catalogue (Prsa et al. 2022, VizieR J/ApJS/258/16) via TAP VizieR.
Gaia DR4 eclipsing binaries and companion orbits come from context_checks.gaia_dr4.

A catalogue entry matches the survey signal when the periods agree within 1 % (also at twice or half
the period: an eclipsing binary often shows at 2x the transit period). The result labels a detection,
it never removes one and never changes evidence points.
"""
from __future__ import annotations

import csv
import io
import time
import urllib.parse
import urllib.request
from typing import Any, Iterable

EXOPLANET_TAP = 'https://exoplanetarchive.ipac.caltech.edu/TAP/sync'
VIZIER_TAP = 'https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync'
TESS_EB_TABLE = 'J/ApJS/258/16/tess-ebs'
PERIOD_TOLERANCE = 0.01
TOI_PLANET = {'CP', 'KP'}
TOI_FALSE = {'FP', 'FA'}


def _get(url: str, params: dict[str, str], attempts: int = 3, timeout: int = 120) -> str:
    query = urllib.parse.urlencode(params)
    error: Exception | None = None
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(f'{url}?{query}', timeout=timeout) as response:
                text = response.read().decode('utf-8')
            if '\n' not in text.strip():
                raise RuntimeError(f'incomplete answer: {text[:120]!r}')
            return text
        except Exception as exc:  # busy archives: retry, then report
            error = exc
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(f'{url}: {error}')


def _rows(text: str) -> list[dict[str, str]]:
    return list(csv.DictReader(io.StringIO(text)))


def _number(value: Any) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if number == number else None


def _tic(value: Any) -> int | None:
    digits = ''.join(ch for ch in str(value or '') if ch.isdigit())
    return int(digits) if digits else None


def _btjd(value: Any) -> float | None:
    bjd = _number(value)
    return round(bjd - 2457000.0, 5) if bjd and bjd > 2400000 else None


def fetch_known_planets() -> dict[int, list[dict]]:
    text = _get(EXOPLANET_TAP, {'query': 'select pl_name,tic_id,pl_orbper,pl_tranmid,pl_rade,disc_facility from pscomppars '
                                         'where tic_id is not null', 'format': 'csv'})
    out: dict[int, list[dict]] = {}
    for row in _rows(text):
        tic = _tic(row.get('tic_id'))
        if tic:
            out.setdefault(tic, []).append({'name': row['pl_name'], 'periodDays': _number(row.get('pl_orbper')),
                                            'epochBtjd': _btjd(row.get('pl_tranmid')),
                                            'radiusEarth': _number(row.get('pl_rade')),
                                            'facility': row.get('disc_facility') or None})
    return out


def fetch_tois() -> dict[int, list[dict]]:
    text = _get(EXOPLANET_TAP, {'query': 'select tid,toi,tfopwg_disp,pl_orbper,pl_tranmid,pl_rade from toi where tid is not null',
                                'format': 'csv'})
    out: dict[int, list[dict]] = {}
    for row in _rows(text):
        tic = _tic(row.get('tid'))
        if tic:
            out.setdefault(tic, []).append({'toi': row['toi'], 'disposition': row.get('tfopwg_disp') or None,
                                            'periodDays': _number(row.get('pl_orbper')),
                                            'epochBtjd': _btjd(row.get('pl_tranmid')),
                                            'radiusEarth': _number(row.get('pl_rade'))})
    return out


def fetch_tess_ebs(tics: Iterable[int]) -> dict[int, list[dict]]:
    tics = sorted({int(t) for t in tics})
    out: dict[int, list[dict]] = {}
    for start in range(0, len(tics), 200):
        chunk = ','.join(str(t) for t in tics[start:start + 200])
        text = _get(VIZIER_TAP, {'request': 'doQuery', 'lang': 'adql', 'format': 'csv',
                                 'query': f'SELECT * FROM "{TESS_EB_TABLE}" WHERE TIC IN ({chunk})'})
        for row in _rows(text):
            tic = _tic(row.get('TIC'))
            period = next((_number(v) for k, v in row.items() if k.lower().startswith('per')), None)
            if tic:
                out.setdefault(tic, []).append({'periodDays': period})
    return out


def period_match(period: float | None, other: float | None) -> float | None:
    """Factor (1, 2 or 0.5) when the catalogue period equals the signal period, else None."""
    if not period or not other:
        return None
    for factor in (1.0, 2.0, 0.5):
        if abs(other - factor * period) <= PERIOD_TOLERANCE * factor * period:
            return factor
    return None


EVENT_TOLERANCE_DAYS = 0.15


def ephemeris_match(event_time: float | None, entry: dict) -> float | None:
    """A single transit at a predicted transit time of a known object: factor 1.0 (same object)."""
    period, epoch = entry.get('periodDays'), entry.get('epochBtjd')
    if event_time is None or not period or epoch is None:
        return None
    offset = (event_time - epoch) % period
    return 1.0 if min(offset, period - offset) <= EVENT_TOLERANCE_DAYS else None


def classify(period: float | None, planets: list[dict], tois: list[dict], ebs: list[dict],
             event_time: float | None = None) -> dict[str, Any]:
    """Catalogue status of one survey signal. Without a period (single transit) the event time is
    compared with the ephemerides of the known objects."""
    match = (lambda e: period_match(period, e['periodDays'])) if period else (lambda e: ephemeris_match(event_time, e))
    planets = [{**p, 'periodMatch': match(p)} for p in planets]
    tois = [{**t, 'periodMatch': match(t)} for t in tois]
    ebs = [{**e, 'periodMatch': period_match(period, e['periodDays'])} for e in ebs]
    # twice or half a known period is the same object found at an alias
    matched_planet = next((p for p in planets if p['periodMatch']), None)
    matched_toi = next((t for t in tois if t['periodMatch']), None)
    matched_eb = next((e for e in ebs if e['periodMatch']), None)
    if matched_planet or (matched_toi and matched_toi['disposition'] in TOI_PLANET):
        status = 'KNOWN_PLANET'
    elif matched_eb or (matched_toi and matched_toi['disposition'] in TOI_FALSE):
        status = 'KNOWN_FALSE_POSITIVE'
    elif matched_toi:
        status = 'KNOWN_TOI'
    elif planets or tois or ebs:
        status = 'OTHER_SIGNAL_KNOWN'     # the star is known, this period is not: possibly a new planet
    else:
        status = 'NEW'
    return {'status': status, 'knownPlanets': planets, 'tois': tois, 'eclipsingBinaries': ebs}
