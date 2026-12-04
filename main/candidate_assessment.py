"""Versioned, conservative prioritisation policy; never a planet probability.

60 points describe local signal screening, 40 describe completed validation.
Unknown is not a failed planet hypothesis, but earns no validation credit.
No catalogue-status bonuses and no invented morphology/source/activity passes.
"""
from collections import Counter
from pathlib import Path
import hashlib

VERSION = 2   # 2: sector repetition for long periods (> LONG_PERIOD_DAYS) no longer needs two events per sector
SIGNAL_WEIGHT = .6
LONG_PERIOD_DAYS = 12.0   # above this a 27-d sector holds at most two transits
LONG_PERIOD_MIN_EVENTS = 3
SECONDARY_REVIEW_SNR = 3.0
SECONDARY_STRONG_SNR = 7.0


def policy_hash():
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def assess_candidate(metrics):
    raw = float(metrics.get('evidence_score', 0))
    components = dict(metrics.get('score_components') or {'local_signal': raw})
    secondary = max((float(r['snr']) for r in metrics.get('secondary_search', []) if r.get('snr') is not None), default=None)
    flags = []
    if secondary is not None and secondary >= SECONDARY_REVIEW_SNR:
        flags.append('SECONDARY_DIP_REQUIRES_REVIEW')
        components['secondary'] = min(components.get('secondary', 0), 0 if secondary >= SECONDARY_STRONG_SNR else 5)
    screened = sum(components.values())
    # Repetition requires at least two detected events in EACH of >=2 sectors. A long period fits at
    # most two transits into a sector, so there >=3 detected events spread over >=2 sectors suffice.
    detected = Counter(r.get('sector') for r in metrics.get('events', [])
                       if r.get('status') == 'MEASURED' and (r.get('snr') or 0) >= 3 and r.get('sector') is not None)
    period = float((metrics.get('search') or {}).get('period') or 0)
    long_period = period > LONG_PERIOD_DAYS
    if long_period:
        repeated_sectors = sorted(detected)
        repeat_pass = len(repeated_sectors) >= 2 and sum(detected.values()) >= LONG_PERIOD_MIN_EVENTS
    else:
        repeated_sectors = sorted(k for k,v in detected.items() if v >= 2)
        repeat_pass = len(repeated_sectors) >= 2
    validations = {
        'morphology': {'status':'NOT_VALIDATED','points':0,'maximum':10},
        'source_localization': {'status':'NOT_VALIDATED','points':0,'maximum':10},
        'activity_systematics': {'status':'NOT_VALIDATED','points':0,'maximum':10},
        'sector_repeatability': {'status':'PASS' if repeat_pass else 'INSUFFICIENT_SECTOR_REPLICATION',
                                 'points':10 if repeat_pass else 0,'maximum':10,'sectors':repeated_sectors,
                                 'rule':'LONG_PERIOD_3_EVENTS_2_SECTORS' if long_period else 'TWO_EVENTS_PER_SECTOR'}}
    flags += [k.upper() + '_PENDING' for k,v in validations.items() if v['status'] != 'PASS']
    signal_points = round(screened * SIGNAL_WEIGHT, 1)
    validation_points = sum(v['points'] for v in validations.values())
    return {'version':VERSION,'policySha256':policy_hash(), 'score':round(signal_points+validation_points,1),
            'localSignalScore':raw,'screenedSignalScore':screened,'screenedComponents':components,
            'signalPoints':signal_points,'signalMaximum':60,'validationPoints':validation_points,'validationMaximum':40,
            'validations':validations,'secondaryMaxDiagnosticSnr':secondary,'secondaryReviewThreshold':SECONDARY_REVIEW_SNR,
            'reviewFlags':flags,'status':'VALIDATION_PENDING' if flags else 'CHECKS_COMPLETE',
            'interpretation':'Heuristic validation-readiness score, not a calibrated planet probability. Absence of a dip flag does not exclude an eclipsing binary. Secondary SNR is diagnostic; 3 is a review threshold, not a discovery significance.'}
