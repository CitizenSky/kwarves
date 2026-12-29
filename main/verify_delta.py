#!/usr/bin/env python3
"""Check that a delta run may take over earlier results: recompute a random sample fresh and compare.

  python3 main/verify_delta.py RUN_DIR [--sample 100] [--workers 4] [--seed 1]

RUN_DIR is a complete reassessment run (reports/reassessment_v3/<stamp>). For a random sample of its candidates the
native reassessment (reassess_v3.worker) runs again from the original light curves into a temporary folder, with
nothing reused. A taken-over result is only valid if the fresh result is identical: same fingerprint, evidence
score, local signal components, events, flags and light curve. Any difference means the fingerprint misses an
input and delta runs must not be used until that is fixed. Read only on RUN_DIR.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import shutil
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

# fields of reassessment.json that later stages add or that name the run, not the measurement
STAGE_FIELDS = ('lightcurve_path', 'manifest_sha256', 'reused_from_run', 'plot_path', 'public_plot_path', 'event_csv',
                'period', 'epoch', 'duration', 'depth')
SUMMARY_STAGE_FIELDS = ('known_observed_sectors', 'native_sectors_reprocessed', 'native_coverage_status', 'plot_file')


def comparable(record: dict) -> dict:
    out = {k: v for k, v in record.items() if k not in STAGE_FIELDS}
    summary = {k: v for k, v in record['summary'].items() if k not in SUMMARY_STAGE_FIELDS}
    # flags that publish_reassessment_v3 appends from the published coverage, not from the measurement
    summary['review_flags'] = [f for f in summary.get('review_flags', []) if f != 'PARTIAL_ARCHIVE_COVERAGE']
    out['summary'] = summary
    return out


def recompute(target: dict, run_dir: str) -> dict:
    import reassess_v3 as R
    stored_dir = Path(run_dir) / f"TIC_{target['TIC']}"
    stored = json.loads((stored_dir / 'reassessment.json').read_text())
    with tempfile.TemporaryDirectory() as tmp:
        R.worker(target, tmp, stored.get('manifest_sha256', ''))
        fresh_dir = Path(tmp) / f"TIC_{target['TIC']}"
        fresh = json.loads((fresh_dir / 'reassessment.json').read_text())
        same_curve = hashlib.sha256((fresh_dir / 'lightcurve.csv').read_bytes()).hexdigest() == \
            hashlib.sha256((stored_dir / 'lightcurve.csv').read_bytes()).hexdigest()
    a, b = comparable(stored), comparable(fresh)
    diff = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k) and k != 'summary')
    diff += sorted(f"summary.{k}" for k in set(a['summary']) | set(b['summary']) if a['summary'].get(k) != b['summary'].get(k))
    if not same_curve:
        diff.append('lightcurve.csv')
    return dict(tic=target['TIC'], fingerprintEqual=stored.get('fingerprint') == fresh.get('fingerprint'),
                scoreStored=stored['summary']['evidence_score'], scoreFresh=fresh['summary']['evidence_score'], differences=diff)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('run_dir', type=Path); ap.add_argument('--sample', type=int, default=100)
    ap.add_argument('--workers', type=int, default=4); ap.add_argument('--seed', type=int, default=1)
    a = ap.parse_args()
    if not (a.run_dir / 'complete.json').exists():
        raise SystemExit(f'not a complete run: {a.run_dir}')
    targets = [t for t in json.loads((a.run_dir / 'targets.json').read_text())
               if (a.run_dir / f"TIC_{t['TIC']}" / 'reassessment.json').exists()]
    sample = random.Random(a.seed).sample(targets, min(a.sample, len(targets)))
    results = []
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        futures = [pool.submit(recompute, t, str(a.run_dir)) for t in sample]
        for f in as_completed(futures):
            results.append(f.result())
    bad = [r for r in results if r['differences'] or not r['fingerprintEqual']]
    report = dict(run=str(a.run_dir), sample=len(results), identical=len(results) - len(bad), different=bad)
    out = a.run_dir.parent / f"verify_delta_{a.run_dir.name}.json"
    out.write_text(json.dumps(report, indent=1))
    print(f"{report['identical']} of {report['sample']} identical; report {out}")
    for r in bad[:10]:
        print(f"  TIC {r['tic']}: fingerprint {'gleich' if r['fingerprintEqual'] else 'anders'}, "
              f"score {r['scoreStored']} -> {r['scoreFresh']}, {r['differences'][:6]}")
    return 0 if not bad else 1


if __name__ == '__main__':
    raise SystemExit(main())
