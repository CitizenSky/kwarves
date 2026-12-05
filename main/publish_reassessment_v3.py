#!/usr/bin/env python3
"""Apply a complete, QC-gated native reassessment transaction; preserve originals."""
import argparse,csv,hashlib,html,json,math,sqlite3,sys
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
from photometry_v3 import VERSION
from candidate_lifecycle import should_investigate
from reassess_v3 import ROOT,SCRIPTS,save


def plot_events(record,path):
    m=record['summary'];rows=[r for r in m['events'] if r['status']=='MEASURED']
    width,height=900,370;parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="900" height="370" fill="white"/>',
        f'<text x="55" y="30" font-family="sans-serif" font-size="19">TIC {record["TIC"]} · neue Einzelereignis-Messungen</text>',
        f'<text x="55" y="54" font-family="sans-serif" font-size="13">P-Hypothese {m["search"]["period"]:.6f} d · signierte Tiefen mit diagnostischen Fehlerbalken</text>']
    if rows:
        xs=[r['center'] for r in rows];ys=[r['depth']*1000 for r in rows];es=[r['error']*1000 for r in rows]
        xmin,xmax=min(xs),max(xs);lo=min(y-e for y,e in zip(ys,es));hi=max(y+e for y,e in zip(ys,es));span=max(hi-lo,.001)
        lo-=span*.1;hi+=span*.1
        X=lambda x:65+780*(x-xmin)/max(xmax-xmin,1)
        Y=lambda y:290-205*(y-lo)/(hi-lo)
        for i in range(5):
            value=lo+(hi-lo)*i/4;y=Y(value)
            parts.append(f'<path d="M65 {y:.2f} H845" stroke="#e2e6e4"/><text x="8" y="{y+4:.2f}" font-family="sans-serif" font-size="11">{value:.3g}</text>')
        for x,y,e in zip(xs,ys,es):parts.append(f'<path d="M{X(x):.2f} {Y(y-e):.2f} V{Y(y+e):.2f}" stroke="#327e8b"/><circle cx="{X(x):.2f}" cy="{Y(y):.2f}" r="3" fill="#327e8b"/>')
        parts.append(f'<text x="65" y="312" font-family="sans-serif" font-size="12">{xmin:.2f}</text><text x="765" y="312" font-family="sans-serif" font-size="12">{xmax:.2f}</text>')
    else:parts.append('<text x="70" y="170" font-family="sans-serif" font-size="17">Keine ausreichend beidseitig abgedeckten Ereignisse.</text>')
    parts.append('<text x="350" y="330" font-family="sans-serif" font-size="13">Zeit [BTJD] · Tiefe [ppt]</text><text x="55" y="355" font-family="sans-serif" font-size="12">Originale TESS-Produkte · keine Planetenbestätigung · keine photometrische Vollständigkeitsgarantie</text></svg>')
    path.write_text(''.join(parts))


def main():
    from masterscript_v2 import compute_hz_class
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--run-dir',type=Path,required=True);args=p.parse_args();run=args.run_dir
    complete=json.loads((run/'complete.json').read_text());targets=json.loads((run/'targets.json').read_text())
    if any(not should_investigate(t['TIC'],t.get('best_period')) for t in targets):raise ValueError('Run contains completed confirmed planets; use a new active-target run instead of overwriting archived cases')
    if complete['targets']!=len(targets) or complete['version']!=VERSION:raise ValueError('Incomplete or incompatible run')
    qc=json.loads((SCRIPTS/'dashboard/quality-control-latest.json').read_text())
    age=(datetime.now(timezone.utc)-datetime.fromisoformat(qc['checked_at_utc'])).total_seconds()
    if not 0<=age<=35*86400:raise ValueError('Scientific QC is missing, future-dated or older than 35 days')
    sha=hashlib.sha256((SCRIPTS/'main/photometry_v3.py').read_bytes()).hexdigest()
    if qc['status']!='PASS' or not qc['native_controls_run'] or qc['core_sha256']!=sha:raise ValueError('Scientific release gate not passed for this core')
    old={c['tic']:c for c in json.loads((run/'backup/candidates-summary.json').read_text())['candidates']}
    records=[]
    for target in targets:
        path=run/f"TIC_{target['TIC']}/reassessment.json";record=json.loads(path.read_text());m=record['summary']
        if record['status']!='COMPLETE' or record['version']!=VERSION:raise ValueError('Invalid target result')
        if record.get('core_sha256')!=sha:raise ValueError('Target was evaluated with a different photometry core')
        chosen={v['sector'] for v in m['products']}
        # a star just taken over from the survey has no published record yet: its known sectors are those reprocessed
        previous=old.get(target['TIC']);available=set(previous.get('observedSectors',[])) if previous else set(chosen)
        m['known_observed_sectors']=sorted(available);m['native_sectors_reprocessed']=sorted(chosen)
        m['native_coverage_status']='PARTIAL_ARCHIVE_COVERAGE' if available-chosen else 'KNOWN_SECTORS_COVERED'
        if available-chosen and 'PARTIAL_ARCHIVE_COVERAGE' not in m['review_flags']:m['review_flags'].append('PARTIAL_ARCHIVE_COVERAGE')
        record['core_sha256']=sha;record['period']=m['search']['period'];record['epoch']=m['search']['epoch'];record['duration']=m['search']['duration'];record['depth']=m['depth']
        relative=f'lightcurves/v3_TIC_{target["TIC"]}_events.svg';plot_events(record,SCRIPTS/'dashboard'/relative);record['plot_path']='scripts/dashboard/'+relative
        record['public_plot_path']=relative;m['plot_file']=relative
        event_csv=path.parent/'events.csv'
        with event_csv.open('w',newline='') as handle:
            writer=csv.DictWriter(handle,fieldnames=['epoch','expected_time','depth_ppt','local_snr','n_in','n_out','visible','robust'],lineterminator='\n');writer.writeheader()
            for r in m['events']:
                writer.writerow({'epoch':r['epoch'],'expected_time':r['center'],'depth_ppt':r.get('depth',0)*1000 if 'depth' in r else None,
                    'local_snr':r.get('snr'),'n_in':r['n_in'],'n_out':r['n_before']+r['n_after'],'visible':r.get('snr',0)>=3,'robust':r.get('snr',0)>=5})
        record['event_csv']=str(event_csv.relative_to(ROOT))
        save(path,record);records.append((target,record))
    with sqlite3.connect(ROOT/'database/planet_hunter.db',timeout=60) as db:
        db.row_factory=sqlite3.Row
        for target,record in records:
            current=db.execute('SELECT id,gaia_id,best_period FROM candidates_v2 WHERE TIC=?',(target['TIC'],)).fetchone()
            if current['id']!=target['id'] or current['gaia_id']!=target['gaia_id']:raise ValueError('Candidate identity changed during reassessment')
            applied=run/'applied.json'
            if not applied.exists() and not math.isclose(current['best_period'],target['best_period'],rel_tol=1e-10):raise ValueError('Candidate ephemeris changed during reassessment')
            m=record['summary'];s=m['search'];r=target['stellar_radius'];depth=m['depth']
            radius=math.sqrt(depth)*r*109.076 if depth and depth>0 and r else None
            notes='NATIVE_V3_REASSESSED;LOCAL_EVIDENCE_NOT_CONFIRMATION'
            hz=compute_hz_class(target['teff'],target['stellar_radius'],s['period'],tic=target['TIC'])
            if m['diagnostic_snr']<7 or m['detected_events']<2:notes+=';REASSESSMENT_NO_SIGNAL'
            db.execute('''UPDATE candidates_v2 SET best_period=?,transit_time=?,duration=?,depth=?,transit_snr=?,transit_count=?,visible_transits=?,
              planet_radius_earth=?,lightcurve_dir=?,fp_oe_flag=0,fp_sec_flag=0,fp_scatter_flag=0,fp_baseline_flag=0,fp_baseline_std_flag=0,
              is_fp=0,oe_ratio=NULL,sec_ratio=NULL,notes=?,status='RECHECK',spc_class='NATIVE_V3_REVIEW',sector_count=?,clean_sector_count=?,sector_quality_summary=?,hz_status=?,hz_class=? WHERE id=? AND TIC=?''',
              (s['period'],s['epoch'],s['duration'],depth,m['diagnostic_snr'],m['covered_events'],m['detected_events'],radius,
               record['lightcurve_path'],notes,len(m['products']),len(m['products']),f"NATIVE_V3;SAP_PDCSAP={'AVAILABLE' if m['sap_pdc'] else 'UNKNOWN'}",hz,hz,target['id'],target['TIC']))
        db.commit()
    info={'targets':len(records),'version':VERSION,'core_sha256':sha,'qc_checked_at_utc':qc['checked_at_utc'],
          'applied_at_utc':datetime.now(timezone.utc).isoformat(),'old_outputs_preserved':True}
    save(run/'applied.json',info);save(run/'published.json',info)
    public=[]
    for target,record in records:
        m=record['summary'];public.append({'tic':target['TIC'],'previous_score':old.get(target['TIC'],{}).get('evidenceScore'),
            'new_score':m['evidence_score'],'period':m['search']['period'],'diagnostic_snr':m['diagnostic_snr'],
            'covered_events':m['covered_events'],'detected_events':m['detected_events'],'review_flags':m['review_flags'],
            'coverage_status':m['native_coverage_status']})
    # Archived signals (confirmed planets, false positives) are not reassessed again; keep their last published entry.
    previous_run=SCRIPTS/'dashboard/reassessment-v3-run.json';done={c['tic'] for c in public}
    archived={tic for tic,c in old.items() if c.get('investigationStatus') in ('COMPLETED_CONFIRMED', 'COMPLETED_FALSE_POSITIVE')}
    if previous_run.exists():
        public+=[c for c in json.loads(previous_run.read_text())['candidates'] if c['tic'] in archived and c['tic'] not in done]
    save(SCRIPTS/'dashboard/reassessment-v3-run.json',{**info,'counts':dict(Counter(c['coverage_status'] for c in public)),'candidates':public,
         'scope':'All existing local transit hypotheses remeasured/refined against cached original SPOC products. Not an exhaustive blind period search; new archive sectors and non-SPOC products are not guaranteed complete.'})
    print(json.dumps(info,indent=2))


if __name__=='__main__':main()
