#!/usr/bin/env python3
"""Scientific release gate and monthly QC, independent of the private database."""

# ---- Überblick (deutsch) ------------------------------------------------------------
# Wissenschaftliche Freigabeprüfung (Qualitätskontrolle): läuft vor und nach jeder Neubewertung und vor jeder
# Veröffentlichung auf GitHub. Sie prüft, ob die Auswertung noch richtig rechnet, unabhängig von der privaten
# Datenbank: künstliche Transits müssen gefunden werden, bekannte bestätigte Planeten müssen mit unveränderten
# Originaldaten wiedergefunden werden, und die veröffentlichten Daten müssen in sich stimmig sein. Schlägt
# etwas fehl, wird nichts veröffentlicht.
# --------------------------------------------------------------------------------------
from __future__ import annotations
import argparse,hashlib,json,sys,subprocess,time,urllib.parse,urllib.request
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
from photometry_v3 import VERSION,CONFIG,prepare,assess,phase
from reassess_v3 import load_product,save
from validation_checks import assess_with_checks, checks_for
from summary_fields import summary_assessment

SCRIPTS=Path(__file__).resolve().parents[1]


# [de] 16 künstliche Lichtkurven mit eingesetzten Transits und Sternschwankung: Das Aufbereiten darf die
# Transittiefe nicht zerstören, und die Bewertung muss die Transits erkennen.
def synthetic_checks():
    checks=[];t=np.arange(0,27,1/720)
    for seed in range(16):
        rng=np.random.default_rng(60100+seed);p=[2.3,4.1,9.2,3.7][seed%4];epoch=.4+(seed%3)*.3
        depth=[.001,.002,.004,.003][seed%4];duration=[.08,.12,.18,.1][seed%4]
        raw=1+.001*np.sin(2*np.pi*t/11)+rng.normal(0,.0003,len(t))
        inside=np.abs(phase(t,p,epoch))<duration/2;raw[inside]-=depth
        x,f=prepare(t,raw);retention=(np.median(f[~inside])-np.median(f[inside]))/depth
        m=assess([{'time':x,'flux':f,'sap':f,'product':'injection','sector':1}],p*1.001,epoch,duration)
        recovered=abs(m['search']['period']/p-1)<.002 and m['detected_events']>=2 and m['diagnostic_snr']>=7
        checks.append({'name':f'injection_{seed}','passed':bool(recovered and len(x)==len(t) and retention>=.8),
                       'retention':float(retention),'period_recovered':bool(recovered)})
    for seed in range(8):
        raw=1+np.random.default_rng(71000+seed).normal(0,.001,len(t));x,f=prepare(t,raw)
        m=assess([{'time':x,'flux':f,'sap':f,'product':'null','sector':1}],3.2,.5,.12)
        checks.append({'name':f'null_{seed}','passed':bool(m['diagnostic_snr']<7 or m['detected_events']<2),
                       'diagnostic_snr':m['diagnostic_snr']})
    # Eclipsing controls must remain flagged when genuine alternating dips exist.
    raw=1+np.random.default_rng(812).normal(0,.0003,len(t));inside=np.abs(phase(t,2.,.5))<.06
    epochs=np.floor((t-.5)/2+.5).astype(int)
    raw[inside]-=np.where(epochs[inside]%2,.009,.003)
    x,f=prepare(t,raw);m=assess([{'time':x,'flux':f,'sap':f,'product':'eb','sector':1}],2.,.5,.12)
    checks.append({'name':'alternating_eclipses','passed':m['odd_even_status']=='SIGNIFICANT_DIFFERENCE_REVIEW'})
    return checks


# [de] Bestätigte Planeten als Kontrollen: lädt ihre eingefrorenen Original-Lichtkurven (Prüfsumme muss
# stimmen) und prüft, dass die Bewertung sie wie gespeichert wiederfindet.
def download(url,path,attempts=4):
    """Frozen control product from MAST, with retries (MAST times out at times)."""
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(url,timeout=180) as response:path.write_bytes(response.read())
            return
        except OSError:
            if attempt==attempts-1:raise
            time.sleep(30*(attempt+1))


def native_checks(cache):
    products=json.loads((SCRIPTS/'special/audits/confirmed_controls/products.json').read_text())
    controls={c['tic']:c for c in json.loads((SCRIPTS/'dashboard/matrix-calibration-audit.json').read_text())['controls']}
    cache.mkdir(parents=True,exist_ok=True);checks=[]
    for source in products:
        path=cache/source['product'];control=controls[source['tic']]
        expected=control['native_comparison']['fits_sha256']
        if not path.exists() or hashlib.sha256(path.read_bytes()).hexdigest()!=expected:
            url='https://mast.stsci.edu/api/v0.1/Download/file?'+urllib.parse.urlencode({'uri':source['data_uri']})
            download(url,path)
        if hashlib.sha256(path.read_bytes()).hexdigest()!=expected:raise ValueError('Frozen native product changed')
        product=load_product(path,source['tic'])
        # These are regression controls with a local hypothesis, not blind discoveries.
        m=assess([product],control['local_period_days'],control['local_epoch_btjd'],control['local_duration_days'])
        required_events=min(2,m['covered_events'])
        checks.append({'name':f"native_TIC_{source['tic']}",'passed':bool(required_events>=1 and m['diagnostic_snr']>=7 and m['detected_events']>=required_events),
                       'score':m['evidence_score'],'diagnostic_snr':m['diagnostic_snr'],'detected_events':m['detected_events'],
                       'covered_events':m['covered_events'],'required_events':required_events,
                       'product_sha256':expected,'note':'Known-target regression, no catalogue score bonus.'})
    return checks


# [de] Zurückgehaltene bestätigte Planeten (nie zum Einstellen benutzt) als unabhängige Probe.
def holdout_checks(cache):
    controls=json.loads((SCRIPTS/'special/audits/confirmed_controls/holdout_products.json').read_text())
    checks=[]
    for c in controls:
        path=cache/c['product']
        if not path.exists() or hashlib.sha256(path.read_bytes()).hexdigest()!=c['sha256']:
            url='https://mast.stsci.edu/api/v0.1/Download/file?'+urllib.parse.urlencode({'uri':c['data_uri']})
            download(url,path)
        if hashlib.sha256(path.read_bytes()).hexdigest()!=c['sha256']:raise ValueError('Holdout product changed')
        m=assess([load_product(path,c['tic'])],c['pl_orbper'],c['pl_tranmid']-2457000,c['pl_trandur']/24)
        required=min(2,m['covered_events'])
        checks.append({'name':f"holdout_TIC_{c['tic']}",'passed':bool(required>=1 and m['diagnostic_snr']>=7 and m['detected_events']>=required),
                       'score':m['evidence_score'],'diagnostic_snr':m['diagnostic_snr'],'covered_events':m['covered_events'],
                       'detected_events':m['detected_events'],'role':c['role'],'core_frozen_before_first_test':c['core_sha256_frozen_before_test']})
    return checks


# [de] Prüft die veröffentlichten Daten: gleiche Auswertungsversion für alle, keine doppelten Sterne, Dateien
# vorhanden, Pflichtfelder gesetzt.
def data_checks():
    summary=json.loads((SCRIPTS/'dashboard/candidates-summary.json').read_text());candidates=summary['candidates']
    current_hash=hashlib.sha256((SCRIPTS/'main/photometry_v3.py').read_bytes()).hexdigest()
    native_expected=any(c.get('nativeReassessmentVersion') for c in candidates)
    if native_expected:
        run=json.loads((SCRIPTS/'dashboard/reassessment-v3-run.json').read_text())
        if run.get('version')!=VERSION or run.get('core_sha256')!=current_hash:
            raise ValueError('Published candidates were evaluated with a different photometry core; reassess before release')
    if len({c['tic'] for c in candidates})!=len(candidates):raise ValueError('Duplicate dashboard identity')
    checks=[]
    curves=json.loads((SCRIPTS/'dashboard/native-lightcurves.json').read_text())['candidates']
    for c in candidates:
        d=json.loads((SCRIPTS/'dashboard'/c['detailsPath']).read_text())
        valid=all(d.get(k)==c.get(k) for k in ['tic','period','evidenceScore','matrixStatus','matrixColor'])
        completed=c.get('investigationStatus')=='COMPLETED_CONFIRMED'
        archived_fp=c.get('investigationStatus')=='COMPLETED_FALSE_POSITIVE'
        sources=d.get('analysisIntegration',{}).get('sources',{})
        native=sources.get('native_v3',{})
        if native_expected:valid=valid and native.get('status')=='CURRENT'
        if native.get('status')=='CURRENT':
            m=native['metrics'];assessment=assess_with_checks(m,checks_for(c['tic'],m))
            if completed:
                archived=c.get('candidateAssessment',{})
                valid=valid and c.get('catalogueStatus')=='CONFIRMED_PLANET' and c['evidenceScore']==100 and c['matrixColor']=='DARK_GREEN'
                valid=valid and archived in (d.get('candidateAssessment'), summary_assessment(d.get('candidateAssessment'))) and archived.get('basis')=='CATALOGUE_CONFIRMED_PLANET'
                valid=valid and c.get('researchEligible') is False and d.get('vvtStatus')=='COMPLETED' and not d.get('analysisReviewRequired')
                valid=valid and not d.get('nextChecks') and d.get('finalDecision',{}).get('next_action')=='none_completed'
            elif archived_fp:
                archived=c.get('candidateAssessment',{})
                valid=valid and c['evidenceScore']==0 and c['matrixColor']=='RED' and c.get('matrixStatus')=='FP'
                valid=valid and archived in (d.get('candidateAssessment'), summary_assessment(d.get('candidateAssessment'))) and archived.get('basis') in ('MANUAL_FALSE_POSITIVE','CATALOGUE_FALSE_POSITIVE')
                valid=valid and c.get('researchEligible') is False and d.get('vvtStatus')=='COMPLETED' and not d.get('analysisReviewRequired')
                valid=valid and not d.get('nextChecks') and d.get('finalDecision',{}).get('next_action')=='none_completed'
            else:
                # the detail file holds the full assessment, the summary the reduced one (main/summary_fields.py);
                # the full one is still accepted in the summary until the next stage rewrites it
                valid=valid and m['version']==VERSION and assessment==d.get('candidateAssessment') and c.get('candidateAssessment') in (assessment, summary_assessment(assessment))
                valid=valid and assessment['score']==c['evidenceScore'] and m['evidence_score']==c.get('localSignalScore')
            valid=valid and sum(m['score_components'].values())==m['evidence_score'] and m['confirmation']=='NOT_A_PLANET_CONFIRMATION'
            if m.get('blend_check')=='NOT_RECOMPUTED':
                valid=valid and c.get('matrixColor')!='GREEN' and d.get('vvtStatus')!='EXOFOP_READY'
            legacy={'level2','level4','level5','evidence','gp_bic','full_fits','tls_artifact','ttv','spc_assessment','focused_followup','hz_followup','hz_deep'}
            valid=valid and all(sources.get(name,{}).get('status')!='CURRENT' for name in legacy)
            valid=valid and not any(f.get('effect')=='support' for f in d.get('methodEvidenceFlags',[]) if f.get('method') in {'ttv','blend','variability','known_object'})
            if c.get('ttvStatus')=='NOT_RECOMPUTED_AFTER_NATIVE_REASSESSMENT':
                valid=valid and 'MULTI_PLANET_CANDIDATE' not in c.get('candidateFlags',[])
        curve=curves.get(str(c['tic']), {})
        expected=f"lightcurves/v3_TIC_{c['tic']}_lightcurve.png"
        image=SCRIPTS/'dashboard'/expected
        valid=valid and c.get('lightcurveImg')==expected and all(d.get(k)==expected for k in ('lightcurveImg','lightcurveImgLocal','lightcurveImgDeploy'))
        valid=valid and (completed or archived_fp or curve.get('core_sha256')==current_hash) and curve.get('points',0)>0
        valid=valid and curve.get('image')==expected and d.get('nativeLightcurve')==curve
        valid=valid and all(curve.get(k)==native.get('metrics',{}).get('search',{}).get(k) for k in ('period','epoch','duration'))
        valid=valid and image.is_file() and hashlib.sha256(image.read_bytes()).hexdigest()==curve.get('image_sha256')
        checks.append({'name':f"data_TIC_{c['tic']}",'passed':bool(valid)})
    return checks


# [de] Führt die gewählten Prüfungen aus und schreibt das Ergebnis nach dashboard/quality-control-latest.json;
# bei einem Fehler endet es mit Fehlercode, und die Pipeline veröffentlicht nicht.
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--native',action='store_true')
    parser.add_argument('--cache',type=Path,default=SCRIPTS.parent/'cache'/'qc_native')  # persistent: /private/tmp is emptied by macOS
    parser.add_argument('--output',type=Path,default=SCRIPTS/'dashboard/quality-control-latest.json')
    args=parser.parse_args();checks=[];errors=[]
    try:
        regression=subprocess.run([sys.executable,'-m','unittest','discover','-s','main/tests','-p','test_photometry_v3.py'],
                                  cwd=SCRIPTS,capture_output=True,text=True,timeout=180)
        checks.append({'name':'photometry_core_regression_tests','passed':regression.returncode==0,
                       'failure_log':(regression.stdout+regression.stderr)[-4000:] if regression.returncode else None})
        policy_tests=subprocess.run([sys.executable,'-m','unittest','discover','-s','main/tests','-p','test_candidate_*.py'],cwd=SCRIPTS,capture_output=True,text=True,timeout=60)
        checks.append({'name':'candidate_assessment_regression_tests','passed':policy_tests.returncode==0,
                       'failure_log':(policy_tests.stdout+policy_tests.stderr)[-4000:] if policy_tests.returncode else None})
        published_tests=subprocess.run([sys.executable,'-m','unittest','discover','-s','main/tests','-p','test_published_validation.py'],cwd=SCRIPTS,capture_output=True,text=True,timeout=60)
        checks.append({'name':'published_validation_identity_tests','passed':published_tests.returncode==0,
                       'failure_log':(published_tests.stdout+published_tests.stderr)[-4000:] if published_tests.returncode else None})
        checks+=synthetic_checks();checks+=data_checks()
        if args.native:
            checks+=native_checks(args.cache);checks+=holdout_checks(args.cache)
    except Exception as e:errors.append(f'{type(e).__name__}: {e}')
    failed=[c for c in checks if not c['passed']]
    result={'status':'FAIL' if failed or errors else 'PASS','version':VERSION,'config':CONFIG,
            'core_sha256':hashlib.sha256((SCRIPTS/'main/photometry_v3.py').read_bytes()).hexdigest(),
            'checked_at_utc':datetime.now(timezone.utc).isoformat(),'native_controls_run':args.native,
            'passed':len(checks)-len(failed),'failed':len(failed),'errors':errors,'checks':checks,
            'monthly_schedule':'27 3 1 * * (UTC)','limitations':'Regression and finite injection/null controls. Not a guarantee of completeness or a calibrated planet probability. No blind rediscovery claim.'}
    save(args.output,result)
    print(json.dumps({k:v for k,v in result.items() if k not in {'checks','config'}},indent=2))
    for check in failed:print('FAILED',check)
    return 1 if result['status']!='PASS' else 0


if __name__=='__main__':raise SystemExit(main())
