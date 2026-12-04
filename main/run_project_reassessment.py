#!/usr/bin/env python3
"""Single supported entry point for QC-gated, original-data reassessments."""
import argparse,json,os,re,subprocess,sys
from datetime import datetime
from pathlib import Path
from candidate_lifecycle import active_targets

SCRIPTS=Path(__file__).resolve().parents[1];ROOT=SCRIPTS.parent

def product_tic(name):
    """TIC of an original light curve: SPOC (...-s0006-0000000029629659-...) or TESS-SPOC HLSP (..._0000000029629659-s0033_...)."""
    match=re.search(r's\d{4}-(\d{16})-',name) or re.search(r'(\d{16})-s\d{4}',name)
    return int(match[1]) if match else None


def matrix_targets(db=None):
    """Active TICs of the matrix itself, so stars just taken over (survey import) are included."""
    import sqlite3
    db=db or ROOT/'database/planet_hunter.db'
    with sqlite3.connect(f'file:{db}?mode=ro',uri=True) as conn:
        rows=[{'TIC':int(r[0]),'best_period':r[1]} for r in conn.execute('SELECT TIC,best_period FROM candidates_v2')]
    return {r['TIC'] for r in active_targets(rows)}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-dir',type=Path,default=ROOT/'reports/reassessment_v3'/datetime.now().strftime('%Y%m%d_%H%M%S'))
    parser.add_argument('--workers',type=int,default=4)
    args=parser.parse_args();args.run_dir.mkdir(parents=True,exist_ok=True)
    inventory=args.run_dir/'original_inventory.json'
    if not inventory.exists():
        ids=matrix_targets();rows={}
        for base in [Path.home()/'.lightkurve/cache',ROOT/'tess_fits']:
            for path in base.rglob('*lc.fits'):
                tic=product_tic(path.name)
                if tic in ids:rows.setdefault(tic,[]).append(str(path))
        missing=ids-{int(k) for k in rows}
        if missing:raise RuntimeError(f'{len(missing)} targets lack original files; acquire originals before reassessment')
        inventory.write_text(json.dumps(rows))
    stages=[
        ['main/quality_control.py','--native'],
        ['main/reassess_v3.py','--run-dir',str(args.run_dir),'--inventory',str(inventory),'--workers',str(args.workers)],
        ['main/publish_reassessment_v3.py','--run-dir',str(args.run_dir)],
        ['main/export_native_lightcurves.py','--run-dir',str(args.run_dir),'--workers',str(args.workers)],
        ['main/refresh_hz_classes.py','--report',str(args.run_dir/'hz_classes.json')],
        ['main/build_candidate_matrix.py','--no-color-index'],
        ['dashboard/build_dashboard_data.py','--no-auto-update','--offline-cache','--require-complete'],
        ['main/publish_rv_feasibility.py','--refresh-tic'],
        ['main/publish_dace_rv.py'],
        ['main/publish_earth_similarity.py'],
        ['main/single_transit_search.py','--inventory',str(inventory)],
        ['main/publish_single_transits.py'],
        ['main/publish_gaia_dr4.py'],
        ['main/publish_plato_pic.py'],
        ['main/publish_ffi_check.py'],
        ['main/publish_tess_recheck.py'],
        ['main/publish_survey_detections.py'],
        ['main/quality_control.py','--native']]
    state={'run':str(args.run_dir),'stages':[],'status':'RUNNING'}
    for number,command in enumerate(stages,1):
        log=args.run_dir/f'{number:02d}_{Path(command[0]).stem}.log'
        state['stages'].append({'command':command,'status':'RUNNING','log':str(log)})
        (args.run_dir/'status.json').write_text(json.dumps(state,indent=2))
        with log.open('w') as output:
            result=subprocess.run([sys.executable,*command],cwd=SCRIPTS,stdout=output,stderr=subprocess.STDOUT)
        state['stages'][-1]['status']='PASS' if result.returncode==0 else 'FAIL'
        if result.returncode:
            state['status']='FAIL';(args.run_dir/'status.json').write_text(json.dumps(state,indent=2))
            raise RuntimeError(f'Reassessment stopped at {command[0]}; inspect {log}')
    state['status']='PASS';(args.run_dir/'status.json').write_text(json.dumps(state,indent=2))
    print('Native reassessment and scientific QC passed:',args.run_dir)
    print('Run dashboard tests/build before publishing. GitHub Pages repeats scientific QC before deployment.')

if __name__=='__main__':
    os.environ.setdefault('OPENBLAS_NUM_THREADS','1');os.environ.setdefault('OMP_NUM_THREADS','1')
    raise SystemExit(main())
