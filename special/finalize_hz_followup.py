#!/usr/bin/env python3
"""Validate a complete frozen HZ batch, publish diagnostic plots and summaries.

Does not promote candidates. Database/dashboard rebuilding is a separate step.
"""
import argparse,csv,hashlib,json,shutil
from collections import Counter
from datetime import datetime,timezone
from pathlib import Path
from hz_followup_batch import save, HZ_CLASSES

NEXT = {
 'PIXEL_DATA_UNAVAILABLE':'Archivfehler klären und Pixeldaten erneut abrufen.',
 'NO_PREDICTED_EVENT_IN_PIXELS':'Ephemeride und tatsächlich beobachtete Zeitfenster überprüfen.',
 'PRODUCT_DISAGREEMENT_REVIEW':'SAP/PDCSAP-Abweichung und Instrumenttrends vor einem weiteren Planetentest manuell klären.',
 'INSUFFICIENT_EVENT_BASELINE':'Weitere beidseitig abgedeckte Ereignisse abwarten; keinen Transit aus einem Randtrend ableiten.',
 'SIGNAL_NOT_ESTABLISHED':'Empfindlichkeit, alternative Perioden und ursprüngliche Ereignisse prüfen; derzeit kein belastbarer Pixelnachweis.',
 'FEW_REPRODUCED_EVENTS':'Weitere Ereignisse sowie Quellenzuordnung und Alternativperioden prüfen.',
 'REPRODUCED_EVENTS_REQUIRE_VETTING':'Wiedergefundene Ereignisse auf Quellenversatz, Doppelsternmerkmale und Periodenalternativen prüfen.'
}

def finalize(run, dashboard):
 targets=json.loads((run/'targets.json').read_text());ids=[t['tic'] for t in targets]
 if len(ids)!=len(set(ids)) or not all(t['dashboard'].get('hz') in HZ_CLASSES for t in targets):
  raise RuntimeError('Invalid or duplicate HZ manifest')
 if not (run/'catalogue_checks_complete.json').exists():raise RuntimeError('Catalogue stage incomplete')
 reports=[]
 # Validate everything before marking any report publishable.
 for target in targets:
  directory=run/f"TIC_{target['tic']}"
  inputs={name:json.loads((directory/f'{name}.json').read_text()) for name in
          ['hz_followup','gaia_astrometry_review','hgca_review','spectra_review']}
  report=inputs['hz_followup']
  if report['TIC']!=target['tic'] or report['candidate_id']!=target['candidate']['id']:raise RuntimeError('Candidate identity changed')
  if report['summary']['status'] not in NEXT:raise RuntimeError('Unrecognized pixel outcome')
  for original in report['summary'].get('plot_paths',[]):
   source=Path(original)
   if source.parent.resolve()!=(run/'plots').resolve() or not source.is_file():raise RuntimeError('Invalid or missing plot')
  reports.append((target,inputs))
 rows=[]
 for target,inputs in reports:
  report=inputs['hz_followup'];m=report['summary'];hgca=inputs['hgca_review'];harps=inputs['spectra_review']
  report['input_gaia_id']=str(target['candidate'].get('gaia_id'))
  m['hgca']=hgca;m['harps']={k:v for k,v in harps.items() if k not in {'matched_stars'}}
  m['alias_scan_performed']=bool(report.get('period_aliases'))
  aliases=report.get('period_aliases') or []
  m['alternative_periods_not_excluded_by_sampling']=sum(a['status']!='INCONSISTENT_WITH_OTHER_ASSUMED_EVENT_CENTRES' for a in aliases)
  m['alternative_periods_with_sampling_tension']=sum(a['status']=='TENSION_WITH_COVERED_EVENTS' for a in aliases)
  m['review_flags']=[f for f in m['review_flags'] if f!='HZ_PIXEL_PERIOD_ALIASES_REMAIN']
  if m['alternative_periods_not_excluded_by_sampling']>1:m['review_flags'].append('HZ_PIXEL_PERIOD_ALIASES_REMAIN')
  m['localization_offset_reviews']=sum(r.get('status')=='OFFSET_REVIEW' for r in m.get('localization_statuses',[]))
  good=[s for s in report['sector_reports'] if s.get('status') in {'AUDITED','NO_PREDICTED_EVENT'}]
  m['pixel_sectors_audited']=len(good)
  m['next_step_de']=NEXT[m['status']]
  if m['localization_offset_reviews']:
   m['review_flags'].append('HZ_PIXEL_SOURCE_OFFSET_REVIEW')
  if m['pixel_sectors_audited']<m['pixel_sectors_available']:
   m['review_flags'].append('HZ_PIXEL_PARTIAL_ARCHIVE_COVERAGE')
  if hgca['status']=='HGCA_ACCELERATION_REVIEW':
   m['review_flags'].append('HGCA_ACCELERATION_REQUIRES_CONTEXT')
   m['next_step_de']+=' HGCA-Hinweis unter Berücksichtigung bekannter Begleiter prüfen.'
  if harps['status']=='MEASUREMENTS_AVAILABLE':m['next_step_de']+=' Öffentliche HARPS-Messungen nach Identitäts- und Instrumentprüfung separat modellieren.'
  m['review_flags']=sorted(set(m['review_flags']))
  m['plot_files']=[]
  for original in m.get('plot_paths',[]):
   source=Path(original)
   if source.parent.resolve()!=(run/'plots').resolve() or not source.is_file():raise RuntimeError('Invalid or missing plot')
   destination=dashboard/'lightcurves'/source.name;destination.parent.mkdir(exist_ok=True)
   shutil.copy2(source,destination);m['plot_files'].append('lightcurves/'+source.name)
  report['published_summary_ready']=True
  save(run/f"TIC_{target['tic']}/hz_followup.json",report)
  rows.append({'tic':target['tic'],'hz':target['dashboard']['hz'],'matrix_status_before':target['dashboard']['matrixStatus'],
       'pixel_status':m['status'],'sectors_available':m['pixel_sectors_available'],'sectors_audited':m['pixel_sectors_audited'],
       'usable_events':m['usable_events'],'detected_events':m['detected_events'],'archive_errors':m['archive_errors'],
       'gaia_status':inputs['gaia_astrometry_review']['summary']['status'],'hgca_status':hgca['status'],
       'harps_status':harps['status'],'harps_measurements':harps.get('measurement_count'),'next_step':m['next_step_de']})
 with (run/'hz_followup_summary.csv').open('w',newline='') as handle:
  writer=csv.DictWriter(handle,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
 summary={'targets':len(rows),'completed_at_utc':datetime.now(timezone.utc).isoformat(),'pixel_outcomes':dict(Counter(r['pixel_status'] for r in rows)),
          'manifest_sha256':hashlib.sha256((run/'targets.json').read_bytes()).hexdigest(),
          'catalogue_files_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((run/'catalogues').glob('*.vot'))},
          'gaia_outcomes':dict(Counter(r['gaia_status'] for r in rows)),'hgca_outcomes':dict(Counter(r['hgca_status'] for r in rows)),
          'harps_outcomes':dict(Counter(r['harps_status'] for r in rows)),
          'sectors_audited':sum(r['sectors_audited'] for r in rows),'archive_errors':sum(r['archive_errors'] for r in rows),
          'harps_measurements':sum(r['harps_measurements'] or 0 for r in rows),
          'limitations':'Diagnostic screening at assumed ephemerides, not planet validation or calibrated completeness. No RV orbit fit. Primary matrix scores are retained.'}
 save(run/'hz_followup_summary.json',summary)
 shutil.copy2(run/'hz_followup_summary.csv',dashboard/'hz-followup-summary.csv')
 save(dashboard/'hz-followup-run.json',{**summary,'candidates':rows})
 print(json.dumps(summary,indent=2))
 return summary

if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--run-dir',type=Path,required=True)
 parser.add_argument('--dashboard',type=Path,default=Path(__file__).resolve().parents[1]/'dashboard')
 args=parser.parse_args();finalize(args.run_dir,args.dashboard)
