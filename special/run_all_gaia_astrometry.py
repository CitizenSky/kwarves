#!/usr/bin/env python3
"""Screen every frozen dashboard candidate against Gaia DR3, without fitting orbits.

Preserves exact identifiers, raw TAP responses and unsuccessful-query states.
Resume with the same --run-dir; successful batches are retained unless refreshed.
"""
import argparse
import csv
import hashlib
import json
import shutil
import sqlite3
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from hz_catalogue_followup import check_gaia, save

SCRIPTS = Path(__file__).resolve().parents[1]
ROOT = SCRIPTS.parent
LIMITATIONS = ('Gaia DR3-Katalogprüfung, kein eigener Bahnfit. Auffällige Astrometrie '
               'kann durch stellare Begleiter, Überlagerung oder Messprobleme entstehen. '
               'Mehrere NSS-Lösungstypen sind kein Nachweis mehrerer Planeten. '
               'Die Zahl der Planeten ist mit dieser Prüfung nicht bestimmbar; '
               'unauffällige Werte schließen Planeten nicht aus.')


import sys as _lifecycle_sys
from pathlib import Path as _LifecyclePath
_lifecycle_sys.path.insert(0, str(_LifecyclePath(__file__).resolve().parents[1] / 'main'))
from candidate_lifecycle import active_targets

def initialize(run):
    manifest = run / 'targets.json'
    if manifest.exists():
        return active_targets(json.loads(manifest.read_text()))
    entries = active_targets(json.loads((SCRIPTS / 'dashboard/candidates-summary.json').read_text())['candidates'])
    if not entries or len({c['tic'] for c in entries}) != len(entries):
        raise ValueError('Expected one dashboard entry per TIC')
    with sqlite3.connect(f'file:{ROOT}/database/planet_hunter.db?mode=ro', uri=True) as db:
        db.row_factory = sqlite3.Row
        by_tic = {}
        for row in db.execute('SELECT id,TIC,gaia_id,best_period FROM candidates_v2'):
            by_tic.setdefault(row['TIC'], []).append(dict(row))
    targets = []
    for entry in entries:
        rows = by_tic.get(entry['tic'], [])
        if len(rows) != 1:
            raise ValueError(f"Ambiguous database identity: TIC {entry['tic']}")
        sid = rows[0]['gaia_id']
        if not isinstance(sid, str) or not sid.isdigit():
            raise ValueError(f"Exact numeric Gaia string required: TIC {entry['tic']}")
        targets.append({'tic': entry['tic'], 'candidate': rows[0],
                        'hz': entry.get('hz'), 'matrix_status_before': entry.get('matrixStatus')})
    run.mkdir(parents=True, exist_ok=True)
    save(manifest, targets)
    return targets


def comparison_row(target, report):
    m = report['summary']
    return {'tic': target['tic'], 'input_gaia_id': target['candidate']['gaia_id'],
            'dr3_source_id': report['source_id'], 'hz': target.get('hz'),
            'gaia_status': m['status'], 'ruwe': m.get('ruwe'),
            'excess_noise_mas': m.get('astrometric_excess_noise_mas'),
            'excess_noise_significance_D': m.get('astrometric_excess_noise_significance'),
            'nss_query_complete': m.get('nss_query_complete'),
            'nss_rows': sum(v or 0 for v in m.get('nss_rows', {}).values()) if m.get('nss_query_complete') else None,
            'nss_solution_types': ';'.join(str(s.get('solution_type') or s['table']) for s in m.get('nss_solutions', [])),
            'nss_periods_days': ';'.join(str(s['period_days']) for s in m.get('nss_solutions', []) if s.get('period_days') is not None),
            'duplicated_source': m.get('duplicated_source'),
            'ipd_frac_multi_peak': m.get('ipd_frac_multi_peak'),
            'planet_multiplicity': 'NOT_DETERMINABLE_FROM_DR3_CATALOGUE',
            'interpretation_de': m['interpretation_de']}


def take_over(previous, run, targets):
    """Delta run: Gaia DR3 does not change, so a star keeps its earlier result when TIC and exact Gaia source id are
    unchanged and every catalogue query of that earlier result succeeded. Copies into batch_reused/ (so the
    preserved-query check below still sees one final query file per star) and returns the reused TICs. The earlier
    run is not modified."""
    previous = Path(previous)
    if not (previous / 'complete.json').exists():
        raise ValueError(f'--reuse-from needs a complete run: {previous}')
    before = {t['tic']: t['candidate']['gaia_id'] for t in json.loads((previous / 'targets.json').read_text())}
    finals = {p.parent.name: p for p in previous.glob('batch_*/TIC_*/gaia_queries_final.json')}
    reused = set()
    for t in targets:
        name = f"TIC_{t['tic']}"
        final, review = finals.get(name), previous / name / 'gaia_astrometry_review.json'
        if before.get(t['tic']) != t['candidate']['gaia_id'] or final is None or not review.exists():
            continue
        query = json.loads(final.read_text())
        if any(x.get('status') != 'SUCCESS' for x in query['tables'].values()):
            continue
        dest = run / 'batch_reused' / name
        dest.mkdir(parents=True, exist_ok=True)
        shutil.copy2(final, dest / 'gaia_queries_final.json')
        shutil.copy2(review, dest / 'gaia_astrometry_review.json')
        (run / name).mkdir(exist_ok=True)
        shutil.copy2(review, run / name / 'gaia_astrometry_review.json')
        reused.add(t['tic'])
    save(run / 'reused_from.json', {'run': str(previous), 'reused': len(reused), 'queried': len(targets) - len(reused)})
    print(f'Delta: {len(reused)} Gaia results taken over from {previous}, {len(targets) - len(reused)} to query', flush=True)
    return reused


def run_batch(run, targets, batch_size=75, refresh=False, reuse_from=None):
    fingerprint = hashlib.sha256((run / 'targets.json').read_bytes()).hexdigest()
    stamp = run / 'manifest_fingerprint.json'
    if stamp.exists() and json.loads(stamp.read_text())['sha256'] != fingerprint:
        raise ValueError('Frozen manifest changed; use a new run directory')
    (run / 'complete.json').unlink(missing_ok=True)
    save(stamp, {'sha256': fingerprint, 'targets': len(targets)})
    reused = take_over(reuse_from, run, targets) if reuse_from and not refresh else set()
    todo = [t for t in targets if t['tic'] not in reused]
    def process_batch(start):
        batch = todo[start:start + batch_size]
        folder = run / f'batch_{start:05d}'
        (folder / 'catalogues').mkdir(parents=True, exist_ok=True)
        done = folder / 'complete.json'
        batch_hash = hashlib.sha256(json.dumps(batch, sort_keys=True).encode()).hexdigest()
        if done.exists() and json.loads(done.read_text()).get('sha256') != batch_hash:
            raise ValueError('Batch layout changed; use the original batch size')
        if refresh or not done.exists():
            check_gaia(batch, folder, refresh)
            reports = [json.loads((folder / f"TIC_{t['tic']}/gaia_astrometry_review.json").read_text()) for t in batch]
            if all(r['summary'].get('nss_query_complete') for r in reports):
                save(done, {'sha256': batch_hash})
        for t in batch:
            dest = run / f"TIC_{t['tic']}"
            dest.mkdir(exist_ok=True)
            shutil.copy2(folder / dest.name / 'gaia_astrometry_review.json', dest / 'gaia_astrometry_review.json')
    with ThreadPoolExecutor(max_workers=2) as executor:  # ESA-Archiv drosselt bei mehr parallelen Abfragen
        list(executor.map(process_batch, range(0, len(todo), batch_size)))
    rows = []
    for target in targets:
        path = run / f"TIC_{target['tic']}/gaia_astrometry_review.json"
        report = json.loads(path.read_text())
        if report['TIC'] != target['tic']:
            raise ValueError('Report identity mismatch')
        report['input_gaia_id'] = target['candidate']['gaia_id']
        report['summary']['planet_multiplicity_status'] = 'NOT_DETERMINABLE_FROM_DR3_CATALOGUE'
        report['summary']['limitations_de'] = LIMITATIONS
        save(path, report)
        rows.append(comparison_row(target, report))
    failed_queries = []
    query_count = 0
    for folder in sorted(run.glob('batch_*')):
        for path in folder.glob('TIC_*/gaia_queries_final.json'):
            query_count += 1
            query = json.loads(path.read_text())
            if any(t.get('status') != 'SUCCESS' for t in query['tables'].values()):
                failed_queries.append(str(path))
    if query_count != len(rows):
        raise RuntimeError('Missing or duplicated preserved Gaia queries; do not publish')
    if failed_queries:
        raise RuntimeError(f'{len(failed_queries)} candidates have failed catalogue queries; resume before publishing')
    with (run / 'gaia_astrometry_summary.csv').open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    summary = {'targets': len(rows), 'completed_at_utc': datetime.now(timezone.utc).isoformat(),
               'manifest_sha256': fingerprint,
               'outcomes': dict(Counter(r['gaia_status'] for r in rows)),
               'complete_nss_checks': sum(bool(r['nss_query_complete']) for r in rows),
               'planet_multiplicity_determined': 0, 'limitations_de': LIMITATIONS,
               'reused_from': str(reuse_from) if reused else None, 'reused_results': len(reused),
               'catalogue_files_sha256': {str(p.relative_to(run)): hashlib.sha256(p.read_bytes()).hexdigest()
                                        for p in sorted(run.glob('batch_*/catalogues/*.vot'))},
               'candidates': rows}
    save(run / 'gaia_astrometry_summary.json', summary)
    save(run / 'complete.json', {'targets': len(rows), 'manifest_sha256': fingerprint})
    return summary


def publish_summary(run):
    """Copy the run summary to the dashboard. Archived confirmed planets are no longer screened again;
    their last published Gaia review is kept so that every dashboard candidate stays covered."""
    dashboard = SCRIPTS / 'dashboard'
    summary = json.loads((run / 'gaia_astrometry_summary.json').read_text())
    with (run / 'gaia_astrometry_summary.csv').open(newline='') as handle:
        reader = csv.DictReader(handle); fields = reader.fieldnames; rows = list(reader)
    archived = {c['tic'] for c in json.loads((dashboard / 'candidates-summary.json').read_text())['candidates']
                if c.get('investigationStatus') in ('COMPLETED_CONFIRMED', 'COMPLETED_FALSE_POSITIVE')}
    done = {c['tic'] for c in summary['candidates']}
    previous_json, previous_csv = dashboard / 'gaia-astrometry-run.json', dashboard / 'gaia-astrometry-summary.csv'
    if previous_json.exists():
        summary['candidates'] += [c for c in json.loads(previous_json.read_text())['candidates']
                                  if c['tic'] in archived and c['tic'] not in done]
        summary['targets'] = len(summary['candidates'])
    if previous_csv.exists():
        with previous_csv.open(newline='') as handle:
            rows += [r for r in csv.DictReader(handle) if int(r['tic']) in archived and int(r['tic']) not in done]
    save(previous_json, summary)
    with previous_csv.open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator='\n'); writer.writeheader(); writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-dir', type=Path)
    parser.add_argument('--batch-size', type=int, default=75)
    parser.add_argument('--refresh', action='store_true')
    parser.add_argument('--publish-summary', action='store_true')
    parser.add_argument('--reuse-from', type=Path, help='delta run: keep unchanged results of this earlier complete run')
    args = parser.parse_args()
    if not 1 <= args.batch_size <= 75:
        parser.error('batch-size must be between 1 and 75')
    run = args.run_dir or ROOT / 'reports/gaia_all_candidates' / datetime.now().strftime('%Y%m%d_%H%M%S')
    summary = run_batch(run, initialize(run), args.batch_size, args.refresh, args.reuse_from)
    if args.publish_summary:
        publish_summary(run)
    print(json.dumps({k: v for k, v in summary.items() if k not in {'candidates', 'catalogue_files_sha256'}}, indent=2))
    print('Report:', run)


if __name__ == '__main__':
    main()
