#!/usr/bin/env python3
"""Native reassessment of survey detections: the same evidence points as the matrix candidates.

Each periodic survey detection (primary signal CANDIDATE or REVIEW, not yet a matrix candidate) is
assessed with main/reassess_v3.worker, the code that scores the matrix candidates on the Mac: original
SPOC light curves (TESS-SPOC FFI light curves where a sector has no 2-min data; QLP has no PDCSAP/SAP
pair and is not used), one product per sector, the survey period/epoch/duration as the hypothesis, and
photometry_v3.assess for the events, odd/even, secondary, depth consistency, SAP/PDCSAP and the local
signal score. The evidence points are then main/candidate_assessment.assess_candidate, the policy that
turns the local signal score into the matrix evidenceScore (60 signal + 40 validation points).

Writes survey/data/native_assessments.json (compact, committed). A record is reused while the signal,
the products and the photometry core are unchanged. Light curves and the full reassessment files stay
in --work (not committed). Evidence points rank a detection; they never confirm a planet.

  python3 survey/native_assessment.py --work survey_state/native --minutes 20
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'survey'))
sys.path.insert(0, str(ROOT / 'main'))
import config as C  # noqa: E402
import inventory as I  # noqa: E402

DETECTIONS = C.DATA / 'detections.json'
OUTPUT = C.DATA / 'native_assessments.json'
SUMMARY = ROOT / 'dashboard' / 'candidates-summary.json'
NATIVE_PROVIDERS = ('SPOC', 'TESS-SPOC')
ASSESSED_SIGNALS = ('CANDIDATE', 'REVIEW')
STATUS_ORDER = {'CANDIDATE': 0, 'REVIEW': 1}


def core_sha() -> str:
    return hashlib.sha256((ROOT / 'main' / 'photometry_v3.py').read_bytes()).hexdigest()


def policy_sha() -> str:
    from candidate_assessment import policy_hash
    return policy_hash()


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def primary_signal(detection: dict) -> dict | None:
    """Strongest periodic signal that is a candidate or a review case (as published)."""
    signals = [s for s in detection.get('signals') or [] if s.get('status') in ASSESSED_SIGNALS]
    if not signals:
        return None
    return sorted(signals, key=lambda s: (STATUS_ORDER[s['status']], -(s.get('snr') or 0)))[0]


def hypothesis(signal: dict) -> dict:
    return {k: round(float(signal[k]), 6) for k in ('period', 'epoch', 'duration')}


def targets(detections: list[dict], known: set[int]) -> list[dict]:
    out = []
    for detection in detections:
        tic = int((detection.get('star') or {}).get('tic') or detection.get('tic'))
        signal = primary_signal(detection)
        if tic in known or signal is None:
            continue
        out.append({'tic': tic, 'gaia': (detection.get('star') or {}).get('gaiaDr3'), 'hypothesis': hypothesis(signal)})
    return out


def native_observations(observations: list[dict]) -> list[dict]:
    return [o for o in observations if o['provider'] in NATIVE_PROVIDERS]


def reusable(old: dict | None, target: dict, sectors: list[int], sha: str) -> bool:
    return bool(old) and old.get('status') in ('COMPLETE', 'NO_NATIVE_PRODUCTS') and old.get('coreSha256') == sha \
        and old.get('policySha256') == policy_sha() \
        and old.get('hypothesis') == target['hypothesis'] and old.get('availableSectors') == sectors


def compact(record: dict, target: dict, sectors: list[int], sha: str, observations: list[dict]) -> dict:
    from candidate_assessment import assess_candidate
    m = record['summary']
    assessment = assess_candidate(m)
    search = m['search']
    providers = {o['sector']: o['provider'] for o in observations}
    used = [p['sector'] for p in m['products']]
    return {
        'tic': target['tic'], 'status': 'COMPLETE', 'assessedAtUtc': now(), 'version': record['version'],
        'coreSha256': sha, 'policySha256': assessment['policySha256'],
        'hypothesis': target['hypothesis'], 'availableSectors': sectors,
        'evidenceScore': assessment['score'], 'localSignalScore': m['evidence_score'],
        'scoreComponents': m['score_components'],
        'assessment': {k: assessment[k] for k in ('version', 'status', 'signalPoints', 'signalMaximum', 'validationPoints',
                                                  'validationMaximum', 'reviewFlags')}
                      | {'validations': {k: v['status'] for k, v in assessment['validations'].items()}},
        'reviewFlags': m['review_flags'] + (['FFI_PRODUCTS'] if any(providers.get(s) == 'TESS-SPOC' for s in used) else []),
        'period': search['period'], 'epoch': search['epoch'], 'duration': search['duration'],
        'depth': m['depth'], 'diagnosticSnr': m['diagnostic_snr'],
        'coveredEvents': m['covered_events'], 'detectedEvents': m['detected_events'],
        'oddEven': m['odd_even_status'], 'secondary': m['secondary_status'], 'depthStability': m['depth_status'],
        'sapPdc': m['sap_pdc_status'],
        'products': [{'product': p['product'], 'sector': p['sector'], 'provider': providers.get(p['sector']),
                      'sha256': p['sha256']} for p in m['products']],
        'productErrors': [e['product'] for e in m.get('product_errors') or []],
        'evidencePointsNote': 'Same native reassessment and evidence policy as the matrix candidates; not a confirmation.',
    }


def assess_target(target: dict, observations: list[dict], work: Path, sha: str) -> dict:
    from reassess_v3 import worker
    sectors = [o['sector'] for o in observations]
    if not observations:
        return {'tic': target['tic'], 'status': 'NO_NATIVE_PRODUCTS', 'assessedAtUtc': now(), 'coreSha256': sha,
                'policySha256': policy_sha(),
                'hypothesis': target['hypothesis'], 'availableSectors': sectors, 'evidenceScore': None,
                'note': 'Only QLP light curves: no PDCSAP/SAP pair for the native reassessment.'}
    folder = work / 'lightcurves' / f"TIC_{target['tic']}"
    paths = [str(I.download(product, folder)) for product in I.product_files(observations)]
    h = target['hypothesis']
    row = {'id': f"survey-{target['tic']}", 'TIC': target['tic'], 'gaia_id': target['gaia'],
           'best_period': h['period'], 'transit_time': h['epoch'], 'duration': h['duration'], 'products': paths}
    run = work / 'runs'
    run.mkdir(parents=True, exist_ok=True)
    _, score = worker(row, str(run), 'survey')
    if score is None:
        return {'tic': target['tic'], 'status': 'COMPLETED_CONFIRMED', 'assessedAtUtc': now(), 'coreSha256': sha,
                'hypothesis': h, 'availableSectors': sectors, 'evidenceScore': None}
    record = json.loads((run / f"TIC_{target['tic']}" / 'reassessment.json').read_text())
    return compact(record, target, sectors, sha, observations)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--detections', type=Path, default=DETECTIONS)
    parser.add_argument('--output', type=Path, default=OUTPUT)
    parser.add_argument('--summary', type=Path, default=SUMMARY)
    parser.add_argument('--work', type=Path, default=C.ROOT.parent / 'survey_state' / 'native')
    parser.add_argument('--minutes', type=float, default=20.0, help='stop starting new stars after this many minutes')
    args = parser.parse_args(argv)
    start = time.monotonic()
    detections = json.loads(args.detections.read_text())['detections'] if args.detections.is_file() else []
    known = {int(c['tic']) for c in json.loads(args.summary.read_text())['candidates']} if args.summary.is_file() else set()
    old = {int(k): v for k, v in (json.loads(args.output.read_text()).get('assessments') or {}).items()} \
        if args.output.is_file() else {}
    selected = targets(detections, known)
    sha = core_sha()
    inventory = {}
    tics = [t['tic'] for t in selected]
    for i in range(0, len(tics), C.INVENTORY_BATCH):
        inventory.update(I.inventory_batch(tics[i:i + C.INVENTORY_BATCH]))
    result, done, reused, errors, deferred = {}, 0, 0, [], 0
    for target in selected:
        observations = native_observations(inventory.get(target['tic'], []))
        sectors = [o['sector'] for o in observations]
        previous = old.get(target['tic'])
        if reusable(previous, target, sectors, sha):
            result[target['tic']] = previous
            reused += 1
            continue
        if time.monotonic() - start > args.minutes * 60:
            if previous:
                result[target['tic']] = previous   # kept until reassessed; publish marks an outdated core
            deferred += 1
            continue
        try:
            result[target['tic']] = assess_target(target, observations, args.work, sha)
            done += 1
            print(f"TIC {target['tic']}: {result[target['tic']]['status']} score={result[target['tic']].get('evidenceScore')}", flush=True)
        except Exception as exc:  # one star never stops the others; it is retried next run
            errors.append({'tic': target['tic'], 'error': str(exc)[:300]})
            traceback.print_exc()
            if previous:
                result[target['tic']] = previous
    payload = {'schema': 1, 'generated': now(), 'coreSha256': sha, 'selected': len(selected),
               'errors': errors, 'deferred': deferred,
               'assessments': {str(k): result[k] for k in sorted(result)}}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, ensure_ascii=False, indent=1, allow_nan=False) + '\n')
    print(f'native reassessment: {len(selected)} detections, {done} assessed, {reused} reused, '
          f'{deferred} deferred, {len(errors)} errors -> {args.output}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
