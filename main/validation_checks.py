#!/usr/bin/env python3
"""Source localisation and activity checks for the matrix candidates (validation points).

The assessment policy (candidate_assessment.py) reserves 40 validation points, 10 each for transit
morphology, source localisation, activity/systematics and sector repetition. This module fills two of
them with measurements on the original TESS light curves (SPOC / TESS-SPOC, the sectors of the native
reassessment), using the same code as the K-dwarf survey (survey/search.py):

  source_localization   flux-weighted centroid during the transits (centroid_shift)
      PASS           no hint of in-transit motion (permutation p >= 0.05), and the detection limit of
                     the implied source distance is <= one TESS pixel (21"): an eclipse on a neighbour
                     star further away would have moved the centroid. Closer neighbours are not excluded.
      FAILED         significant motion: the dimming source is probably a neighbour star
                     (flag CENTROID_SHIFT_REVIEW)
      NOT_VALIDATED  no centroids, saturated star, signal too weak, or a marginal shift
    Significance and limit come from 1000 phases without a transit (survey/search.centroid_shift);
    the plain chi-square p-value is far too optimistic for the correlated centroid noise.

  activity_systematics  rotation / spot modulation (activity) and the TESS orbit
      PASS           the transit period is not the rotation period (or 2x, 3x, 1/2, 1/3 of it) of a
                     clear modulation, and not the 13.7-d TESS orbit (or 2x, 1/2); only for an
                     established signal (>= 3 detected events in >= 2 sectors) with a period below
                     15 d and below half the longest run of consecutive sectors, where the rotation
                     search can see a modulation at all
      FAILED         flag ACTIVITY_PERIOD_MATCH or TESS_ORBIT_PERIOD
      NOT_VALIDATED  too few data points, signal not established, or period outside the rotation range

The measurements are stored per TIC with the transit hypothesis they were made for
(main/data/validation_checks.json); a record counts only while the native hypothesis (period, epoch,
duration) is unchanged. The rules above are applied when the assessment is built, so a change of the
rules needs no new measurement.

  run      measure (one job of several: --shard i/N), write a part file
  merge    combine the part files into main/data/validation_checks_incoming.json (measurement run)
  adopt    take the incoming records into main/data/validation_checks.json (start of a pipeline stage)
  publish  rebuild the assessments in the published dashboard files (summary, details; by hand only)

New measurements wait in the incoming file until the next stage adopts them, so the published assessments and
validation_checks.json always come from the same stage: a measurement run never publishes assessments itself, and a
stage that started before it cannot overwrite its results (2026-12-31).

Used by merge_candidate_analyses.integrate (matrix run on the Mac) and quality_control.py.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import shutil
import sys
import time
import traceback
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from candidate_assessment import assess_candidate  # noqa: E402

CHECKS = ROOT / 'main' / 'data' / 'validation_checks.json'
INCOMING = ROOT / 'main' / 'data' / 'validation_checks_incoming.json'
DASHBOARD = ROOT / 'dashboard'
MEASUREMENT_VERSION = 2       # 2: centroid test calibrated with phases without a transit
NATIVE_PROVIDERS = ('SPOC', 'TESS-SPOC')

PIXEL_ARCSEC = 21.0             # source test must exclude neighbours beyond one TESS pixel
MARGINAL_SHIFT_P = 0.05         # a hint of a shift (permutation p below this) earns no points either
SATURATION_TMAG = 6.8           # brighter stars bleed over many pixels: the centroid says nothing
ROTATION_MIN_POWER = 0.2        # Lomb-Scargle power of a clear modulation
ROTATION_MIN_AMPLITUDE_NOISE = 3.0
PERIOD_MATCH = 0.03             # relative distance of the transit period to k x rotation (k = 1/3 .. 3)
TESS_ORBIT_DAYS = 13.7
MIN_EVENTS = 3                  # activity points need an established period ...
MIN_EVENT_SECTORS = 2           # ... seen in more than one sector
SECTOR_DAYS = 27.4
ROTATION_SEARCH_MAX = 15.0      # upper end of the Lomb-Scargle range (survey/config.ACTIVITY_MAX_ROTATION)
ORBIT_MATCH = 0.02
BLEND_ACTIVITY_PENDING = 'NATIVE_BLEND_ACTIVITY_VALIDATION_PENDING'
FAILURE_TEXT = {   # plain sentences in the decision reason (translated in dashboard/src/logic/pipelineText.js)
    'CENTROID_SHIFT_REVIEW': 'Lichtschwerpunkt wandert während der Transits: Quelle vermutlich ein Nachbarstern.',
    'ACTIVITY_PERIOD_MATCH': 'Transitperiode passt zur Rotationsperiode des Sterns: Absenkungen können von Sternflecken stammen.',
    'TESS_ORBIT_PERIOD': 'Periode entspricht der TESS-Umlaufperiode: Verdacht auf einen Instrumenteneffekt.',
    'MORPHOLOGY_EB_LIKE': 'Transitform spricht für einen Doppelstern (Dauer, V-Form, Tiefe oder Sekundäreinbruch).'}


RULE_CONSTANTS = ('MEASUREMENT_VERSION', 'NATIVE_PROVIDERS', 'PIXEL_ARCSEC', 'MARGINAL_SHIFT_P', 'SATURATION_TMAG',
                  'ROTATION_MIN_POWER', 'ROTATION_MIN_AMPLITUDE_NOISE', 'PERIOD_MATCH', 'TESS_ORBIT_DAYS', 'MIN_EVENTS',
                  'MIN_EVENT_SECTORS', 'SECTOR_DAYS', 'ROTATION_SEARCH_MAX', 'ORBIT_MATCH', 'BLEND_ACTIVITY_PENDING',
                  'FAILURE_TEXT')
RULE_FUNCTIONS = ('hypothesis', 'checks_for', '_ratio_match', 'source_validation', 'established_events',
                  'rotation_baseline', 'activity_validation', 'morphology_validation', 'assess_with_checks')
MORPHOLOGY_RULES = ('MORPHOLOGY_VERSION', 't14_max_central', 'classify')


@lru_cache(maxsize=1)
def policy_hash() -> str:
    """SHA-256 of the rules only: the constants and functions that turn a stored measurement into validation points
    and flags, and the morphology classification. Measuring, merging and publishing code is left out, so a change there
    no longer invalidates every published assessment (it did after #114 and #149). Stamped into externalChecks."""
    import inspect
    import morphology_check as M
    module = sys.modules[__name__]
    parts = [json.dumps({k: getattr(module, k) for k in RULE_CONSTANTS}, sort_keys=True, ensure_ascii=False)]
    parts += [inspect.getsource(getattr(module, f)) for f in RULE_FUNCTIONS]
    parts += [repr(M.MORPHOLOGY_VERSION)] + [inspect.getsource(getattr(M, f)) for f in MORPHOLOGY_RULES[1:]]
    return hashlib.sha256('\n'.join(parts).encode()).hexdigest()


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def hypothesis(metrics: dict) -> dict | None:
    search = metrics.get('search') or {}
    try:
        return {k: round(float(search[k]), 6) for k in ('period', 'epoch', 'duration')}
    except (KeyError, TypeError, ValueError):
        return None


@lru_cache(maxsize=4)
def _load(path: Path) -> dict:
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding='utf-8')).get('checks') or {}


def raw_record(tic: Any, path: Path = CHECKS) -> dict | None:
    try:
        return _load(Path(path)).get(str(int(tic)))
    except (TypeError, ValueError):
        return None


def checks_for(tic: Any, metrics: dict, path: Path = CHECKS) -> dict | None:
    """The measurement for this TIC, if it was made for the current native transit hypothesis."""
    record = raw_record(tic, path)
    if not record or record.get('status') != 'COMPLETE' or record.get('version') != MEASUREMENT_VERSION \
            or record.get('hypothesis') != hypothesis(metrics):
        return None
    return record


# ------------------------------------------------------------------------------------ rules

def _ratio_match(period: float, base: float, factors, tolerance: float) -> float | None:
    for k in factors:
        if base > 0 and abs(period - k * base) <= tolerance * k * base:
            return k
    return None


def source_validation(record: dict) -> dict:
    centroid = record.get('centroid') or {}
    out = {'maximum': 10, 'points': 0, 'measured': {k: centroid.get(k) for k in
                                                    ('status', 'pValue', 'permutationP', 'sectors', 'offsetArcsec', 'limitArcsec')}}
    tessmag = record.get('tessmag')
    if centroid.get('status') == 'SHIFT':
        return {**out, 'status': 'FAILED', 'reason': 'CENTROID_SHIFT', 'flag': 'CENTROID_SHIFT_REVIEW'}
    if tessmag is not None and tessmag < SATURATION_TMAG:
        return {**out, 'status': 'NOT_VALIDATED', 'reason': 'SATURATED_STAR'}
    if centroid.get('status') != 'NO_SIGNIFICANT_SHIFT':
        return {**out, 'status': 'NOT_VALIDATED', 'reason': 'NO_CENTROIDS'}
    limit = centroid.get('limitArcsec')
    if limit is None or limit > PIXEL_ARCSEC:
        return {**out, 'status': 'NOT_VALIDATED', 'reason': 'NOT_SENSITIVE'}
    if (centroid.get('permutationP') or 1.0) < MARGINAL_SHIFT_P:
        return {**out, 'status': 'NOT_VALIDATED', 'reason': 'MARGINAL_SHIFT'}
    return {**out, 'status': 'PASS', 'points': 10, 'reason': 'NO_CENTROID_SHIFT'}


def established_events(metrics: dict) -> tuple[int, int]:
    """Detected events (diagnostic SNR >= 3) and the number of sectors they fall in."""
    events = [e for e in metrics.get('events') or []
              if e.get('status') == 'MEASURED' and (e.get('snr') or 0) >= 3 and e.get('sector') is not None]
    return len(events), len({e['sector'] for e in events})


def rotation_baseline(sectors) -> float:
    """Longest stretch of consecutive sectors in days: the rotation search sees periods up to half of it."""
    best = run = 0
    previous = None
    for sector in sorted(set(int(s) for s in sectors or [])):
        run = run + 1 if previous is not None and sector == previous + 1 else 1
        best, previous = max(best, run), sector
    return best * SECTOR_DAYS


def activity_validation(record: dict, period: float, metrics: dict | None = None) -> dict:
    """Warnings (TESS orbit, rotation match) always count. Points only for an established signal
    (>= MIN_EVENTS detected events in >= MIN_EVENT_SECTORS sectors) whose period lies where the rotation
    search can see a modulation (below ROTATION_SEARCH_MAX and half the longest continuous baseline)."""
    activity = record.get('activity') or {}
    out = {'maximum': 10, 'points': 0, 'measured': {k: activity.get(k) for k in ('rotationDays', 'amplitude', 'power', 'noise')}}
    orbit = _ratio_match(period, TESS_ORBIT_DAYS, (1, 2, 0.5), ORBIT_MATCH)
    if orbit is not None:
        return {**out, 'status': 'FAILED', 'reason': 'TESS_ORBIT_PERIOD', 'flag': 'TESS_ORBIT_PERIOD', 'factor': orbit}
    rotation = activity.get('rotationDays')
    if rotation is None:
        return {**out, 'status': 'NOT_VALIDATED', 'reason': 'TOO_FEW_POINTS'}
    noise = activity.get('noise') or 0
    modulated = (activity.get('power') or 0) >= ROTATION_MIN_POWER and \
        (activity.get('amplitude') or 0) >= ROTATION_MIN_AMPLITUDE_NOISE * noise and noise > 0
    match = _ratio_match(period, rotation, (1, 2, 3, 0.5, 1 / 3), PERIOD_MATCH) if modulated else None
    if match is not None:
        return {**out, 'status': 'FAILED', 'reason': 'ROTATION_PERIOD_MATCH', 'flag': 'ACTIVITY_PERIOD_MATCH',
                'factor': round(match, 4), 'modulated': True}
    out['modulated'] = bool(modulated)
    events, sectors = established_events(metrics or {})
    if events < MIN_EVENTS or sectors < MIN_EVENT_SECTORS:
        return {**out, 'status': 'NOT_VALIDATED', 'reason': 'SIGNAL_NOT_ESTABLISHED', 'events': events, 'eventSectors': sectors}
    baseline = rotation_baseline(record.get('sectors'))
    out['baselineDays'] = round(baseline, 1)
    if period >= min(ROTATION_SEARCH_MAX, baseline / 2):
        return {**out, 'status': 'NOT_VALIDATED', 'reason': 'ROTATION_RANGE'}
    return {**out, 'status': 'PASS', 'points': 10, 'reason': 'ROTATION_UNRELATED' if modulated else 'NO_CLEAR_MODULATION'}


def morphology_validation(record: dict, metrics: dict) -> dict | None:
    """Morphology slot from the stored shape fit (main/morphology_check.py, confirmed on the benchmark). None when the
    record has no current shape measurement: the slot then stays NOT_VALIDATED as before (no points, no penalty)."""
    from morphology_check import MORPHOLOGY_VERSION, classify
    stored = record.get('morphology') or {}
    if stored.get('version') != MORPHOLOGY_VERSION:
        return None
    result = classify(stored.get('shape'), metrics, stored.get('star') or {})
    status = result['status']
    out = {'maximum': 10, 'points': 10 if status == 'PASS' else 0, 'status': status,
           'measured': {k: result.get(k) for k in ('f_dur', 't23_t14', 'k', 'secondarySnr', 'signalSnr', 't14Days', 't14MaxDays')}}
    if status == 'FAILED':
        out.update(reason=','.join(result.get('reasons') or []), flag='MORPHOLOGY_EB_LIKE')
    else:
        out['reason'] = result.get('reason') or ('EB_TESTS_PASSED' if status == 'PASS' else 'NOT_CONCLUSIVE')
    return out


def assess_with_checks(metrics: dict, record: dict | None) -> dict:
    """candidate_assessment.assess_candidate, with source localisation and activity filled from a
    measurement record. Without a record the result is exactly assess_candidate."""
    assessment = assess_candidate(metrics)
    if not record:
        return assessment
    a = copy.deepcopy(assessment)
    period = float(metrics['search']['period'])
    a['validations']['source_localization'] = source_validation(record)
    a['validations']['activity_systematics'] = activity_validation(record, period, metrics)
    morphology = morphology_validation(record, metrics)
    if morphology:
        a['validations']['morphology'] = morphology
    pending = {k.upper() + '_PENDING' for k in a['validations']}
    flags = [f for f in a['reviewFlags'] if f not in pending]
    flags += [k.upper() + '_PENDING' for k, v in a['validations'].items() if v['status'] != 'PASS']
    flags += [v['flag'] for v in a['validations'].values() if v.get('flag')]
    a['reviewFlags'] = flags
    a['validationPoints'] = sum(v['points'] for v in a['validations'].values())
    a['score'] = round(a['signalPoints'] + a['validationPoints'], 1)
    a['status'] = 'VALIDATION_PENDING' if flags else 'CHECKS_COMPLETE'
    a['externalChecks'] = {'policySha256': policy_hash(), 'measuredAtUtc': record.get('checkedAtUtc'),
                           'measurementVersion': record.get('version'), 'products': record.get('products'),
                           'morphologyVersion': (record.get('morphology') or {}).get('version')}
    return a


def failure_text(assessment: dict | None) -> str:
    """' '-prefixed plain sentences for failed checks ('' if none)."""
    flags = (assessment or {}).get('reviewFlags') or []
    return ''.join(' ' + text for flag, text in FAILURE_TEXT.items() if flag in flags)


def blend_activity_resolved(assessment: dict) -> bool:
    v = assessment.get('validations') or {}
    return all((v.get(k) or {}).get('status') == 'PASS' for k in ('source_localization', 'activity_systematics'))


def merged_flags(old_flags: list, old: dict, new: dict) -> list:
    """Review flags of the integrated analysis after replacing the assessment old by new."""
    flags = [f for f in old_flags or [] if f not in set(old.get('reviewFlags') or [])]
    flags += new['reviewFlags']
    if blend_activity_resolved(new):
        flags = [f for f in flags if f != BLEND_ACTIVITY_PENDING]
    elif BLEND_ACTIVITY_PENDING in (old_flags or []):
        flags.append(BLEND_ACTIVITY_PENDING)
    return sorted(set(flags))


# ------------------------------------------------------------------------------- measurement

def targets(summary_path: Path = DASHBOARD / 'candidates-summary.json') -> list[dict]:
    summary = json.loads(summary_path.read_text(encoding='utf-8'))
    out = []
    for row in summary['candidates']:
        if row.get('investigationStatus') in ('COMPLETED_CONFIRMED', 'COMPLETED_FALSE_POSITIVE'):
            continue  # archived: no further checks
        detail = json.loads((summary_path.parent / row['detailsPath']).read_text(encoding='utf-8'))
        native = ((detail.get('analysisIntegration') or {}).get('sources') or {}).get('native_v3') or {}
        m = native.get('metrics') or {}
        h = hypothesis(m)
        if native.get('status') != 'CURRENT' or h is None:
            continue
        out.append({'tic': int(row['tic']), 'hypothesis': h, 'depth': m.get('depth'),
                    'sectors': sorted({int(p['sector']) for p in m.get('products') or [] if p.get('sector') is not None})})
    return out


def reusable(old: dict | None, target: dict) -> bool:
    from morphology_check import MORPHOLOGY_VERSION
    shape_current = old and (old.get('status') == 'NO_PRODUCTS'
                             or (old.get('morphology') or {}).get('version') == MORPHOLOGY_VERSION)
    return bool(old) and old.get('status') in ('COMPLETE', 'NO_PRODUCTS') and old.get('version') == MEASUREMENT_VERSION \
        and old.get('hypothesis') == target['hypothesis'] and old.get('sectors') == target['sectors'] and bool(shape_current)


@lru_cache(maxsize=1)
def star_parameters() -> dict:
    """TIC -> radius and mass (solar units) from the survey target list (all matrix candidates are in it)."""
    import pandas as pd
    t = pd.read_csv(ROOT / 'survey' / 'data' / 'targets.csv.gz', usecols=['tic', 'rstar', 'mstar'])
    return {int(r.tic): {'rstar': None if pd.isna(r.rstar) else float(r.rstar),
                         'mstar': None if pd.isna(r.mstar) else float(r.mstar)} for r in t.itertuples()}


def shape_measurement(paths: list, target: dict) -> dict:
    """Trapezoid shape fit on the native products (reassess_v3.load_product, one per sector, as the assessment)."""
    import reassess_v3 as R
    from morphology_check import MORPHOLOGY_VERSION, fit_shape
    chosen = {}
    for path in paths:
        try:
            p = R.load_product(str(path), target['tic'])
        except Exception:
            continue
        rank = R.product_rank(p)
        if p['sector'] not in chosen or rank < chosen[p['sector']][0]:
            chosen[p['sector']] = (rank, p)
    products = [v[1] for _, v in sorted(chosen.items())]
    h = target['hypothesis']
    shape = fit_shape(products, h['period'], h['epoch'], h['duration']) if products else None
    return {'version': MORPHOLOGY_VERSION, 'shape': shape, 'star': star_parameters().get(int(target['tic'])) or {}}


def measure(target: dict, observations: list[dict], work: Path) -> dict:
    import inventory as I
    import search as S
    base = {'tic': target['tic'], 'version': MEASUREMENT_VERSION, 'checkedAtUtc': now(),
            'hypothesis': target['hypothesis'], 'sectors': target['sectors']}
    chosen = [o for o in observations if o['provider'] in NATIVE_PROVIDERS and o['sector'] in target['sectors']]
    files = I.product_files(chosen)
    if not files:
        return {**base, 'status': 'NO_PRODUCTS'}
    folder = work / f"TIC_{target['tic']}"
    try:
        products, paths = [], []
        for f in files:
            try:
                path = I.download(f, folder)
                paths.append(path)
                products.append(S.load_product(path, target['tic']))
            except ValueError:
                continue
        if not products:
            return {**base, 'status': 'NO_PRODUCTS'}
        h, depth = target['hypothesis'], target['depth']
        activity = S.activity(products)
        flat = S.flatten(products)
        centroid = S.centroid_shift(flat, h['period'], h['epoch'], h['duration'], depth if depth and depth > 0 else None)
        tessmag = next((p['tessmag'] for p in products if p.get('tessmag') is not None), None)
        return {**base, 'status': 'COMPLETE', 'products': sorted(p['product'] for p in products),
                'activity': activity, 'centroid': centroid, 'tessmag': tessmag,
                'morphology': shape_measurement(paths, target)}
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def run(args) -> int:
    sys.path.insert(0, str(ROOT / 'survey'))
    import config as C
    import inventory as I
    start = time.monotonic()
    shard = tuple(int(x) for x in args.shard.split('/'))
    previous = [args.previous] if isinstance(args.previous, (str, Path)) else list(args.previous or [])
    old = newest(*(_load(Path(p)) for p in previous))
    selected = [t for t in targets(args.summary) if t['tic'] % shard[1] == shard[0]]
    todo = [t for t in selected if not reusable(old.get(str(t['tic'])), t)]
    result = {str(t['tic']): old[str(t['tic'])] for t in selected if str(t['tic']) not in {str(x['tic']) for x in todo}}
    errors, deferred, done = [], 0, 0
    over = lambda: time.monotonic() - start > args.minutes * 60
    for i in range(0, len(todo), C.INVENTORY_BATCH):
        if over():
            deferred += len(todo) - i
            break
        batch = todo[i:i + C.INVENTORY_BATCH]
        try:
            inventory = I.inventory_batch([t['tic'] for t in batch])
        except Exception as exc:
            errors += [{'tic': t['tic'], 'error': f'inventory: {exc}'[:300]} for t in batch]
            continue
        stopped = False
        for j, target in enumerate(batch):
            # the budget is checked per star, not per batch of 150: a full batch of downloads can take longer than the
            # remaining job time, and a job killed by its timeout writes nothing (2026-12-29)
            if over():
                deferred += len(todo) - i - j
                stopped = True
                break
            try:
                record = measure(target, inventory.get(target['tic'], []), args.work)
                result[str(target['tic'])] = record
                done += 1
                c = record.get('centroid') or {}
                print(f"TIC {target['tic']}: {record['status']} centroid={c.get('status')} limit={c.get('limitArcsec')} "
                      f"rotation={(record.get('activity') or {}).get('rotationDays')}", flush=True)
            except Exception as exc:   # one star never stops the others; retried next run
                errors.append({'tic': target['tic'], 'error': str(exc)[:300]})
                traceback.print_exc()
        if stopped:
            break
    payload = {'schema': 1, 'generated': now(), 'selected': len(selected), 'measured': done,
               'deferred': deferred, 'errors': errors, 'checks': result}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, ensure_ascii=False, indent=1, allow_nan=False) + '\n')
    print(f'validation checks shard {args.shard}: {len(selected)} candidates, {done} measured, '
          f'{len(selected) - len(todo)} reused, {deferred} deferred, {len(errors)} errors -> {args.output}')
    return 0


def newest(*sources: dict) -> dict:
    """Newest record per TIC (by checkedAtUtc; a later source wins a tie)."""
    result: dict = {}
    for checks in sources:
        for tic, record in checks.items():
            if (record.get('checkedAtUtc') or '') >= (result.get(tic, {}).get('checkedAtUtc') or ''):
                result[tic] = record
    return result


def merge(parts: list[Path], output: Path, previous: Path | None = None) -> int:
    """Newest record per TIC of all jobs; earlier records of TICs no job reached are kept."""
    payloads = [json.loads(p.read_text(encoding='utf-8')) for p in parts if p.is_file()]
    result = newest(dict(_load(previous)) if previous else {}, *((p.get('checks') or {}) for p in payloads))
    merged = {'schema': 1, 'generated': now(), 'measurementVersion': MEASUREMENT_VERSION,
              'measured': sum(p.get('measured') or 0 for p in payloads),
              'deferred': sum(p.get('deferred') or 0 for p in payloads),
              'errors': [e for p in payloads for e in p.get('errors') or []],
              'checks': {k: result[k] for k in sorted(result, key=int)}}
    output.write_text(json.dumps(merged, ensure_ascii=False, indent=1, allow_nan=False) + '\n')
    _load.cache_clear()
    print(f'validation checks merged from {len(payloads)} jobs: {len(result)} records, {merged["deferred"]} deferred -> {output}')
    return 0


def adopt(incoming: Path = INCOMING, checks: Path = CHECKS) -> int:
    """Start of a pipeline stage: take the newer incoming records into validation_checks.json. The incoming file is
    kept (a measurement run may be writing it meanwhile); adopting again changes nothing."""
    current, new = _load(checks), _load(incoming)
    taken = {t: r for t, r in new.items() if (r.get('checkedAtUtc') or '') > (current.get(t, {}).get('checkedAtUtc') or '')}
    if not taken:
        print(f'validation checks: nothing new to adopt ({len(new)} incoming records already in {checks.name})')
        return 0
    payload = json.loads(checks.read_text(encoding='utf-8')) if checks.is_file() else {'schema': 1}
    result = {**current, **taken}
    payload.update(generated=now(), measurementVersion=MEASUREMENT_VERSION,
                   checks={k: result[k] for k in sorted(result, key=int)})
    checks.write_text(json.dumps(payload, ensure_ascii=False, indent=1, allow_nan=False) + '\n')
    _load.cache_clear()
    print(f'validation checks: {len(taken)} new records adopted into {checks.name} ({len(result)} in total)')
    return 0


# ------------------------------------------------------------------------------- published files

REVIEW_PREFIX = ' Zusammengefuehrte Pruefhinweise: '


def _reason(reason: str, flags: list, assessment: dict) -> str:
    """Decision reason with the current failure sentences and review flag list."""
    head = reason.split(REVIEW_PREFIX)[0].rstrip()
    tail = reason.split(REVIEW_PREFIX, 1)[1].split('.', 1)[1] if REVIEW_PREFIX in reason else ''
    for text in FAILURE_TEXT.values():
        head = head.replace(' ' + text, '').replace(text, '').rstrip()
    head += failure_text(assessment)
    return head + (REVIEW_PREFIX + ', '.join(flags) + '.' if flags else '') + tail


def apply_detail(detail: dict, path: Path = CHECKS) -> dict | None:
    """Detail with the assessment rebuilt from the current measurement, or None if nothing changes."""
    from merge_candidate_analyses import canonical_final_decision
    if detail.get('investigationStatus') in ('COMPLETED_CONFIRMED', 'COMPLETED_FALSE_POSITIVE'):
        return None
    analysis = detail.get('analysisIntegration') or {}
    native = (analysis.get('sources') or {}).get('native_v3') or {}
    if native.get('status') != 'CURRENT':
        return None
    m = native['metrics']
    old = detail.get('candidateAssessment') or {}
    new = assess_with_checks(m, checks_for(detail.get('tic'), m, path))
    if new == old:
        return None
    flags = merged_flags(analysis.get('reviewFlags'), old, new)
    reason = _reason(detail.get('decisionReason') or '', flags, new)
    analysis = {**analysis, 'candidateAssessment': new, 'reviewFlags': flags, 'reviewRequired': bool(flags),
                'decision': {**(analysis.get('decision') or {}), 'score': new['score']}}
    out = {**detail, 'candidateAssessment': new, 'evidenceScore': new['score'], 'multiMethodScore': new['score'],
           'analysisIntegration': analysis, 'analysisReviewRequired': bool(flags),
           'decisionReason': reason, 'reason': reason}
    if 'multi_method_score' in detail:
        out['multi_method_score'] = new['score']
    if detail.get('finalDecision'):
        old_final = detail['finalDecision']
        diagnostic = {**old_final, 'status': old_final.get('diagnosticStatus', old_final.get('status')),
                      'reason': old_final.get('diagnosticReason', old_final.get('reason'))}
        out['finalDecision'] = canonical_final_decision(diagnostic, analysis, reason, detail.get('nextStep') or '')
    return out


SUMMARY_FIELDS = ('candidateAssessment', 'evidenceScore', 'multiMethodScore', 'decisionReason', 'analysisReviewRequired')


def publish(dashboard: Path = DASHBOARD, path: Path = CHECKS) -> int:
    summary_path = dashboard / 'candidates-summary.json'
    summary = json.loads(summary_path.read_text(encoding='utf-8'))
    changed = 0
    for i, row in enumerate(summary['candidates']):
        detail_path = dashboard / row['detailsPath']
        detail = apply_detail(json.loads(detail_path.read_text(encoding='utf-8')), path)
        if detail is None:
            continue
        detail_path.write_text(json.dumps(detail, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
        summary['candidates'][i] = {**row, **{k: detail[k] for k in SUMMARY_FIELDS if k in row or k in detail}}
        changed += 1
    if changed:
        summary_path.write_text(json.dumps(summary, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    print(f'validation checks applied to {changed} published candidates')
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('run')
    p.add_argument('--shard', default='0/1')
    p.add_argument('--minutes', type=float, default=90.0, help='stop starting new stars after this many minutes')
    p.add_argument('--summary', type=Path, default=DASHBOARD / 'candidates-summary.json')
    p.add_argument('--previous', type=Path, nargs='*', default=[CHECKS, INCOMING], help='earlier records to reuse')
    p.add_argument('--work', type=Path, default=ROOT.parent / 'validation_work')
    p.add_argument('--output', type=Path, required=True)
    p = sub.add_parser('merge')
    p.add_argument('parts', type=Path, nargs='+')
    p.add_argument('--output', type=Path, default=INCOMING)
    sub.add_parser('adopt')
    sub.add_parser('publish')
    args = parser.parse_args(argv)
    if args.command == 'run':
        return run(args)
    if args.command == 'merge':
        return merge(args.parts, args.output, args.output)
    if args.command == 'adopt':
        return adopt()
    return publish()


if __name__ == '__main__':
    raise SystemExit(main())
