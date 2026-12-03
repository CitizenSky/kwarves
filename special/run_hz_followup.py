#!/usr/bin/env python3
"""Create/resume a complete follow-up run for every current HZ dashboard entry."""
import argparse,json,os,sqlite3,subprocess,sys
from datetime import datetime
from pathlib import Path

SCRIPTS=Path(__file__).resolve().parents[1]
ROOT=SCRIPTS.parent

import sys as _lifecycle_sys
from pathlib import Path as _LifecyclePath
_lifecycle_sys.path.insert(0, str(_LifecyclePath(__file__).resolve().parents[1] / 'main'))
from candidate_lifecycle import active_targets

def initialize(run):
 if (run/'targets.json').exists():return
 summary=json.loads((SCRIPTS/'dashboard/candidates-summary.json').read_text())
 selected=[row for row in active_targets(summary['candidates']) if row.get('hz') in {'KONSERVATIVE_HZ','OPT_HZ_INNEN','OPT_HZ_AUSSEN'}]
 if not selected:raise RuntimeError('No current HZ candidates')
 targets=[]
 with sqlite3.connect(f'file:{ROOT}/database/planet_hunter.db?mode=ro',uri=True) as db:
  db.row_factory=sqlite3.Row
  for entry in selected:
   detail=json.loads((SCRIPTS/'dashboard'/entry['detailsPath']).read_text())
   candidates=db.execute('SELECT * FROM candidates_v2 WHERE TIC=?',(entry['tic'],)).fetchall()
   chosen=[row for row in candidates if abs(float(row['best_period'])-float(entry['period']))<.0001]
   if len(chosen)!=1:raise RuntimeError(f"Ambiguous DB candidate: TIC {entry['tic']}")
   targets.append({'tic':entry['tic'],'candidate':dict(chosen[0]),'dashboard':detail})
  run.mkdir(parents=True,exist_ok=True)
  with sqlite3.connect(run/'before.db') as backup:db.backup(backup)
 (run/'targets.json').write_text(json.dumps(targets,ensure_ascii=False,indent=2,allow_nan=False))

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--run-dir',type=Path);p.add_argument('--workers',type=int,default=3)
 p.add_argument('--rebuild-dashboard',action='store_true',help='Rebuild local matrix and dashboard after the complete batch; does not push Git')
 p.add_argument('--deep-review',action='store_true',help='Run PRF, period and sensitivity follow-up for every few-event case')
 args=p.parse_args();run=args.run_dir or ROOT/'reports/hz_followup'/datetime.now().strftime('%Y%m%d_%H%M%S')
 initialize(run)
 stages=[['special/hz_catalogue_followup.py','--run-dir',str(run)],
         ['special/hz_followup_batch.py','--run-dir',str(run),'--workers',str(args.workers),'--retry-errors'],
         ['special/finalize_hz_followup.py','--run-dir',str(run)]]
 if args.deep_review:
  deep=ROOT/'reports/hz_deep_followup'/run.name
  stages.extend([['special/hz_deep_followup.py','--source-run',str(run),'--run-dir',str(deep)],
                 ['special/finalize_hz_deep_followup.py','--run-dir',str(deep)]])
 if args.rebuild_dashboard:stages.extend([['main/build_candidate_matrix.py','--no-color-index'],['dashboard/build_dashboard_data.py','--no-auto-update','--require-complete']])
 for stage in stages:subprocess.run([sys.executable,*stage],cwd=SCRIPTS,check=True)
 print('Complete:',run)

if __name__=='__main__':main()
