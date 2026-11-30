#!/usr/bin/env python3
"""PRF source tests, conditional period windows and injection controls.

Works from a frozen HZ batch and cached FFI cutouts. Official SPOC PRFs are
bilinearly interpolated on the detector and sampled at sub-pixel positions.
No planet validation, posterior source probability or blind completeness claim.
"""
import argparse,csv,hashlib,json,math,re,warnings
from datetime import datetime,timezone
from pathlib import Path
from urllib.request import urlopen
import numpy as np
import pandas as pd
from scipy.ndimage import map_coordinates
from scipy.optimize import least_squares,lsq_linear
from astropy.io import fits
from astropy.timeseries import BoxLeastSquares
from astropy.coordinates import SkyCoord
from astropy.time import Time
import astropy.units as u
import lightkurve as lk
from lightkurve.utils import TessQualityFlags
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from hz_followup_batch import save,target_coordinate,aperture_masks,cube_photometry,expected_centres
from focus_transit_candidate import measure,flatten,phase_distance
from hz_catalogue_followup import tap

VERSION=1
SOURCE_LABELS={
 'SOURCE_UNRESOLVED_LOW_SNR':'Das Signal ist zu schwach für eine belastbare Quellenzuordnung.',
 'SOURCE_UNRESOLVED_BROAD':'Die Quellenposition bleibt unscharf.',
 'SOURCE_MODEL_UNRESOLVED':'Szenenmodell oder Nachbarkatalog reichen nicht zur Quellenzuordnung.',
 'SOURCE_MODEL_UNAVAILABLE':'Die Quellenmodellierung war nicht vollständig verfügbar.',
 'OFFSET_REQUIRES_REVIEW':'Eine mögliche Nachbarquelle muss manuell geprüft werden.',
 'TARGET_REGION_COMPATIBLE_NOT_VALIDATED':'Die Zielsternregion ist vereinbar; dies bestätigt keinen Planeten.'}

import sys as _lifecycle_sys
from pathlib import Path as _LifecyclePath
_lifecycle_sys.path.insert(0, str(_LifecyclePath(__file__).resolve().parents[1] / 'main'))
from candidate_lifecycle import active_targets

def select_anchor(events):
    usable=[e for e in events if e['aperture']=='r1.5' and e['variant']=='background_subtracted' and e['processing']=='masked_flatten_2d'
            and e.get('status')=='MEASURED' and e.get('two_sided_baseline') and e.get('transit_sampling_fraction',0)>=.7 and (e.get('diagnostic_snr') or 0)>=3]
    if not usable:raise ValueError('No sufficiently sampled reference event')
    return max(usable,key=lambda e:e['diagnostic_snr'])

def prf_stamp(image,x,y,shape):
    yy,xx=np.indices(shape)
    # FITS CRPIX=(59,59), 1-based; NSAMP=9, 13 physical pixels.
    return map_coordinates(image,[58+9*(yy-y),58+9*(xx-x)],order=1,mode='constant',cval=0.)

def bracket(values,x):
    vals=sorted(set(values));i=int(np.clip(np.searchsorted(vals,x)-1,0,len(vals)-2))
    lo,hi=vals[i:i+2];f=float(np.clip((x-lo)/(hi-lo),0,1))
    return [(lo,1-f),(hi,f)]

def prf_grid(listing):
    # A directory can also contain 33x33 photometry kernels with different
    # sampling. Only the dated commissioning 9x9-sampled exports belong here.
    names=re.findall(r'href="(tess\d+-prf-[^"]+-row\d+-col\d+\.fits)"',listing)
    return {(int(re.search(r'row(\d+)',n)[1]),int(re.search(r'col(\d+)',n)[1])):n for n in names}

def official_prf(tpf,x,y,cache):
    start='s0001' if int(tpf.sector)<4 else 's0004'
    base=f'https://archive.stsci.edu/missions/tess/models/prf_fitsfiles/start_{start}/cam{tpf.camera}_ccd{tpf.ccd}/'
    cache.mkdir(parents=True,exist_ok=True);listing=cache/f'{start}_{tpf.camera}_{tpf.ccd}.html'
    if not listing.exists():
        with urlopen(base,timeout=25) as response:listing.write_bytes(response.read())
    grid=prf_grid(listing.read_text())
    if not grid:raise RuntimeError('No official PRF grid files')
    rows=bracket([k[0] for k in grid],float(tpf.row)+y);cols=bracket([k[1] for k in grid],float(tpf.column)+x)
    output=np.zeros((117,117));provenance=[]
    for row,wr in rows:
        for col,wc in cols:
            name=grid[(row,col)];path=cache/name
            if not path.exists():
                with urlopen(base+name,timeout=25) as response:path.write_bytes(response.read())
            with fits.open(path) as hdus:
                data=np.array(hdus[0].data,dtype=float);header=hdus[0].header
                if data.shape!=(117,117) or header['NSAMP']!=9 or header['CRPIX1P']!=59 or header['CRPIX2P']!=59:raise RuntimeError('Unexpected PRF sampling')
            output+=wr*wc*data
            provenance.append({'url':base+name,'weight':wr*wc,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
    return output,provenance

def neighbors(targets,source,run):
    query='SELECT DISTINCT source_id,ra,dec,pmra,pmdec,phot_g_mean_mag FROM gaiadr3.gaia_source WHERE '+ ' OR '.join(
        f"1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{t['dashboard']['raDeg']},{t['dashboard']['decDeg']},0.06))" for t in targets)
    try:
        rows=tap('https://gaia.aip.de/tap/sync',query,run/'gaia_neighbors.vot')
        return {'status':'SUCCESS','rows':rows,'query':query}
    except Exception as e:return {'status':'QUERY_UNAVAILABLE','rows':[],'query':query,'error':str(e)}

def scene_positions(tpf,target,rows,btjd):
    target_sky=target_coordinate(target,btjd);x,y=tpf.wcs.world_to_pixel(target_sky)
    sid=target['gaia_metrics']['source_id'];positions=[{'source_id':sid,'x':float(x),'y':float(y),'target':True}]
    for row in rows:
        if row['source_id']==sid:continue
        try:
            kwargs={'ra':float(row['ra'])*u.deg,'dec':float(row['dec'])*u.deg}
            if row.get('pmra') and row.get('pmdec'):
                kwargs.update(pm_ra_cosdec=float(row['pmra'])*u.mas/u.yr,pm_dec=float(row['pmdec'])*u.mas/u.yr,obstime=Time(2016,format='jyear'))
                with warnings.catch_warnings():
                    warnings.simplefilter('ignore')
                    sky=SkyCoord(**kwargs).apply_space_motion(new_obstime=Time(btjd+2457000,format='jd',scale='tdb'))
            else:sky=SkyCoord(**kwargs)
            px,py=tpf.wcs.world_to_pixel(sky)
            if -3<=px<=9 and -3<=py<=9:positions.append({'source_id':row['source_id'],'x':float(px),'y':float(py),'target':False,'gmag':float(row['phot_g_mean_mag']) if row.get('phot_g_mean_mag') else None})
        except (ValueError,TypeError):continue
    positions=[positions[0],*sorted(positions[1:],key=lambda p:p.get('gmag') or 99)[:15]]
    return positions

def pixel_difference(t,cube,center,duration):
    local=np.abs(t-center)<=max(1.25,4*duration);x=t[local]-center;images=cube[local]
    inside=np.abs(x)<=duration/2;keep=(inside|(np.abs(x)>=.75*duration))&np.all(np.isfinite(images),axis=(1,2))
    x,images,inside=x[keep],images[keep],inside[keep]
    if inside.sum()<3 or (~inside).sum()<8:raise ValueError('Insufficient finite event coverage')
    design=np.column_stack([np.ones(len(x)),x,-inside.astype(float)])
    coef=np.linalg.lstsq(design,images.reshape(len(x),-1),rcond=None)[0]
    residual=images.reshape(len(x),-1)-design@coef
    error=1.4826*np.median(np.abs(residual-np.median(residual,axis=0)),axis=0)*np.sqrt(np.linalg.pinv(design.T@design)[2,2])
    return coef[2],np.maximum(error,1e-8),np.median(images[~inside],axis=0),residual,design,x

def source_fit(diff,error,template,nuisance):
    design=np.column_stack([template.ravel(),nuisance]);w=1/error
    coef=np.linalg.lstsq(design*w[:,None],diff*w,rcond=None)[0]
    if coef[0]<0:
        coef[0]=0;coef[1:]=np.linalg.lstsq(nuisance*w[:,None],diff*w,rcond=None)[0]
    chi=float(np.sum(((diff-design@coef)*w)**2))
    return chi,float(coef[0])

def source_audit(tpf,t,cube,center,duration,target,gaia,cache,rng,bootstraps):
    positions=scene_positions(tpf,target,gaia['rows'],center);px,py=positions[0]['x'],positions[0]['y']
    prf,provenance=official_prf(tpf,px,py,cache)
    diff,error,image,residual,design,local_t=pixel_difference(t,cube,center,duration)
    shape=image.shape;scale=max(np.std(image),1.)
    def scene(shift,full=False):
        templates=[prf_stamp(prf,p['x']+shift[0],p['y']+shift[1],shape).ravel() for p in positions]
        matrix=np.column_stack([*templates,np.ones(image.size)])
        fit=lsq_linear(matrix,image.ravel(),bounds=([0]*len(positions)+[-np.inf],[np.inf]*(len(positions)+1)))
        model=(matrix@fit.x).reshape(shape)
        return (model,templates,fit.x) if full else (model-image).ravel()/scale
    solution=least_squares(scene,[0.,0.],bounds=(-1.,1.),loss='soft_l1',max_nfev=50)
    model,templates,coeff=scene(solution.x,True)
    gy,gx=np.gradient(model);nuisance=np.column_stack([np.ones(image.size),gx.ravel(),gy.ravel()])
    scene_fraction=float(np.linalg.norm(image-model)/max(np.linalg.norm(image-np.median(image)),1e-8))
    fits_by_source=[dict(p,chi_squared=source_fit(diff,error,q.reshape(shape),nuisance)[0],amplitude=source_fit(diff,error,q.reshape(shape),nuisance)[1]) for p,q in zip(positions,templates)]
    grid=[(float(x),float(y)) for y in np.linspace(py-2,py+2,17) for x in np.linspace(px-2,px+2,17)]
    models=[prf_stamp(prf,x+solution.x[0],y+solution.x[1],shape) for x,y in grid]
    ranked=[source_fit(diff,error,q,nuisance) for q in models];best=int(np.argmin([r[0] for r in ranked]))
    # Whole-image moving blocks preserve correlated pixel noise. Conditional
    # bootstrap winner fractions are descriptive, never source probabilities.
    weights=np.linalg.pinv(design)[2];cadence=np.median(np.diff(local_t));block=max(2,int(round(duration/2/cadence)))
    centers=[];winner_counts=np.zeros(len(positions),dtype=int)
    for _ in range(bootstraps):
        starts=rng.integers(0,len(residual),size=math.ceil(len(residual)/block));idx=np.concatenate([(s+np.arange(block))%len(residual) for s in starts])[:len(residual)]
        sample=diff+weights@residual[idx]
        scores=[source_fit(sample,error,q,nuisance)[0] for q in models]
        centers.append(grid[int(np.argmin(scores))])
        scores=[source_fit(sample,error,q.reshape(shape),nuisance)[0] for q in templates];winner_counts[int(np.argmin(scores))]+=1
    reference_mask,bgmask=aperture_masks(shape,px,py);_,f=cube_photometry(cube,reference_mask['r1.5'],bgmask);finite=np.isfinite(f)
    diagnostic=measure(t[finite],f[finite]/np.median(f[finite]),center,duration)
    offset=math.hypot(grid[best][0]-px,grid[best][1]-py)
    radii=[math.hypot(x-px,y-py) for x,y in centers];lo,hi=np.percentile(radii,[2.5,97.5])
    status='SOURCE_UNRESOLVED_LOW_SNR'
    if (diagnostic.get('diagnostic_snr') or 0)>=5 and diagnostic['two_sided_baseline']:
        neighbor_winner=max(winner_counts[1:],default=0)/bootstraps
        status='SOURCE_MODEL_UNRESOLVED' if scene_fraction>.2 or gaia['status']!='SUCCESS' else 'OFFSET_REQUIRES_REVIEW' if lo>1 and neighbor_winner>.9 else 'TARGET_REGION_COMPATIBLE_NOT_VALIDATED' if hi<1 else 'SOURCE_UNRESOLVED_BROAD'
    for p,n in zip(fits_by_source,winner_counts):p['bootstrap_winner_fraction']=float(n/bootstraps)
    result={'status':status,'sector':int(tpf.sector),'center_btjd':center,'scene_residual_fraction':scene_fraction,
            'scene_shift_pixels':solution.x.tolist(),'best_offset_pixels':offset,'bootstrap_offset_interval_pixels':[float(lo),float(hi)],
            'bootstrap_trials':bootstraps,'scene_sources':fits_by_source,'prf_files':provenance,'raw_aperture_diagnostic':diagnostic,
            'limitations':'Official static SPOC PRF, shared over the small cutout; no calibrated FPP. Whole-image residual block bootstrap is conditional on fitted trends and observed event. Winner fractions are not posterior probabilities. Low SNR cannot establish the source.'}
    return result,(image,diff.reshape(shape),model,grid[best],positions[0])

def trapezoid(t,center,duration):
    phase=np.abs(t-center)/(duration/2)
    return np.clip((1-phase)/.2,0,1)

def sector_data(info,target):
    tpf=lk.read(info['path'],quality_bitmask='none');t=np.asarray(tpf.time.value,dtype=float);cube=np.asarray(tpf.flux.value,dtype=float)
    good=np.isfinite(t)&TessQualityFlags.create_quality_mask(np.asarray(tpf.quality,dtype=int),'default');t,cube=t[good],cube[good]
    sky=target_coordinate(target,float(np.median(t)));x,y=tpf.wcs.world_to_pixel(sky)
    masks,bg=aperture_masks(cube.shape[1:],float(x),float(y));raw,corrected=cube_photometry(cube,masks['r1.5'],bg)
    finite=np.isfinite(corrected);t,cube,corrected=t[finite],cube[finite],corrected[finite]
    if len(t)<20 or not np.isfinite(np.median(corrected)) or np.median(corrected)<=0:
        raise ValueError('No usable positive finite reference-aperture flux in this sector')
    order=np.argsort(t);return tpf,t[order],cube[order],corrected[order]/np.median(corrected),float(x),float(y)

def sensitivity(t,flux,period,epoch,duration,depths,sector,rng,trials):
    rows=[]
    if len(t)<20 or t.max()-t.min()<=3+duration:return rows
    # Same masking applied to baseline and injected curves. Fixed-time tests
    # of apparent aperture depth; no claim about intrinsic diluted planet depth.
    centers=rng.uniform(t.min()+1.5,t.max()-1.5,size=trials*3)
    centers=[float(c) for c in centers if abs(phase_distance(np.array([c]),period,epoch)[0])>2*duration][:trials]
    for center in centers:
        extra=np.abs(t-center)<duration
        original=flatten(t,flux,duration,period,epoch,2.,extra_mask=extra)
        baseline=measure(t,original,center,duration)
        if baseline.get('status')!='MEASURED' or not baseline['two_sided_baseline'] or baseline['transit_sampling_fraction']<.7:continue
        for label,depth in depths.items():
            injected=flux*(1-depth*trapezoid(t,center,duration))
            recovered=flatten(t,injected,duration,period,epoch,2.,extra_mask=extra)
            after=measure(t,recovered,center,duration)
            increment=(after.get('signed_depth_ppt',0)-baseline['signed_depth_ppt'])/(depth*1000)
            rows.append({'sector':sector,'center_btjd':center,'depth_label':label,'injected_depth_ppt':depth*1000,
                         'recovered':after.get('status')=='MEASURED' and (after.get('diagnostic_snr') or 0)>=3 and after.get('signed_depth_ppt',0)>0 and increment>=.5,
                         'diagnostic_snr':after.get('diagnostic_snr'),'net_depth_ppt':after.get('signed_depth_ppt'),
                         'recovered_increment_fraction':increment})
    return rows

def period_windows(sectors,periods,anchor,duration,observed_depth):
    results=[]
    for period in periods:
        windows=[]
        for s in sectors:
            for center in expected_centres(s['t'].min(),s['t'].max(),period,anchor,duration):
                m=measure(s['t'],s['f'],center,duration)
                if m.get('status')!='MEASURED' or not m['two_sided_baseline'] or m['transit_sampling_fraction']<.7:continue
                expected=abs(center-anchor)<=duration
                # Test whether adding the observed-depth event to the actual
                # local data would reach the same diagnostic threshold.
                injected=s['f']*(1-observed_depth*trapezoid(s['t'],center,duration))
                im=measure(s['t'],injected,center,duration)
                windows.append({'sector':s['sector'],'anchor_event':expected,**m,'injected_event_snr_in_actual_window':im.get('diagnostic_snr')})
        others=[w for w in windows if not w['anchor_event']]
        detected=[w for w in others if (w.get('diagnostic_snr') or 0)>=3 and w.get('signed_depth_ppt',0)>0]
        sensitive_missing=[w for w in others if (w.get('diagnostic_snr') or 0)<3 and (w.get('injected_event_snr_in_actual_window') or 0)>=3]
        results.append({'period_days':period,'additional_covered_events':len(others),'additional_detections':len(detected),
                        'conditionally_sensitive_missing_events':len(sensitive_missing),'windows':windows,
                        'status':'ADDITIONAL_EVENTS_REQUIRE_VETTING' if detected else 'CONDITIONAL_MISSING_EVENT_TENSION' if sensitive_missing else 'UNRESOLVED_BY_CURRENT_SAMPLING'})
    return results

def run_target(target,source,run,gaia,trials,bootstraps):
    tic=target['tic'];out=run/f'TIC_{tic}';out.mkdir(exist_ok=True);final=out/'deep_review.json'
    if final.exists():return json.loads(final.read_text())
    base=json.loads((source/f'TIC_{tic}/hz_followup.json').read_text());c=target['candidate']
    target={**target,'gaia_metrics':json.loads((source/f'TIC_{tic}/gaia_astrometry_review.json').read_text())['summary']}
    period=float(c['best_period']);epoch=float(c['transit_time']);duration=float(c['duration']);rng=np.random.default_rng(tic)
    anchor=select_anchor(base['event_measurements']);center=anchor['center_btjd'];observed_depth=anchor['signed_depth_ppt']/1000
    depths={'catalogue_apparent_depth':float(c['depth']),'observed_event_depth':observed_depth}
    sectors=[];controls=[];source_results=[];graphics=None;errors=[]
    for info in base['sector_reports']:
        try:tpf,t,cube,f,x,y=sector_data(info,target)
        except Exception as e:
            errors.append({'stage':'input_sector','sector':info.get('sector'),'error':str(e)});continue
        sectors.append({'sector':int(tpf.sector),'t':t,'f':f})
        checkpoint=out/f'deep_sector_{tpf.sector}.json'
        if checkpoint.exists():
            cached=json.loads(checkpoint.read_text());controls.extend(cached['controls']);errors.extend(cached['errors'])
            if cached.get('source'):source_results.append(cached['source'])
            continue
        trial_rng=np.random.default_rng(np.random.SeedSequence([tic,int(tpf.sector),123]))
        current_controls=sensitivity(t,f,period,epoch,duration,depths,int(tpf.sector),trial_rng,trials)
        controls.extend(current_controls);current_source=None;current_errors=[]
        if int(tpf.sector)==anchor['sector']:
            try:
                result,graphics=source_audit(tpf,t,cube,center,duration,target,gaia,run/'prf_cache',rng,bootstraps);source_results.append(result);current_source=result
            except Exception as e:current_errors.append({'stage':'prf_source_model','error':str(e)});errors.extend(current_errors)
        save(checkpoint,{'controls':current_controls,'source':current_source,'errors':current_errors})
        print('SECTOR',tic,tpf.sector,'controls',len(controls),flush=True)
    periods=sorted(set([period,period/2,period*2,*[float(r['period_days']) for r in base.get('period_aliases',[])]]))
    aliases=period_windows(sectors,periods,center,duration,observed_depth)
    # Phase-optimized BLS at the restricted hypothesis periods, not an exhaustive
    # blind search or a period significance/FAP calculation.
    frame=pd.concat([pd.DataFrame({'t':s['t'],'f':flatten(s['t'],s['f'],duration,period,epoch,2.)}) for s in sectors]).sort_values('t')
    binned=frame.groupby(np.floor(frame.t/(1/48))).median();bls=BoxLeastSquares(binned.t.to_numpy(),binned.f.to_numpy())
    powers=bls.power(np.array(periods),[.75*duration,duration,1.25*duration],oversample=10)
    top=np.argsort(powers.power)[-5:][::-1];peaks=[{'period_days':float(powers.period[i]),'center_btjd':float(powers.transit_time[i]),'duration_days':float(powers.duration[i]),'depth':float(powers.depth[i]),'power':float(powers.power[i])} for i in top]
    control_summary=[]
    for sector in [s['sector'] for s in sectors]:
        for label in depths:
            rows=[r for r in controls if r['sector']==sector and r['depth_label']==label]
            control_summary.append({'sector':sector,'depth_label':label,'trials':len(rows),'recoveries':sum(r['recovered'] for r in rows),
                                    'recovery_fraction':sum(r['recovered'] for r in rows)/len(rows) if rows else None})
    original=min(aliases,key=lambda a:abs(a['period_days']-period));source_status=source_results[0]['status'] if source_results else 'SOURCE_MODEL_UNAVAILABLE'
    flags=['DEEP_SINGLE_EVENT_NOT_PERIOD_VALIDATION']
    if source_status not in {'TARGET_REGION_COMPATIBLE_NOT_VALIDATED'}:flags.append('DEEP_'+source_status)
    if original['conditionally_sensitive_missing_events']:flags.append('DEEP_CONDITIONAL_MISSING_EVENT_TENSION')
    if errors:flags.append('DEEP_PARTIAL_ANALYSIS')
    interpretation=f"Ein Einzelereignis vertieft geprüft. {SOURCE_LABELS[source_status]} Bei der angenommenen Periode {period:.4f} Tage: {original['additional_covered_events']} weitere ausreichend abgedeckte Termine, {original['additional_detections']} weitere diagnostische Absenkungen. Eine eindeutige Umlaufperiode und ein Planet sind nicht nachgewiesen."
    summary={'status':'DEEP_REVIEW_UNRESOLVED','interpretation_de':interpretation,'review_flags':flags,'anchor_sector':anchor['sector'],'anchor_btjd':center,
             'anchor_sampling_fraction':anchor['transit_sampling_fraction'],'anchor_diagnostic_snr':anchor['diagnostic_snr'],
             'usable_sectors':len(sectors),'excluded_sectors':[e for e in errors if e['stage']=='input_sector'],
             'period_days':period,'catalogue_depth_ppt':float(c['depth'])*1000,'observed_event_depth_ppt':observed_depth*1000,'source_status':source_status,
             'source_model':source_results[0] if source_results else None,'period_hypotheses':len(aliases),'nominal_period_test':original,
             'sensitivity_controls':control_summary,'injection_trials':len(controls),'phase_optimized_bls_peaks':peaks,
             'next_step_de':'Weitere unabhängige Ereignisse und eine belastbare Quellenzuordnung benötigen; alternative Perioden bleiben offen. Keine Aufwertung aufgrund eines einzelnen Signals.',
             'limitations_de':'Tests einer konstanten scheinbaren Blendentransittiefe; keine vollständige Suche oder Vollständigkeitsgrenze. BLS optimiert die Phase nur an den geprüften Perioden. Weder HZ noch Radius sind ohne gesicherte Signalursache und Periode bestätigt.'}
    if graphics:
        image,diff,model,best,pos=graphics;fig,ax=plt.subplots(1,3,figsize=(12,3.5),constrained_layout=True)
        for a,data,title in zip(ax,[image,model,diff],['Out-of-event image','Official SPOC PRF scene model',source_status]):
            a.imshow(data,origin='lower');a.scatter([pos['x']],[pos['y']],marker='+',c='red');a.set_title(title,fontsize=8)
        ax[2].scatter([best[0]],[best[1]],marker='x',c='white');fig.suptitle(f'TIC {tic} S{anchor["sector"]}: source diagnostic, not validation')
        path=run/f'TIC_{tic}_deep_prf.png';fig.savefig(path,dpi=140);plt.close(fig);summary['plot_paths']=[str(path)]
    report={'TIC':tic,'candidate_id':c['id'],'input_gaia_id':str(c['gaia_id']),'period':period,'epoch':epoch,'duration':duration,'depth':c['depth'],
            'parent_hz_fingerprint':hashlib.sha256(json.dumps(base,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest(),
            'version':VERSION,'created_at_utc':datetime.now(timezone.utc).isoformat(),'source_batch':str(source),'summary':summary,'period_tests':aliases,'injections':controls,'errors':errors}
    save(final,report);pd.DataFrame(controls).to_csv(out/'injection_controls.csv',index=False)
    print('COMPLETE',tic,source_status,flush=True);return report

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source-run',type=Path,required=True);p.add_argument('--run-dir',type=Path,required=True)
    p.add_argument('--trials-per-sector',type=int,default=40);p.add_argument('--bootstrap',type=int,default=100);p.add_argument('--tic',type=int,action='append');args=p.parse_args()
    args.run_dir.mkdir(parents=True,exist_ok=True);all_targets=active_targets(json.loads((args.source_run/'targets.json').read_text()))
    targets=[t for t in all_targets if json.loads((args.source_run/f"TIC_{t['tic']}/hz_followup.json").read_text())['summary']['status']=='FEW_REPRODUCED_EVENTS']
    targets.sort(key=lambda t:(t['tic']!=352786602,t['tic']))
    if args.tic:targets=[t for t in targets if t['tic'] in args.tic]
    save(args.run_dir/'targets.json',targets)
    gaia=neighbors(targets,args.source_run,args.run_dir) if targets else {'status':'NOT_REQUIRED','rows':[]}
    save(args.run_dir/'gaia_neighbors.json',gaia)
    for t in targets:run_target(t,args.source_run,args.run_dir,gaia,args.trials_per_sector,args.bootstrap)

if __name__=='__main__':main()
