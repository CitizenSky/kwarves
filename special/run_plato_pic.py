#!/usr/bin/env python3
"""Match every dashboard candidate with the PLATO Input Catalogue (LOPS2PIC2.2.0.1) via Gaia DR3.

Small ADQL queries against the public PLATO ArXiv TAP service (batches of 150 Gaia DR3 ids); the raw
CSV answers are kept per batch and reused on resume. No catalogue bulk download.
--publish-summary writes the compact per-star result to special/plato/plato_pic_results.json, which
main/publish_plato_pic.py adds to the dashboard. Catalogue context only, no evidence points.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import time
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from plato_pic import COLUMNS, PAX_TAP, PIC_RELEASE, TARGET_TABLE, plato_record

SCRIPTS = Path(__file__).resolve().parents[1]
ROOT = SCRIPTS.parent
RESULTS_FILE = SCRIPTS / 'special' / 'plato' / 'plato_pic_results.json'
BATCH = 150


def save(path: Path, data) -> None:
    temp = path.with_suffix(path.suffix + '.tmp')
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=1, allow_nan=False))
    temp.replace(path)


def query(adql: str, cache: Path, refresh: bool = False, attempts: int = 6) -> list[dict]:
    if cache.exists() and not refresh:
        return list(csv.DictReader(io.StringIO(cache.read_text())))
    data = urllib.parse.urlencode({'REQUEST': 'doQuery', 'LANG': 'ADQL', 'FORMAT': 'csv', 'QUERY': adql}).encode()
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(PAX_TAP, data=data, timeout=180) as response:
                body = response.read().decode()
            if not body.startswith(COLUMNS[0]) and not body.startswith('"' + COLUMNS[0]):
                raise RuntimeError('unexpected TAP answer: ' + body[:200])
            cache.write_text(body)
            cache.with_suffix('.adql').write_text(adql)
            return list(csv.DictReader(io.StringIO(body)))
        except Exception:
            if attempt == attempts - 1:
                raise
            time.sleep(min(300, 15 * 2 ** attempt))
    raise RuntimeError('unreachable')


def targets(dashboard: Path) -> list[dict]:
    rows = []
    for candidate in json.loads((dashboard / 'candidates-summary.json').read_text())['candidates']:
        path = dashboard / str(candidate.get('detailsPath') or f"candidate-details/TIC_{candidate['tic']}.json")
        detail = json.loads(path.read_text()) if path.is_file() else {}
        metrics = (((detail.get('analysisIntegration') or {}).get('sources') or {}).get('gaia_dr3') or {}).get('metrics') or {}
        rows.append({'tic': int(candidate['tic']), 'dr3_source_id': str(metrics['source_id']) if metrics.get('source_id') else None,
                     'ra': metrics.get('ra_deg'), 'dec': metrics.get('dec_deg')})
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--run-dir', type=Path)
    parser.add_argument('--dashboard', type=Path, default=SCRIPTS / 'dashboard')
    parser.add_argument('--refresh', action='store_true')
    parser.add_argument('--publish-summary', action='store_true')
    args = parser.parse_args()
    run = args.run_dir or ROOT / 'reports/plato_pic' / datetime.now().strftime('%Y%m%d_%H%M%S')
    run.mkdir(parents=True, exist_ok=True)
    stars = targets(args.dashboard)
    ids = sorted({s['dr3_source_id'] for s in stars if s['dr3_source_id']})
    columns = ','.join(f'"{c}"' for c in COLUMNS)
    hits: dict[str, dict] = {}
    for start in range(0, len(ids), BATCH):
        names = ','.join(f"'Gaia DR3 {sid}'" for sid in ids[start:start + BATCH])
        for row in query(f'SELECT {columns} FROM {TARGET_TABLE} WHERE "StarName" IN ({names})',
                         run / f'pic_batch_{start:05d}.csv', args.refresh):
            hits[row['StarName'].split()[-1]] = row
        print(f'batch {start // BATCH + 1}/{-(-len(ids) // BATCH)}', flush=True)
    records = {str(s['tic']): {'dr3_source_id': s['dr3_source_id'],
                               **plato_record(hits.get(s['dr3_source_id']), ra=s['ra'], dec=s['dec'])} for s in stars}
    counts = Counter(r['status'] for r in records.values())
    result = {'schema': 1, 'release': PIC_RELEASE, 'endpoint': PAX_TAP, 'table': TARGET_TABLE,
              'generated': datetime.now(timezone.utc).isoformat(timespec='seconds'),
              'counts': dict(counts), 'earthDetectable': sum(r.get('earthDetectable', False) for r in records.values()),
              'note': 'PIC catalogue data and noise forecast; PLATO observations start after launch (2027).',
              'stars': records}
    save(run / 'plato_pic_results.json', result)
    if args.publish_summary:
        RESULTS_FILE.parent.mkdir(parents=True, exist_ok=True)
        save(RESULTS_FILE, result)
    print(json.dumps({k: v for k, v in result.items() if k != 'stars'}, indent=1, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
