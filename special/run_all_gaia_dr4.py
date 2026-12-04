#!/usr/bin/env python3
"""Screen every dashboard candidate against Gaia DR4, next to the existing Gaia DR3 screening.

DR3 results are read from the published dashboard details and are never changed. For DR4 this
script:

1. reads the gaiadr4 schema and records which tables exist (schema.json),
2. maps each DR3 source_id to DR4 through gaiadr4.dr3_neighbourhood (probable_match; ambiguous or
   missing matches are reported, never guessed),
3. queries gaia_source, the companion-solution tables, the exoplanet-candidate table and the
   variability context (eclipsing binary, Gaia transit, rotation, companion masses),
4. compares DR3 and DR4 per star (gaia_dr4_astrometry.compare_releases),
5. optionally (``--epoch flagged|all``) downloads DR4 epoch astrometry from the ESA archive and runs
   the residual orbit search (gaia_dr4_astrometry.epoch_analysis).

Raw TAP responses are kept per batch; resume with the same --run-dir. Nothing adds evidence points.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import shutil
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from gaia_dr4_astrometry import RELEASE_SCHEMAS, classify_tables, compare_releases, epoch_analysis, summarize_release
import time
from urllib.error import HTTPError, URLError
from xml.etree import ElementTree

from hz_catalogue_followup import save, tap as _tap

SCRIPTS = Path(__file__).resolve().parents[1]
ROOT = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS / 'main'))
from candidate_lifecycle import active_targets  # noqa: E402

TAP_ENDPOINT = 'https://gaia.aip.de/tap/sync'
# ESA archive: same gaiadr4 schema; used when Gaia@AIP is down (e.g. maintenance after a release)
ESA_ENDPOINT = 'https://gea.esac.esa.int/tap-server/tap/sync'
RESULTS_FILE = SCRIPTS / 'special' / 'gaia_dr4' / 'gaia_dr4_results.json'  # compact per-star results, kept in git
SCHEMA = RELEASE_SCHEMAS['DR4']
# Only the columns the summary reads: SELECT * on this table (large per-segment arrays) times out at the
# ESA archive (HTTP 408), while the column subset answers in seconds.
TABLE_COLUMNS = {'vari_rotation_modulation': 'source_id, best_rotation_period'}
LIMITATIONS = ('Gaia-DR4-Katalogprüfung neben DR3. Auffällige Astrometrie kann durch stellare Begleiter, '
               'Überlagerung oder Messprobleme entstehen. Ein erdgroßer Planet ist astrometrisch nicht messbar; '
               'unauffällige Werte schließen kleine Planeten nicht aus. Keine Evidenzpunkte.')


def tap(endpoint: str, query: str, path: Path, refresh: bool = False, attempts: int = 8) -> list[dict]:
    """TAP query with backoff: busy archives (HTTP 429/503, connection limits) are retried, not skipped."""
    for attempt in range(attempts):
        try:
            return _tap(endpoint, query, path, refresh)
        except (HTTPError, URLError, TimeoutError, OSError, ElementTree.ParseError) as error:
            # busy archives answer 429/5xx, or 200 with an HTML error page that is not a VOTable
            busy = isinstance(error, HTTPError) and error.code in {429, 502, 503, 504} or not isinstance(error, HTTPError)
            if not busy or attempt == attempts - 1:
                raise
            time.sleep(min(300, 15 * 2 ** attempt))
    raise RuntimeError('unreachable')


def dr3_reference(dashboard: Path, candidate: dict) -> dict | None:
    """DR3 summary of a candidate as published in its detail file (source_id after DR2->DR3 association)."""
    path = dashboard / str(candidate.get('detailsPath') or f"candidate-details/TIC_{candidate['tic']}.json")
    if not path.is_file():
        return None
    detail = json.loads(path.read_text(encoding='utf-8'))
    source = ((detail.get('analysisIntegration') or {}).get('sources') or {}).get('gaia_dr3') or {}
    metrics = source.get('metrics') or {}
    return metrics if metrics.get('source_id') else None


def initialize(run: Path, dashboard: Path) -> list[dict]:
    manifest = run / 'targets.json'
    if manifest.exists():
        return json.loads(manifest.read_text())
    candidates = active_targets(json.loads((dashboard / 'candidates-summary.json').read_text())['candidates'])
    targets = []
    for candidate in candidates:
        dr3 = dr3_reference(dashboard, candidate)
        targets.append({'tic': int(candidate['tic']), 'period': candidate.get('period'),
                        'dr3_source_id': str(dr3['source_id']) if dr3 else None,
                        'dr3_status': (dr3 or {}).get('status')})
    run.mkdir(parents=True, exist_ok=True)
    save(manifest, targets)
    return targets


def discover_schema(run: Path, refresh: bool = False) -> dict:
    query = f"SELECT table_name FROM tap_schema.tables WHERE schema_name='{SCHEMA}'"
    rows = tap(TAP_ENDPOINT, query, run / 'schema_tables.vot', refresh)
    schema = classify_tables(row['table_name'] for row in rows)
    if not schema['main'] or not schema['dr3_neighbourhood']:
        raise RuntimeError(f'{SCHEMA} lacks gaia_source or dr3_neighbourhood at {TAP_ENDPOINT}')
    save(run / 'schema.json', {**schema, 'endpoint': TAP_ENDPOINT, 'schema': SCHEMA})
    return schema


def resolve(rows: list[dict], dr3_id: str) -> dict:
    links = [r for r in rows if str(r.get('dr3_source_id')) == dr3_id]
    probable = [r for r in links if str(r.get('probable_match')).lower() in {'true', '1'}]
    chosen = probable if probable else links
    if len(chosen) == 1:
        return {'status': 'RESOLVED', 'dr4_source_id': str(chosen[0]['source_id']), 'match_count': len(links),
                'probable_match': bool(probable), 'link': chosen[0]}
    return {'status': 'AMBIGUOUS' if chosen else 'NOT_FOUND', 'dr4_source_id': None, 'match_count': len(links),
            'candidates': [str(r['source_id']) for r in chosen]}


def query_tables(ids: set[str], schema: dict, folder: Path, refresh: bool) -> dict:
    results = {}
    names = ['gaia_source', *schema['nss_tables'], *([schema['planet_table']] if schema['planet_table'] else []),
             *schema['context_tables']]
    for name in names:
        columns = TABLE_COLUMNS.get(name, '*')
        query = f"SELECT {columns} FROM {SCHEMA}.{name} WHERE source_id IN ({','.join(sorted(ids))})"
        try:
            rows = tap(TAP_ENDPOINT, query, folder / f'{name}.vot', refresh) if ids else []
            results[name] = {'status': 'SUCCESS', 'rows': len(rows), 'data': rows}
        except Exception as error:  # a failed table is recorded, never read as "no companion"
            results[name] = {'status': 'ERROR', 'error': str(error), 'data': []}
    return results


def subset(results: dict, source_id: str, stamp: str | None) -> dict:
    tables = {}
    for name, result in results.items():
        data = [row for row in result.get('data', []) if str(row.get('source_id')) == source_id]
        tables[name] = {**result, 'data': data, 'rows': len(data) if result['status'] == 'SUCCESS' else None}
    return {'retrieved_at_utc': stamp, 'tables': tables}


def process_batch(run: Path, batch: list[dict], start: int, schema: dict, refresh: bool) -> None:
    folder = run / f'batch_{start:05d}'
    folder.mkdir(parents=True, exist_ok=True)
    dr3_ids = sorted({t['dr3_source_id'] for t in batch if t['dr3_source_id']})
    links = tap(TAP_ENDPOINT, f"SELECT * FROM {SCHEMA}.dr3_neighbourhood WHERE dr3_source_id IN ({','.join(dr3_ids)})",
                folder / 'dr3_neighbourhood.vot', refresh) if dr3_ids else []
    associations = {sid: resolve(links, sid) for sid in dr3_ids}
    dr4_ids = {a['dr4_source_id'] for a in associations.values() if a['dr4_source_id']}
    results = query_tables(dr4_ids, schema, folder, refresh)
    stamp = datetime.now(timezone.utc).isoformat()
    for target in batch:
        directory = run / f"TIC_{target['tic']}"
        directory.mkdir(exist_ok=True)
        association = associations.get(target['dr3_source_id']) if target['dr3_source_id'] else None
        dr4_id = (association or {}).get('dr4_source_id')
        if not dr4_id:
            summary = {'release': 'DR4', 'status': 'GAIA_SOURCE_UNRESOLVED', 'source_id': None,
                       'association': association, 'evidence_points': 0,
                       'interpretation_de': 'Keine eindeutige DR4-Quelle zur DR3-Identität; fehlende Werte sind kein unauffälliger Befund.'}
        else:
            query = subset(results, dr4_id, stamp)
            save(directory / 'gaia_dr4_queries.json', query)
            try:
                summary = summarize_release(query, dr4_id, 'DR4', schema['nss_tables'], schema['planet_table'])
            except Exception as error:
                summary = {'release': 'DR4', 'status': 'GAIA_SOURCE_UNRESOLVED', 'source_id': dr4_id,
                           'evidence_points': 0, 'error': str(error)}
            summary['association'] = association
        comparison = compare_releases({'status': target['dr3_status']} if target['dr3_status'] else None, summary,
                                      target.get('period'))
        save(directory / 'gaia_dr4_review.json', {'TIC': target['tic'], 'dr3_source_id': target['dr3_source_id'],
                                                  'dr4_source_id': dr4_id, 'release': 'DR4', 'summary': summary,
                                                  'comparison': comparison, 'limitations_de': LIMITATIONS})


def needs_epoch(report: dict, mode: str) -> bool:
    if mode == 'all':
        return bool(report.get('dr4_source_id'))
    comparison = report['comparison']
    return bool(report.get('dr4_source_id')) and (comparison['reviewRequired'] or comparison['companionIndicated']
                                                  or comparison['dr4PlanetCandidate'])


def run_epoch(run: Path, report: dict, refresh: bool) -> dict:
    """Epoch astrometry from the ESA archive (DataLink) and the residual orbit search."""
    import pandas as pd
    directory = run / f"TIC_{report['TIC']}"
    raw = directory / 'epoch_astrometry.csv.gz'
    source_id = int(report['dr4_source_id'])
    if refresh or not raw.exists():
        from astroquery.gaia import Gaia
        data = Gaia.load_data(ids=[source_id], data_release='Gaia DR4', retrieval_type='EPOCH_ASTROMETRY',
                              format='csv', data_structure='DATAMODEL_GAIA')
        frame = pd.concat([table.to_pandas() for tables in data.values() for table in tables])
        frame.to_csv(raw, index=False)
    frame = pd.read_csv(raw)
    return epoch_analysis(frame, source_id)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--run-dir', type=Path)
    parser.add_argument('--dashboard', type=Path, default=SCRIPTS / 'dashboard')
    parser.add_argument('--batch-size', type=int, default=75)
    parser.add_argument('--workers', type=int, default=2, help='parallel TAP batches (Gaia@AIP allows few connections)')
    parser.add_argument('--epoch', choices=['none', 'flagged', 'all'], default='flagged')
    parser.add_argument('--refresh', action='store_true')
    parser.add_argument('--tic', type=int, nargs='*', help='only these TICs (test runs)')
    parser.add_argument('--publish-summary', action='store_true')
    parser.add_argument('--endpoint', choices=['aip', 'esa'], default='aip', help='TAP service (default Gaia@AIP)')
    args = parser.parse_args()
    global TAP_ENDPOINT
    if args.endpoint == 'esa':
        TAP_ENDPOINT = ESA_ENDPOINT
    if not 1 <= args.batch_size <= 75:
        parser.error('batch-size must be between 1 and 75')
    run = args.run_dir or ROOT / 'reports/gaia_dr4_all_candidates' / datetime.now().strftime('%Y%m%d_%H%M%S')
    targets = initialize(run, args.dashboard)
    if args.tic:
        targets = [t for t in targets if t['tic'] in set(args.tic)]
    schema = discover_schema(run, args.refresh)
    print(f"DR4 schema: {len(schema['tables'])} tables; missing: {schema['missing'] or 'none'}", flush=True)

    def batch_job(start):
        process_batch(run, targets[start:start + args.batch_size], start, schema, args.refresh)
        print(f'batch {start // args.batch_size + 1}/{-(-len(targets) // args.batch_size)}', flush=True)
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        list(pool.map(batch_job, range(0, len(targets), args.batch_size)))

    rows, epoch_errors, stars = [], [], {}
    for target in targets:
        path = run / f"TIC_{target['tic']}/gaia_dr4_review.json"
        report = json.loads(path.read_text())
        if args.epoch != 'none' and needs_epoch(report, args.epoch):
            try:
                report['epoch'] = run_epoch(run, report, args.refresh)
            except Exception as error:
                report['epoch'] = {'status': 'EPOCH_UNAVAILABLE', 'error': str(error), 'evidence_points': 0}
                epoch_errors.append(target['tic'])
            save(path, report)
        summary, comparison = report['summary'], report['comparison']
        stars[str(target['tic'])] = {'dr3_source_id': report['dr3_source_id'], 'dr4_source_id': report['dr4_source_id'],
                                     'summary': summary, 'comparison': comparison, 'epoch': report.get('epoch')}
        rows.append({'tic': target['tic'], 'dr3_source_id': report['dr3_source_id'], 'dr4_source_id': report['dr4_source_id'],
                     'dr3_status': comparison['dr3Status'], 'dr4_status': summary['status'],
                     'comparison': comparison['status'], 'review_required': comparison['reviewRequired'],
                     'dr4_ruwe': summary.get('ruwe'), 'dr4_planet_candidate': comparison['dr4PlanetCandidate'],
                     'gaia_eclipsing_binary': comparison['gaiaEclipsingBinary'],
                     'gaia_transit_period_match': bool(comparison['gaiaTransitPeriodMatch']),
                     'epoch_status': (report.get('epoch') or {}).get('status')})
    with (run / 'gaia_dr4_summary.csv').open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    result = {'targets': len(rows), 'completed_at_utc': datetime.now(timezone.utc).isoformat(),
              'endpoint': TAP_ENDPOINT, 'schema': SCHEMA, 'missing_tables': schema['missing'],
              'dr4_outcomes': dict(Counter(r['dr4_status'] for r in rows)),
              'comparison_outcomes': dict(Counter(r['comparison'] for r in rows)),
              'epoch_outcomes': dict(Counter(r['epoch_status'] for r in rows if r['epoch_status'])),
              'epoch_errors': epoch_errors, 'limitations_de': LIMITATIONS,
              'manifest_sha256': hashlib.sha256((run / 'targets.json').read_bytes()).hexdigest(),
              'candidates': rows}
    save(run / 'gaia_dr4_summary.json', result)
    compact = {'schema': 1, 'release': 'DR4', 'endpoint': TAP_ENDPOINT, 'generated': result['completed_at_utc'],
               'missing_tables': schema['missing'], 'limitations_de': LIMITATIONS, 'stars': stars}
    save(run / 'gaia_dr4_results.json', compact)
    if args.publish_summary:
        RESULTS_FILE.parent.mkdir(parents=True, exist_ok=True)
        save(RESULTS_FILE, compact)
        args.dashboard.mkdir(parents=True, exist_ok=True)
        shutil.copy2(run / 'gaia_dr4_summary.csv', args.dashboard / 'gaia-dr4-summary.csv')
        save(args.dashboard / 'gaia-dr4-run.json', {k: v for k, v in result.items() if k != 'candidates'} | {'run_dir': str(run)})
    print(json.dumps({k: v for k, v in result.items() if k != 'candidates'}, indent=2, ensure_ascii=False))
    print('Report:', run)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
