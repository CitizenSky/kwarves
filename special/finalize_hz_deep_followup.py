#!/usr/bin/env python3
"""Publish a complete frozen deep HZ batch, with no candidate promotions."""
import argparse,csv,hashlib,json,shutil
from collections import Counter
from datetime import datetime,timezone
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from hz_followup_batch import save
from hz_deep_followup import sector_data,pixel_difference,official_prf,prf_stamp,SOURCE_LABELS,select_anchor
from scipy.optimize import lsq_linear

def redraw_prf(run,r,target):
 m=r['summary'];source=m.get('source_model')
 if not source:return
 batch=Path(r['source_batch']);target={**target,'gaia_metrics':json.loads((batch/f"TIC_{r['TIC']}/gaia_astrometry_review.json").read_text())['summary']}
 base=json.loads((batch/f"TIC_{r['TIC']}/hz_followup.json").read_text())
 info=next(s for s in base['sector_reports'] if s['sector']==m['anchor_sector'])
 tpf,t,cube,_,x,y=sector_data(info,target)
 diff,_,image,*_=pixel_difference(t,cube,m['anchor_btjd'],r['duration'])
 shift=source['scene_shift_pixels'];positions=source['scene_sources'];x,y=positions[0]['x'],positions[0]['y']
 prf,_=official_prf(tpf,x,y,run/'prf_cache')
 design=np.column_stack([*[prf_stamp(prf,p['x']+shift[0],p['y']+shift[1],image.shape).ravel() for p in positions],np.ones(image.size)])
 coef=lsq_linear(design,image.ravel(),bounds=([0]*len(positions)+[-np.inf],[np.inf]*(len(positions)+1))).x
 model=(design@coef).reshape(image.shape);diff=diff.reshape(image.shape)
 fig,ax=plt.subplots(1,3,figsize=(12,3.6),constrained_layout=True)
 ax[0].imshow(image,origin='lower');ax[0].set_title('Out-of-event image')
 ax[1].imshow(model,origin='lower');ax[1].set_title('Official SPOC PRF scene model')
 limit=max(float(np.max(np.abs(diff))),1e-8)
 im=ax[2].imshow(diff,origin='lower',cmap='RdBu_r',vmin=-limit,vmax=limit)
 ax[2].set_title(source['status'],fontsize=8);fig.colorbar(im,ax=ax[2],label='Signed depth (electron/s; + dimming)',shrink=.8)
 for a in ax:a.scatter([x],[y],marker='+',c='lime',label='Gaia target position');a.legend(fontsize=7,loc='lower left')
 fig.suptitle(f"TIC {r['TIC']} S{m['anchor_sector']}: source screening; low SNR does not locate a planet",fontsize=10)
 path=run/f"TIC_{r['TIC']}_deep_prf.png";fig.savefig(path,dpi=140);plt.close(fig)
 return path

def finalize(run,dashboard):
 targets=json.loads((run/'targets.json').read_text());reports=[]
 for t in targets:
  r=json.loads((run/f"TIC_{t['tic']}/deep_review.json").read_text())
  if r['TIC']!=t['tic'] or r['candidate_id']!=t['candidate']['id']:raise RuntimeError('Identity mismatch')
  parent=json.loads((Path(r['source_batch'])/f"TIC_{t['tic']}/hz_followup.json").read_text());anchor=select_anchor(parent['event_measurements'])
  if anchor['sector']!=r['summary']['anchor_sector'] or abs(anchor['center_btjd']-r['summary']['anchor_btjd'])>1e-8:raise RuntimeError('Anchor is not the sufficiently sampled reference event')
  if not np.isclose(r['summary']['observed_event_depth_ppt'],anchor['signed_depth_ppt'],rtol=1e-9,atol=1e-9):raise RuntimeError('Observed depth does not match the reference event')
  expected_depths={'catalogue_apparent_depth':r['summary']['catalogue_depth_ppt'],'observed_event_depth':anchor['signed_depth_ppt']}
  if any(not np.isclose(v['injected_depth_ppt'],expected_depths[v['depth_label']],rtol=1e-9,atol=1e-9) for v in r['injections']):raise RuntimeError('Injection controls use a different reference depth')
  r['summary']['anchor_sampling_fraction']=anchor['transit_sampling_fraction'];r['summary']['anchor_diagnostic_snr']=anchor['diagnostic_snr']
  reports.append(r)
 rows=[]
 for r,target in zip(reports,targets):
  tic=r['TIC'];m=r['summary'];nominal=m['nominal_period_test'];controls=m['sensitivity_controls']
  parent_path=Path(r['source_batch'])/f'TIC_{tic}/hz_followup.json';parent=json.loads(parent_path.read_text())
  parent_hash=hashlib.sha256(json.dumps(parent,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
  if r.get('parent_hz_fingerprint') and r['parent_hz_fingerprint']!=parent_hash:raise RuntimeError('Parent HZ analysis changed after deep review')
  if not r.get('parent_hz_fingerprint') and parent_path.stat().st_mtime>datetime.fromisoformat(r['created_at_utc']).timestamp():raise RuntimeError('Unverifiable changed parent HZ analysis')
  r['parent_hz_fingerprint']=parent_hash
  m['interpretation_de']=f"Ein Einzelereignis vertieft geprüft. {SOURCE_LABELS[m['source_status']]} Bei der angenommenen Periode {m['period_days']:.4f} Tage: {nominal['additional_covered_events']} weitere ausreichend abgedeckte Termine, {nominal['additional_detections']} weitere diagnostische Absenkungen. Eine eindeutige Umlaufperiode und ein Planet sind nicht nachgewiesen."
  if nominal['conditionally_sensitive_missing_events']>=2 and nominal['additional_detections']==0:
   m['interpretation_de']+=f" An {nominal['conditionally_sensitive_missing_events']} weiteren Terminen wäre ein zusätzlich eingefügtes Ereignis mit der beobachteten scheinbaren Tiefe diagnostisch erkennbar gewesen. Dies stellt die angenommene Periode unter dieser Tiefenannahme infrage."
   m['next_step_de']='Angegebene Periode als widersprüchliche Arbeitshypothese behandeln; längere Perioden, einzelne Bedeckung und Artefakte gegeneinander prüfen. Dies schließt nicht alle Planetenmodelle aus.'
  if m['source_status']=='OFFSET_REQUIRES_REVIEW':
   m['next_step_de']='Mögliche Nachbarquelle zuerst mit den PRF-Diagnostiken und zusätzlichen Bilddaten klären; keine Planetenfreigabe.'
  for trial in r['injections']:
   trial['recovered']=bool(trial['recovered'] and trial['recovered_increment_fraction']>=.5)
  if r['injections']:
   with (run/f'TIC_{tic}/injection_controls.csv').open('w',newline='') as handle:
    writer=csv.DictWriter(handle,fieldnames=list(r['injections'][0]),lineterminator='\n');writer.writeheader();writer.writerows(r['injections'])
  for group in controls:
   group_rows=[v for v in r['injections'] if v['sector']==group['sector'] and v['depth_label']==group['depth_label']]
   group['recoveries']=sum(v['recovered'] for v in group_rows)
   group['recovery_fraction']=group['recoveries']/len(group_rows) if group_rows else None
  m['injection_recovery_rule']='Diagnostic SNR >=3, positive depth and incremental recovered depth >=50% of injected depth; known-time tests, not blind completeness.'
  prf_plot=redraw_prf(run,r,target)
  fig,ax=plt.subplots(2,1,figsize=(11,7),constrained_layout=True)
  for w in nominal['windows']:
   ax[0].errorbar(w['center_btjd'],w['signed_depth_ppt'],yerr=w.get('depth_error_ppt'),fmt='o',c='orange' if w['anchor_event'] else 'black',capsize=3)
  ax[0].axhline(m['observed_event_depth_ppt'],color='orange',ls='--',label='Observed event depth (detrended reference)')
  ax[0].axhline(0,color='gray',lw=.7);ax[0].set(xlabel='BTJD',ylabel='Signed local depth (ppt; + = dimming)',title=f'TIC {tic}: nominal-period event windows, raw local fits');ax[0].legend(fontsize=8)
  sectors=sorted({r['sector'] for r in controls});x=np.arange(len(sectors))
  for shift,label,color in [(-.2,'catalogue_apparent_depth','steelblue'),(.2,'observed_event_depth','orange')]:
   group={r['sector']:r for r in controls if r['depth_label']==label}
   values=[100*group[s]['recovery_fraction'] if group[s]['recovery_fraction'] is not None else np.nan for s in sectors]
   ax[1].bar(x+shift,values,.4,label='Catalogue depth' if label=='catalogue_apparent_depth' else 'Observed event depth',color=color)
  ax[1].set(xticks=x,xticklabels=[f'S{s}' for s in sectors],ylim=(0,105),ylabel='Known-time trial recovery (%)',title='Aperture-flux trapezoids; not blind completeness')
  ax[1].tick_params(axis='x',labelrotation=90 if len(sectors)>10 else 0,labelsize=7);ax[1].legend(fontsize=8)
  plot=run/f'TIC_{tic}_deep_controls.png';fig.savefig(plot,dpi=140);plt.close(fig)
  paths=list(dict.fromkeys([*m.get('plot_paths',[]),*([str(prf_plot)] if prf_plot else []),str(plot)]));m['plot_files']=[]
  for p in paths:
   source=Path(p)
   if source.parent.resolve()!=run.resolve() or not source.is_file():raise RuntimeError('Missing diagnostic plot')
   shutil.copy2(source,dashboard/'lightcurves'/source.name);m['plot_files'].append('lightcurves/'+source.name)
  m['plot_paths']=paths;r['published_summary_ready']=True;save(run/f'TIC_{tic}/deep_review.json',r)
  rows.append({'tic':tic,'source_status':m['source_status'],'period_days':m['period_days'],'anchor_sector':m['anchor_sector'],
      'nominal_additional_covered_events':nominal['additional_covered_events'],'nominal_additional_detections':nominal['additional_detections'],
      'nominal_conditionally_sensitive_missing_events':nominal['conditionally_sensitive_missing_events'],
      'tested_periods':m['period_hypotheses'],'known_time_injections':m['injection_trials'],
      'prf_errors':sum(e['stage']=='prf_source_model' for e in r['errors']),'analysis_errors':len(r['errors']),'interpretation':m['interpretation_de']})
 summary={'targets':len(rows),'completed_at_utc':datetime.now(timezone.utc).isoformat(),'source_outcomes':dict(Counter(r['source_status'] for r in rows)),
          'manifest_sha256':hashlib.sha256((run/'targets.json').read_bytes()).hexdigest(),
          'known_time_injections':sum(r['known_time_injections'] for r in rows),'prf_errors':sum(r['prf_errors'] for r in rows),'analysis_errors':sum(r['analysis_errors'] for r in rows),
          'limitations':'Conditional source/period screening, no posterior source probability, no exhaustive blind search, no planet validation; primary matrix scores retained.'}
 with (run/'deep_summary.csv').open('w',newline='') as f:
  writer=csv.DictWriter(f,fieldnames=list(rows[0]) if rows else ['tic','source_status'],lineterminator='\n');writer.writeheader();writer.writerows(rows)
 shutil.copy2(run/'deep_summary.csv',dashboard/'hz-deep-summary.csv');save(dashboard/'hz-deep-run.json',{**summary,'candidates':rows})
 save(run/'summary.json',summary);print(json.dumps(summary,indent=2))

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--run-dir',type=Path,required=True);args=p.parse_args()
 finalize(args.run_dir,Path(__file__).resolve().parents[1]/'dashboard')
