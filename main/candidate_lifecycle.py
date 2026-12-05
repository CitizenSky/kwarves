"""Archived signals are not research targets.

Two kinds are archived: a matched confirmed planet (100 evidence points) and a signal shown to be a
false positive by a documented manual check or an external catalogue (0 evidence points). Historical
measurements stay in the archived assessment. Match the archived signal at its period, never every
signal of the star: a distinct period is a distinct hypothesis and stays eligible.
"""
import json
from functools import lru_cache, wraps
from pathlib import Path
from catalogue_identity import PERIOD_TOLERANCE, identify_catalogue

SUMMARY = Path(__file__).resolve().parents[1] / 'dashboard/candidates-summary.json'
COMPLETED = 'COMPLETED_CONFIRMED'
COMPLETED_FALSE_POSITIVE = 'COMPLETED_FALSE_POSITIVE'
ARCHIVED = (COMPLETED, COMPLETED_FALSE_POSITIVE)
FALSE_POSITIVE_BASES = ('MANUAL_FALSE_POSITIVE', 'CATALOGUE_FALSE_POSITIVE')


def is_completed(row):
    return row.get('investigationStatus') == COMPLETED and row.get('catalogueStatus') == 'CONFIRMED_PLANET'


def is_archived(row):
    """Confirmed planet or archived false positive: no further candidate research."""
    return is_completed(row) or row.get('investigationStatus') == COMPLETED_FALSE_POSITIVE


@lru_cache(maxsize=1)
def archived_signals():
    if not SUMMARY.exists():
        return {}
    return {int(c['tic']): c for c in json.loads(SUMMARY.read_text())['candidates'] if is_archived(c)}


def completed_signals():
    return {tic: c for tic, c in archived_signals().items() if is_completed(c)}


completed_signals.cache_clear = archived_signals.cache_clear  # one cache for both views


def should_investigate(tic, period=None):
    if period is not None:
        from manual_verdicts import find
        if find(tic, period):  # documented false positive, archived even before the next dashboard build
            return False
    archived = archived_signals().get(int(tic))
    if not archived:
        return True
    # A distinct period is a distinct hypothesis and stays eligible.
    if period is not None and float(period) > 0:
        return abs(float(period)-float(archived.get('signalPeriodDays', archived['period'])))/float(period) > PERIOD_TOLERANCE
    return False


def active_targets(rows):
    def value(row, names):
        for key in names:
            if hasattr(row, 'keys') and key in row.keys():return row[key]
            if hasattr(row,key):return getattr(row,key)
        return None
    return [r for r in rows if should_investigate(value(r,('TIC','tic','tic_id')), value(r,('best_period','period_days','period')))]


def close_matching_confirmed(conn, sources):
    """Synchronise source DB lifecycle before calculating matrix fingerprints."""
    rows=conn.execute('SELECT TIC,best_period,status FROM candidates_v2').fetchall()
    for row in rows:
        tic=int(row['TIC'])
        if identify_catalogue(dict(row), sources.get(tic,{}).get('catalogue_identity'))['status']=='CONFIRMED_PLANET' and row['status'] != COMPLETED:
            conn.execute('UPDATE candidates_v2 SET status=?,spc_class=? WHERE TIC=?',(COMPLETED,COMPLETED,tic))
    conn.commit()


def completed_assessment(local, catalogue, tic=None):
    previous=completed_signals().get(int(tic)) if tic is not None else None
    if previous and previous.get("candidateAssessment",{}).get("basis")=="CATALOGUE_CONFIRMED_PLANET":
        return previous["candidateAssessment"]
    return {'version':1,'status':COMPLETED,'score':100,'basis':'CATALOGUE_CONFIRMED_PLANET',
            'localSignalScore':local.get('localSignalScore'),'archivedLocalAssessment':local,
            'catalogueReference':catalogue,'interpretation':'100 evidence points by archive policy for a matched confirmed planet; not a newly estimated probability. Research completed; historical local measurements retained.'}


def false_positive_assessment(local, basis, tic=None):
    """0 evidence points for an archived false positive; the local measurements are kept."""
    previous = archived_signals().get(int(tic)) if tic is not None else None
    if previous and previous.get('candidateAssessment', {}).get('basis') == basis:
        return previous['candidateAssessment']
    local = local or {}
    if local.get('basis') in FALSE_POSITIVE_BASES:  # already archived: keep the original local assessment
        local = local.get('archivedLocalAssessment') or {}
    return {'version': 1, 'status': COMPLETED_FALSE_POSITIVE, 'score': 0, 'basis': basis,
            'localSignalScore': local.get('localSignalScore'), 'archivedLocalAssessment': local,
            'interpretation': '0 evidence points by archive policy for a signal shown to be a false positive '
                              '(documented manual check or external catalogue). Research closed for this signal; '
                              'historical local measurements retained. Other signals of the star stay eligible.'}


def research_targets(function):
    @wraps(function)
    def wrapped(*args, **kwargs):
        return active_targets(function(*args, **kwargs))
    return wrapped
