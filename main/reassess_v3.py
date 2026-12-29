#!/usr/bin/env python3
"""Immutable, resumable native-TESS reassessment of every existing candidate."""
from __future__ import annotations
import argparse,hashlib,json,os,shutil,sqlite3,subprocess,sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor,as_completed
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
from astropy.io import fits
from photometry_v3 import VERSION,CONFIG,prepare,assess
from candidate_lifecycle import active_targets, should_investigate

SCRIPTS=Path(__file__).resolve().parents[1];ROOT=SCRIPTS.parent


def save(path,value):
    def clean(x):
        if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
        if isinstance(x,(list,tuple)):return [clean(v) for v in x]
        if isinstance(x,np.generic):x=x.item()
        if isinstance(x,float) and not np.isfinite(x):return None
        return x
    tmp=path.with_suffix(path.suffix+'.tmp');tmp.write_text(json.dumps(clean(value),ensure_ascii=False,indent=2,allow_nan=False));tmp.replace(path)


# [de] QLP-Lichtkurven (MIT Quick-Look Pipeline, aus Vollbildern) haben kein PDCSAP; ihr systematikbereinigter
# Fluss SYS_RM_FLUX nimmt dessen Platz ein, wie im Survey. SAP_FLUX bleibt der Vergleich.
def native_flux_column(names):
    """PDCSAP_FLUX (SPOC, TESS-SPOC) or SYS_RM_FLUX (QLP, systematics-removed, not detrended)."""
    return 'PDCSAP_FLUX' if 'PDCSAP_FLUX' in names else 'SYS_RM_FLUX' if 'SYS_RM_FLUX' in names else None


def is_legacy_qlp(names,name):
    """Older QLP products (up to about sector 55) carry only SAP_FLUX and the spline-detrended KSPSAP_FLUX.
    KSPSAP removes part of long or deep transits, so the raw SAP_FLUX is used instead (2026-12-19: 6,301 QLP
    sectors of 2,200 stars were dropped before). Without a second flux there is no SAP/PDC comparison."""
    return provider(name)=='QLP' and native_flux_column(names) is None and 'SAP_FLUX' in names


def provider(name):
    return 'QLP' if '_qlp_' in name else 'TESS-SPOC' if 'tess-spoc' in name else 'SPOC'


def product_rank(product):
    """Per sector: SPOC/TESS-SPOC before QLP, then the cadence closest to 120 s."""
    return (product.get('provider')=='QLP',abs(np.log(max(product['cadence_seconds'],1)/120)))


def load_product(path,tic):
    with fits.open(path,memmap=False) as h:
        if int(h[0].header.get('TICID',-1))!=tic:raise ValueError('Original FITS TIC mismatch')
        d=h[1].data;names=set(d.names);legacy=is_legacy_qlp(names,Path(path).name)
        column='SAP_FLUX' if legacy else native_flux_column(names)
        if column is None or not {'TIME','SAP_FLUX','QUALITY'}<=names:
            raise ValueError('No systematics-corrected flux (PDCSAP_FLUX, SYS_RM_FLUX) and no legacy QLP SAP_FLUX')
        t=np.array(d['TIME'],dtype=float);pdc=np.array(d[column],dtype=float);sap=np.array(d['SAP_FLUX'],dtype=float)
        mask=np.isfinite(t)&np.isfinite(pdc)&np.isfinite(sap)&(d['QUALITY']==0)&(pdc>0)&(sap>0)
        t,pdc,sap=t[mask],pdc[mask],sap[mask]
        time,flux=prepare(t,pdc)
        if not legacy:
            st,sf=prepare(t,sap)
            if not np.array_equal(time,st):raise ValueError('SAP/PDC sampling differs')
        result={'time':time,'flux':flux,'sector':int(h[0].header['SECTOR']),'legacy_sap_only':legacy,
                'product':Path(path).name,'provider':provider(Path(path).name),'crowdsap':h[1].header.get('CROWDSAP'),
                'cadence_seconds':float(np.median(np.diff(time))*86400)}
        if not legacy:result['sap']=sf  # legacy QLP: one flux only, so no SAP/PDC comparison for this sector
    return result


def worker(target,run_path,manifest_hash):
    if not should_investigate(target['TIC'],target.get('best_period')):return target['TIC'],None
    run=Path(run_path);folder=run/f"TIC_{target['TIC']}";folder.mkdir(exist_ok=True)
    out=folder/'reassessment.json'
    core_hash=hashlib.sha256((SCRIPTS/'main/photometry_v3.py').read_bytes()).hexdigest()
    signatures={path:{'size':Path(path).stat().st_size,'mtime_ns':Path(path).stat().st_mtime_ns} for path in target['products']}
    fingerprint=hashlib.sha256(json.dumps({'target':target,'version':VERSION,'config':CONFIG,'core_sha256':core_hash,'original_signatures':signatures},sort_keys=True).encode()).hexdigest()
    if out.exists():
        old=json.loads(out.read_text())
        if old.get('fingerprint')==fingerprint and old.get('status')=='COMPLETE':
            # result taken over from an earlier run (--reuse-from): same inputs, code and settings; only the path moves
            if old.get('lightcurve_path')!=str(folder/'lightcurve.csv'):
                old['reused_from_run']=old.get('reused_from_run') or str(Path(old['lightcurve_path']).parent.parent)
                old['lightcurve_path']=str(folder/'lightcurve.csv')
                save(out,old)
            return target['TIC'],old['summary']['evidence_score']
    products=[];errors=[]
    for path in target['products']:
        try:products.append(load_product(path,target['TIC']))
        except Exception as e:errors.append({'product':Path(path).name,'error':str(e)})
    if not products:raise RuntimeError(f"TIC {target['TIC']}: no usable originals: {errors}")
    # One cadence/reduction per sector avoids counting the same photons twice.
    chosen={}
    for p in products:
        key=p['sector'];rank=product_rank(p)
        if key not in chosen or rank<chosen[key][0]:chosen[key]=(rank,p)
    products=[value[1] for _,value in sorted(chosen.items())]
    result=assess(products,target['best_period'],target['transit_time'],target['duration'])
    t=np.concatenate([p['time'] for p in products]);f=np.concatenate([p['flux'] for p in products]);order=np.argsort(t)
    # New products, never overwrite the historical cache.
    curve=folder/'lightcurve.csv'
    curve.unlink(missing_ok=True)   # may be a hard link into an earlier run (--reuse-from): never write through it
    np.savetxt(curve,np.column_stack((t[order],f[order])),delimiter=',',header='time,flux',comments='',fmt='%.12g')
    provenance=[]
    byname={Path(path).name:path for path in target['products']}
    for p in products:
        path=Path(byname[p['product']]);provenance.append({'product':p['product'],'sector':p['sector'],
            'cadence_seconds':p['cadence_seconds'],'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'native_path':str(path)})
    result['products']=provenance;result['product_errors']=errors
    if errors:result['review_flags'].append('PARTIAL_NATIVE_PRODUCT_COVERAGE')
    # QLP flux is not corrected for the light of neighbour stars: depths can be too shallow.
    if any(p.get('provider')=='QLP' for p in products):result['review_flags'].append('QLP_FLUX_NOT_DILUTION_CORRECTED')
    if any(p.get('legacy_sap_only') for p in products):result['review_flags'].append('QLP_LEGACY_SAP_ONLY')
    record={'TIC':target['TIC'],'candidate_id':target['id'],'input_gaia_id':target['gaia_id'],
            'input_period':target['best_period'],'input_epoch':target['transit_time'],
            'fingerprint':fingerprint,'manifest_sha256':manifest_hash,'status':'COMPLETE','version':VERSION,
            'lightcurve_path':str(curve),'summary':result,'core_sha256':core_hash,'original_signatures':signatures}
    save(out,record)
    return target['TIC'],result['evidence_score']


def initialize(run,inventory):
    run.mkdir(parents=True,exist_ok=True)
    manifest=run/'targets.json'
    if manifest.exists():return active_targets(json.loads(manifest.read_text()))
    backup=run/'backup';backup.mkdir(exist_ok=True)
    with sqlite3.connect(f'file:{ROOT}/database/planet_hunter.db?mode=ro',uri=True) as db:
        with sqlite3.connect(backup/'planet_hunter.db') as copy:db.backup(copy)
        db.row_factory=sqlite3.Row
        rows=[dict(r) for r in db.execute('SELECT id,TIC,gaia_id,best_period,transit_time,duration,depth,stellar_radius,teff,hz_status FROM candidates_v2 ORDER BY TIC')]
    rows=active_targets(rows)
    data=json.loads(inventory.read_text());targets=[]
    for row in rows:
        paths=sorted(set(data.get(str(row['TIC']),[])))
        if not paths:raise ValueError(f"Missing native products: TIC {row['TIC']}")
        targets.append({**row,'products':paths})
    for name in ['candidates-summary.json','gaia-companion-run.json','gaia-astrometry-run.json']:
        shutil.copy2(SCRIPTS/'dashboard'/name,backup/name)
    shutil.copytree(SCRIPTS/'dashboard/candidate-details',backup/'candidate-details')
    shutil.copytree(ROOT/'candidate_matrix',backup/'candidate_matrix',symlinks=True)
    save(manifest,targets)
    save(run/'run_inputs.json',{'version':VERSION,'config':CONFIG,'git_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=SCRIPTS,text=True).strip(),
        'started_utc':datetime.now(timezone.utc).isoformat(),'originals_are_read_only':True,'historical_lightcurves_untouched':True})
    return targets


def seed_from(previous,run,targets):
    """Delta run: take over the per-candidate results of an earlier complete run. reassessment.json and events.csv
    are copied (later stages rewrite them), lightcurve.csv is hard-linked (written only after an unlink). worker()
    then recomputes exactly the candidates whose fingerprint (target incl. products, version, settings, photometry
    core, file sizes and times) differs. The earlier run is never modified."""
    previous=Path(previous);taken=0
    if not (previous/'complete.json').exists():raise ValueError(f'--reuse-from needs a complete run: {previous}')
    for t in targets:
        src=previous/f"TIC_{t['TIC']}";dst=run/f"TIC_{t['TIC']}"
        if not (src/'reassessment.json').exists() or (dst/'reassessment.json').exists():continue
        dst.mkdir(parents=True,exist_ok=True)
        for name in ('reassessment.json','events.csv'):
            if (src/name).exists():shutil.copy2(src/name,dst/name)
        if (src/'lightcurve.csv').exists():
            try:os.link(src/'lightcurve.csv',dst/'lightcurve.csv')
            except OSError:shutil.copy2(src/'lightcurve.csv',dst/'lightcurve.csv')
        taken+=1
    save(run/'reused_from.json',{'run':str(previous),'candidates_offered':taken,'seeded_utc':datetime.now(timezone.utc).isoformat()})
    print(f'Delta: {taken} earlier results offered from {previous}; unchanged fingerprints are reused',flush=True)
    return taken


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--run-dir',type=Path,required=True)
    p.add_argument('--reuse-from',type=Path,help='earlier complete run whose unchanged results are taken over (delta run)')
    p.add_argument('--inventory',type=Path,default=Path('/private/tmp/astro-original-lc-inventory.json'));p.add_argument('--workers',type=int,default=4)
    p.add_argument('--limit',type=int);args=p.parse_args()
    targets=initialize(args.run_dir,args.inventory);fingerprint=hashlib.sha256((args.run_dir/'targets.json').read_bytes()).hexdigest()
    if args.reuse_from:seed_from(args.reuse_from,args.run_dir,targets)
    history=args.run_dir/'processing_versions.json'
    versions=json.loads(history.read_text()) if history.exists() else []
    core_hash=hashlib.sha256((SCRIPTS/'main/photometry_v3.py').read_bytes()).hexdigest()
    versions.append({'version':VERSION,'core_sha256':core_hash,'config':CONFIG,'started_utc':datetime.now(timezone.utc).isoformat()})
    save(history,versions)
    (args.run_dir/'complete.json').unlink(missing_ok=True)
    selected=targets[:args.limit] if args.limit else targets;completed=0;failures=[]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        tasks={pool.submit(worker,t,str(args.run_dir),fingerprint):t['TIC'] for t in selected}
        for future in as_completed(tasks):
            tic=tasks[future]
            try:_,score=future.result();completed+=1;print(f'DONE {tic} score={score} {completed}/{len(selected)}',flush=True)
            except Exception as e:failures.append({'tic':tic,'error':str(e)});print(f'ERROR {tic}: {e}',flush=True)
            save(args.run_dir/'progress.json',{'completed':completed,'selected':len(selected),'targets':len(targets),'failures':failures,'manifest_sha256':fingerprint})
    if failures:raise RuntimeError(f'{len(failures)} targets failed; resume same run')
    if len(selected)!=len(targets):return
    save(args.run_dir/'complete.json',{'targets':len(targets),'manifest_sha256':fingerprint,'version':VERSION,'finished_utc':datetime.now(timezone.utc).isoformat()})


if __name__=='__main__':main()
