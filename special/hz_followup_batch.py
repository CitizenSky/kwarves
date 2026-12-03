#!/usr/bin/env python3
"""Checkpointed pixel-level follow-up for an explicitly frozen HZ target list.

Uses TESS FFI cutouts, independent aperture photometry, matched-time signed
measurements, native SAP/PDC/QLP comparisons, local difference-image fits and
known-time injections. This is screening, not planet validation or a blind search.
"""
from __future__ import annotations
import argparse
from concurrent.futures import ProcessPoolExecutor,as_completed
from contextlib import contextmanager
from datetime import datetime,timezone
import hashlib,json,math,os,re,signal,subprocess,sys,traceback,warnings,time as walltime
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from astropy.coordinates import SkyCoord
from astropy.time import Time
import astropy.units as u
import lightkurve as lk
from astroquery.mast import Tesscut
from lightkurve.utils import TessQualityFlags

from focus_transit_candidate import measure,flatten,phase_distance,alias_scan,clean_json


HZ_CLASSES={'KONSERVATIVE_HZ','OPT_HZ_INNEN','OPT_HZ_AUSSEN'}
VERSION=2


import sys as _lifecycle_sys
from pathlib import Path as _LifecyclePath
_lifecycle_sys.path.insert(0, str(_LifecyclePath(__file__).resolve().parents[1] / 'main'))
from candidate_lifecycle import active_targets

def save(path,data):
    path=Path(path);temporary=path.with_suffix(path.suffix+'.tmp')
    temporary.write_text(json.dumps(clean_json(data),ensure_ascii=False,indent=2,allow_nan=False));temporary.replace(path)


@contextmanager
def network_deadline(seconds=90):
    """Bound calls whose underlying astroquery HTTP download has no timeout.

    Runs in the main thread of each worker on macOS/Linux.
    """
    previous=signal.getsignal(signal.SIGALRM)
    def expired(*_):raise TimeoutError(f'Archive request exceeded {seconds} seconds')
    signal.signal(signal.SIGALRM,expired);signal.setitimer(signal.ITIMER_REAL,seconds)
    try:yield
    finally:
        signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,previous)


def download_cutouts(**kwargs):
    for attempt in range(3):
        try:
            with network_deadline():return Tesscut.download_cutouts(**kwargs)
        except Exception:
            if attempt==2:raise
            walltime.sleep(2*(attempt+1))


def expected_centres(start,end,period,epoch,duration):
    if not all(math.isfinite(v) for v in [start,end,period,epoch,duration]) or period<=0 or duration<=0:
        return []
    first=math.ceil((start-duration/2-epoch)/period);last=math.floor((end+duration/2-epoch)/period)
    return [epoch+k*period for k in range(first,last+1)]


def target_coordinate(target,btjd=None):
    d=target['dashboard'];metrics=target.get('gaia_metrics') or {}
    kwargs=dict(ra=(metrics.get('ra_deg') if metrics.get('ra_deg') is not None else d['raDeg'])*u.deg,
                dec=(metrics.get('dec_deg') if metrics.get('dec_deg') is not None else d['decDeg'])*u.deg)
    # Cached Gaia coordinates have reference epoch 2016.0. Propagate source PM
    # where available; report the unpropagated fallback explicitly.
    if btjd is not None and metrics.get('pmra_masyr') is not None and metrics.get('pmdec_masyr') is not None:
        kwargs.update(pm_ra_cosdec=metrics['pmra_masyr']*u.mas/u.yr,pm_dec=metrics['pmdec_masyr']*u.mas/u.yr,obstime=Time(2016.,format='jyear'))
        if metrics.get('parallax_mas',0)>0:kwargs['distance']=(1000/metrics['parallax_mas'])*u.pc
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            return SkyCoord(**kwargs).apply_space_motion(new_obstime=Time(btjd+2457000,format='jd',scale='tdb'))
    return SkyCoord(**kwargs)


def aperture_masks(shape,x,y):
    yy,xx=np.indices(shape);radius=np.hypot(xx-x,yy-y)
    masks={f'r{r:g}':radius<=r for r in [1.,1.5,2.]}
    return masks,radius>=2.7


def cube_photometry(cube,mask,background_mask):
    # Preserve missing frames instead of treating NaNs as zero-valued light.
    valid=np.all(np.isfinite(cube[:,mask]),axis=1)
    raw=np.full(len(cube),np.nan);raw[valid]=np.sum(cube[valid][:,mask],axis=1)
    background=np.nanmedian(cube[:,background_mask],axis=1)
    corrected=raw-int(mask.sum())*background
    return raw,corrected


def difference_fit(time,cube,center,duration,x,y,diagnostic_snr):
    local=np.abs(time-center)<=max(1.25,4*duration)
    t=time[local]-center;inside=np.abs(t)<=duration/2
    keep=inside | (np.abs(t)>=duration*.75)
    t=t[keep];inside=inside[keep];images=cube[local][keep]
    if inside.sum()<3 or (~inside).sum()<8:return {'status':'INSUFFICIENT_COVERAGE'},None,None
    valid=np.all(np.isfinite(images),axis=(1,2));images=images[valid];t=t[valid];inside=inside[valid]
    if inside.sum()<3 or (~inside).sum()<8:return {'status':'INSUFFICIENT_FINITE_PIXELS'},None,None
    design=np.column_stack([np.ones(len(t)),t,-inside.astype(float)])
    flat=images.reshape(len(images),-1);coef=np.linalg.lstsq(design,flat,rcond=None)[0]
    residual=flat-design@coef;scatter=1.4826*np.median(np.abs(residual-np.median(residual,axis=0)),axis=0)
    cov=float(np.linalg.pinv(design.T@design)[2,2]);error=scatter*math.sqrt(max(cov,0))
    diff=coef[2].reshape(cube.shape[1:]);snr=np.divide(coef[2],error,out=np.zeros_like(error),where=error>0).reshape(diff.shape)
    weights=np.where((snr>=3)&(diff>0),diff,0);result={'status':'LOW_SNR_NO_LOCALIZATION','target_x':float(x),'target_y':float(y),
        'note':'Local signed box+linear pixel fit; no PSF deblending or calibrated centroid significance.'}
    if diagnostic_snr is not None and diagnostic_snr>=5 and weights.sum()>0:
        yy,xx=np.indices(diff.shape);cx=float((weights*xx).sum()/weights.sum());cy=float((weights*yy).sum()/weights.sum())
        result.update(status='OFFSET_REVIEW' if math.hypot(cx-x,cy-y)>1 else 'TARGET_REGION_COMPATIBLE',
                      difference_x=cx,difference_y=cy,offset_pixels=float(math.hypot(cx-x,cy-y)))
    return result,diff,np.nanmedian(images[~inside],axis=0)


def audit_cutout(tpf,target,path):
    candidate=target['candidate'];period=float(candidate['best_period']);epoch=float(candidate['transit_time']);duration=float(candidate['duration'])
    time=np.asarray(tpf.time.value,dtype=float);cube=np.asarray(tpf.flux.value,dtype=float)
    quality=np.asarray(tpf.quality,dtype=int);good=np.isfinite(time)&TessQualityFlags.create_quality_mask(quality,'default')
    time,cube=time[good],cube[good];order=np.argsort(time);time,cube=time[order],cube[order]
    if len(time)<20:return {'status':'INSUFFICIENT_CADENCES','path':str(path)},[],[],[],None
    coord=target_coordinate(target,float(np.median(time)))
    try:x,y=tpf.wcs.world_to_pixel(coord)
    except Exception as e:
        return {'status':'WCS_UNAVAILABLE','path':str(path),'error':str(e)},[],[],[],None
    x,y=float(x),float(y)
    if not(0<=x<cube.shape[2] and 0<=y<cube.shape[1]):
        return {'status':'TARGET_OUTSIDE_CUTOUT','path':str(path),'target_x':x,'target_y':y},[],[],[],None
    masks,bgmask=aperture_masks(cube.shape[1:],x,y)
    centres=expected_centres(float(time.min()),float(time.max()),period,epoch,duration)
    events=[];injections=[];series=[];graphics=[]
    for name,mask in masks.items():
        raw,corrected=cube_photometry(cube,mask,bgmask)
        for variant,f in [('raw_aperture',raw),('background_subtracted',corrected)]:
            finite=np.isfinite(f);t=time[finite];f=f[finite]
            if len(f)<20 or not np.isfinite(np.median(f)) or np.median(f)<=0:continue
            flux=f/np.median(f)
            versions={'local_linear':flux}
            for window in [1.,2.,4.]:
                try:versions[f'masked_flatten_{window:g}d']=flatten(t,flux,duration,period,epoch,window)
                except Exception:continue
            for processing,values in versions.items():
                for center in centres:
                    events.append(dict(sector=int(tpf.sector),aperture=name,variant=variant,processing=processing,**measure(t,values,center,duration)))
            if name=='r1.5' and variant=='background_subtracted':
                chosen=versions.get('masked_flatten_2d',flux)
                series=[{'time':float(tt),'flux':float(ff),'sector':int(tpf.sector)} for tt,ff in zip(t,chosen)]
                for center in centres:
                    m=measure(t,chosen,center,duration)
                    context,delta,image=difference_fit(time,cube,center,duration,x,y,m.get('diagnostic_snr'))
                    context.update(center_btjd=center,sector=int(tpf.sector),two_sided_baseline=m['two_sided_baseline'])
                    # No source-location conclusion from a one-sided baseline.
                    if not m['two_sided_baseline']:context['status']='ONE_SIDED_BASELINE_NO_LOCALIZATION'
                    if delta is not None:graphics.append((center,t,chosen,m,context,delta,image))
                depth=float(candidate.get('depth') or 0)
                if 0<depth<.2 and 'masked_flatten_2d' in versions:
                    for center in np.linspace(t.min()+1.5,t.max()-1.5,5):
                        if abs(float(phase_distance(np.array([center]),period,epoch)[0]))<2*duration:continue
                        before=measure(t,chosen,float(center),duration)
                        if before.get('status')!='MEASURED' or not before['two_sided_baseline'] or before['transit_sampling_fraction']<.7:continue
                        injected=flux.copy();injected[np.abs(t-center)<=duration/2]*=1-depth
                        recovered=flatten(t,injected,duration,period,epoch,2.)
                        after=measure(t,recovered,float(center),duration)
                        if after.get('status')=='MEASURED':injections.append(dict(sector=int(tpf.sector),center_btjd=float(center),injected_depth_ppt=depth*1000,
                            recovered_fraction=(after['signed_depth_ppt']-before['signed_depth_ppt'])/(depth*1000),diagnostic_snr=after['diagnostic_snr']))
    info=dict(status='AUDITED' if centres else 'NO_PREDICTED_EVENT',sector=int(tpf.sector),path=str(path),
        time_start_btjd=float(time.min()),time_end_btjd=float(time.max()),cadences=len(time),event_centres=centres,
        target_x=x,target_y=y,proper_motion_applied=bool(target.get('gaia_metrics',{}).get('pmra_masyr') is not None and target.get('gaia_metrics',{}).get('pmdec_masyr') is not None),method='FFI cutout; circular apertures; outer-pixel median background')
    return info,events,injections,graphics,series


def native_comparisons(target,directory,sectors):
    candidate=target['candidate'];tic=target['tic'];period=float(candidate['best_period']);epoch=float(candidate['transit_time']);duration=float(candidate['duration'])
    rows=[];products=[]
    for attempt in range(3):
        try:
            with network_deadline():search=lk.search_lightcurve(f'TIC {tic}',mission='TESS')
            break
        except Exception:
            if attempt==2:raise
            walltime.sleep(2*(attempt+1))
    chosen={}
    for index,row in enumerate(search.table):
        if row['author'] not in {'SPOC','TESS-SPOC','QLP'}:continue
        sector=int(row['sequence_number']);start=float(row['t_min'])-56999.5;end=float(row['t_max'])-56999.5
        if not expected_centres(start,end,period,epoch,duration):continue
        key=(str(row['author']),sector);exptime=float(row['exptime']);priority=(abs(exptime-120) if row['author']=='SPOC' else exptime)
        if key not in chosen or priority<chosen[key][0]:chosen[key]=(priority,index)
    for key,(_,index) in chosen.items():
        author,sector=key;row=search.table[index];item={'author':author,'sector':sector,'dataURI':str(row['dataURI'])}
        try:
            with network_deadline(120):lc=search[index].download(download_dir=str(directory/'lightcurve_products'),quality_bitmask='default')
            item['path']=str(lc.meta.get('FILENAME',''));item['status']='AUDITED'
            crowd=float(lc.meta.get('CROWDSAP',1.) or 1.)
            t0=np.asarray(lc.time.value,dtype=float)
            for column in ['sap_flux','pdcsap_flux','kspsap_flux','det_flux']:
                if column not in lc.colnames:continue
                values=np.asarray(lc[column].value,dtype=float);finite=np.isfinite(t0)&np.isfinite(values)
                time,flux=t0[finite],values[finite]
                if len(time)<20 or np.median(flux)<=0:continue
                flux=flux/np.median(flux)
                for center in expected_centres(float(time.min()),float(time.max()),period,epoch,duration):
                    rows.append(dict(author=author,sector=sector,column=column,crowdsap=crowd,**measure(time,flux,center,duration)))
        except Exception as e:item.update(status='ERROR',error=str(e))
        products.append(item)
    save(directory/'native_products.json',products)
    return rows,products


def bounded_native_comparisons(target,directory,sectors):
    # Some archive clients catch socket/alarm exceptions and keep polling.
    # A separate process bounds the entire catalogue/download phase reliably.
    payload=directory/'native_input.json';result=directory/'native_results.json'
    save(payload,{'target':target,'sectors':sectors})
    code="""import json,sys
from pathlib import Path
from hz_followup_batch import native_comparisons,save,lk
directory=Path(sys.argv[1]);payload=json.loads((directory/'native_input.json').read_text())
lk.conf.cache_dir=str(directory/'cache')
rows,products=native_comparisons(payload['target'],directory,payload['sectors'])
save(directory/'native_results.json',{'measurements':rows,'products':products})
"""
    subprocess.run([sys.executable,'-c',code,str(directory)],cwd=Path(__file__).resolve().parent,timeout=240,check=True)
    data=json.loads(result.read_text());return data['measurements'],data['products']


def classify(events,comparisons,sectors,errors):
    sectors=[s for s in sectors if s.get('status') in {'AUDITED','NO_PREDICTED_EVENT'}]
    reference=[e for e in events if e['aperture']=='r1.5' and e['variant']=='background_subtracted' and e['processing']=='masked_flatten_2d']
    usable=[e for e in reference if e.get('status')=='MEASURED' and e['two_sided_baseline'] and e['transit_sampling_fraction']>=.7]
    detections=[e for e in usable if (e.get('diagnostic_snr') or 0)>=3 and e.get('signed_depth_ppt',0)>0]
    partial=any(not e['two_sided_baseline'] for e in reference)
    mismatch=[]
    for pdc in comparisons:
        if pdc['column']!='pdcsap_flux' or pdc.get('status')!='MEASURED' or not pdc['two_sided_baseline'] or (pdc.get('diagnostic_snr') or 0)<3:continue
        for sap in comparisons:
            if sap['author']!=pdc['author'] or sap['sector']!=pdc['sector'] or sap['column']!='sap_flux' or abs(sap['center_btjd']-pdc['center_btjd'])>1e-5:continue
            if sap.get('status')!='MEASURED' or not sap['two_sided_baseline']:continue
            expected=pdc['signed_depth_ppt']*pdc['crowdsap'];error=sap.get('depth_error_ppt')
            if error and expected>5*error and sap['signed_depth_ppt']+3*error<expected*.5:
                mismatch.append({'sector':pdc['sector'],'center_btjd':pdc['center_btjd'],'expected_sap_depth_ppt':expected,'sap_depth_ppt':sap['signed_depth_ppt']})
    flags=[]
    if partial:flags.append('HZ_PIXEL_ONE_SIDED_BASELINE')
    if mismatch:flags.append('HZ_NATIVE_SAP_PDCSAP_DISAGREEMENT')
    if len(usable)<3:flags.append('HZ_PIXEL_FEW_USABLE_EVENTS')
    if not detections and usable:flags.append('HZ_PIXEL_SIGNAL_NOT_ESTABLISHED')
    if errors:flags.append('HZ_PIXEL_PARTIAL_ARCHIVE_COVERAGE')
    if not sectors:status='PIXEL_DATA_UNAVAILABLE'
    elif not reference:status='NO_PREDICTED_EVENT_IN_PIXELS'
    elif mismatch:status='PRODUCT_DISAGREEMENT_REVIEW'
    elif not usable:status='INSUFFICIENT_EVENT_BASELINE'
    elif not detections:status='SIGNAL_NOT_ESTABLISHED'
    elif len(detections)<3:status='FEW_REPRODUCED_EVENTS'
    else:status='REPRODUCED_EVENTS_REQUIRE_VETTING'
    return dict(status=status,review_flags=flags,cutout_count=len(sectors),covered_events=len(reference),usable_events=len(usable),
        detected_events=len(detections),native_product_disagreements=mismatch,
        interpretation_de={
            'PIXEL_DATA_UNAVAILABLE':'Keine auswertbaren Pixeldaten erhalten; keine Aussage zur Signalquelle.',
            'NO_PREDICTED_EVENT_IN_PIXELS':'In den geladenen Pixelabschnitten liegt kein auswertbares vorhergesagtes Ereignis.',
            'PRODUCT_DISAGREEMENT_REVIEW':'Native SAP- und PDCSAP-Messungen widersprechen sich trotz ausreichender Empfindlichkeit; manuelle Klärung erforderlich.',
            'INSUFFICIENT_EVENT_BASELINE':'Die Ereignisse haben keine ausreichend beidseitig beobachtete Basislinie; Signal und Trend bleiben schwer trennbar.',
            'SIGNAL_NOT_ESTABLISHED':'Die eigene Pixelphotometrie liefert derzeit keinen ausreichend belastbaren Transitnachweis. Kein endgültiger Planetenausschluss.',
            'FEW_REPRODUCED_EVENTS':'Wenige Ereignisse erscheinen in der eigenen Pixelphotometrie; Datenmenge und alternative Erklärungen reichen noch nicht zur Bestätigung.',
            'REPRODUCED_EVENTS_REQUIRE_VETTING':'Mehrere Ereignisse erscheinen in der eigenen Pixelphotometrie. Quellenzuordnung, Alternativperioden und physische Erklärung bleiben zu prüfen.'}[status])


def run_target(target,run_dir,retry_errors=False):
    run_dir=Path(run_dir);tic=target['tic'];directory=run_dir/f'TIC_{tic}';directory.mkdir(exist_ok=True)
    final=directory/'hz_followup.json'
    previous=json.loads(final.read_text()) if final.exists() else None
    if previous and previous.get('version')==VERSION and not (retry_errors and previous.get('errors')):return previous['summary']
    backup=directory/f'hz_followup_before_v{VERSION}.json'
    if previous and not backup.exists():save(backup,previous)
    candidate=target['candidate'];period=float(candidate['best_period']);epoch=float(candidate['transit_time']);duration=float(candidate['duration'])
    gaia=directory/'gaia_astrometry_review.json'
    if gaia.exists():target={**target,'gaia_metrics':json.loads(gaia.read_text())['summary']}
    lk.conf.cache_dir=str(directory/'cache');Tesscut.TIMEOUT=60
    coord=target_coordinate(target);errors=[];sector_reports=[];events=[];injections=[];graphics=[];series=[]
    try:
        cached_inventory=directory/'pixel_inventory.json'
        inventory_data=json.loads(cached_inventory.read_text()) if cached_inventory.exists() else {}
        if inventory_data.get('status')=='SUCCESS' and not target.get('gaia_metrics',{}).get('association'):
            sector_ids=inventory_data['sectors']
        else:
            with network_deadline():inventory=Tesscut.get_sectors(coordinates=coord)
            sector_ids=sorted(set(int(row['sector']) for row in inventory));save(cached_inventory,{'status':'SUCCESS','sectors':sector_ids})
    except Exception as e:
        sector_ids=[];errors.append({'stage':'pixel_inventory','error':str(e)});save(directory/'pixel_inventory.json',{'status':'ERROR','error':str(e)})
    for sector in sector_ids:
        checkpoint=directory/f'sector_{sector}_audit.json';store=directory/'pixels';store.mkdir(exist_ok=True)
        try:
            paths=list(store.glob(f'*s{sector:04d}*.fits'))
            if not paths:
                downloaded=download_cutouts(coordinates=coord,size=7,sector=sector,path=str(store))
                paths=[Path(str(row['Local Path'])) for row in downloaded]
            if not paths:raise RuntimeError('No cutout returned')
            tpf=lk.read(paths[0],quality_bitmask='none')
            sky=target_coordinate(target,float(np.nanmedian(tpf.time.value)))
            try:
                px,py=tpf.wcs.world_to_pixel(sky)
                if min(px,py)<2.25 or px>tpf.shape[2]-3.25 or py>tpf.shape[1]-3.25:
                    centered=directory/'pixels_centered'/f'S{sector}';centered.mkdir(parents=True,exist_ok=True)
                    centred_paths=list(centered.glob('*.fits'))
                    if not centred_paths:
                        recut=download_cutouts(coordinates=sky,size=7,sector=sector,path=str(centered))
                        centred_paths=[Path(str(row['Local Path'])) for row in recut]
                    if not centred_paths:raise RuntimeError('No proper-motion-centred cutout returned')
                    if centred_paths:
                        paths=centred_paths;tpf=lk.read(paths[0],quality_bitmask='none')
            except Exception as e:
                errors.append({'stage':'proper_motion_recentring','sector':sector,'error':str(e)})
            info,measured,tests,pics,curve=audit_cutout(tpf,target,paths[0])
            sector_reports.append(info);events.extend(measured);injections.extend(tests);graphics.extend(pics)
            if curve:series.extend(curve)
            save(checkpoint,{'info':info,'event_measurements':measured,'injections':tests})
        except Exception as e:errors.append({'sector':sector,'stage':'pixels','error':str(e)})
        print(f'TIC {tic} pixel sector {sector}: {len(sector_reports)}/{len(sector_ids)}',flush=True)
    try:
        if previous and not any(e.get('stage','').startswith('native') for e in previous.get('errors',[])):
            comparisons,products=previous['native_measurements'],previous['native_products']
        else:comparisons,products=bounded_native_comparisons(target,directory,sector_ids)
    except Exception as e:comparisons=[];products=[];errors.append({'stage':'native_comparison','error':str(e)})
    errors.extend({'stage':'native_download','error':p.get('error'),'sector':p['sector']} for p in products if p.get('status')=='ERROR')
    summary=classify(events,comparisons,sector_reports,errors)
    aliases=[]
    centres=[e['expectedTime'] for e in target['dashboard'].get('individualTransitEvents',[]) if e.get('visible')]
    if series:
        frame=pd.DataFrame(series).sort_values('time');frame.to_csv(directory/'reconstructed_lightcurve.csv',index=False)
        if len(centres)>=2:
            aliases=alias_scan(frame.time.to_numpy(),frame.flux.to_numpy(),centres,duration)
            for row in aliases:
                if any(abs(float(phase_distance(np.array([center]),row['period_days'],centres[0])[0]))>duration for center in centres):row['status']='INCONSISTENT_WITH_OTHER_ASSUMED_EVENT_CENTRES'
    # A weak/missing box fit alone cannot rule out an alias without a calibrated
    # sensitivity test at that period. Only assumed event-centre inconsistency
    # removes it from this descriptive count.
    remaining=sum(row['status']!='INCONSISTENT_WITH_OTHER_ASSUMED_EVENT_CENTRES' for row in aliases)
    summary.update(alternative_periods_not_excluded_by_sampling=remaining,single_event_injections=len(injections),native_products_audited=sum(p.get('status')=='AUDITED' for p in products),
                   pixel_sectors_available=len(sector_ids),pixel_sectors_audited=len(sector_reports),archive_errors=len(errors),
                   alternative_periods_with_sampling_tension=sum(row['status']=='TENSION_WITH_COVERED_EVENTS' for row in aliases),
                   radius_hz_status='CONDITIONAL_ON_UNCONFIRMED_SIGNAL_AND_PERIOD')
    if remaining>1:summary['review_flags'].append('HZ_PIXEL_PERIOD_ALIASES_REMAIN')
    plots=[]
    graphics.sort(key=lambda g:(g[3].get('two_sided_baseline',False),abs(g[3].get('diagnostic_snr') or 0)),reverse=True)
    for index,(center,time,flux,m,context,delta,image) in enumerate(graphics[:4]):
        fig,axes=plt.subplots(1,3,figsize=(12,3.4),constrained_layout=True)
        local=np.abs(time-center)<=1.25;axes[0].scatter((time[local]-center)*24,(flux[local]-1)*1000,s=4)
        axes[0].axvspan(-duration*12,duration*12,color='orange',alpha=.2);axes[0].set(xlabel='Hours from assumed centre',ylabel='Relative flux (ppt)',title=f'TIC {tic} S{context["sector"]}')
        axes[1].imshow(image,origin='lower');axes[1].scatter([context['target_x']],[context['target_y']],marker='+',c='red');axes[1].set_title('Out-of-event image / target')
        vmax=max(np.nanmax(np.abs(delta)),1e-9);axes[2].imshow(delta,origin='lower',cmap='RdBu_r',vmin=-vmax,vmax=vmax);axes[2].scatter([context['target_x']],[context['target_y']],marker='+',c='black');axes[2].set_title(context['status'],fontsize=8)
        name=f'TIC_{tic}_hz_pixel_{index}.png';path=run_dir/'plots'/name;path.parent.mkdir(exist_ok=True);fig.savefig(path,dpi=130);plt.close(fig);plots.append(str(path))
    summary['plot_paths']=plots
    summary['localization_statuses']=[pic[4] for pic in graphics]
    report={'version':VERSION,'TIC':tic,'candidate_id':candidate['id'],'input_gaia_id':str(candidate.get('gaia_id')),'period':period,'epoch':epoch,'duration':duration,'depth':candidate.get('depth'),
            'input_lightcurve_mtime':Path(candidate.get('lightcurve_dir') or '').stat().st_mtime if Path(candidate.get('lightcurve_dir') or '').is_file() else None,
            'created_at_utc':datetime.now(timezone.utc).isoformat(),'summary':summary,'sector_reports':sector_reports,'event_measurements':events,
            'native_measurements':comparisons,'native_products':products,'injections':injections,'period_aliases':aliases,'errors':errors,
            'limitations':['FFI extraction and published light curves share telescope observations; not independent confirmations.',
                'Circular apertures and median background are diagnostic; no full PSF deblending or calibrated false-positive probability.',
                'Difference-image offsets are screening only; no reliable localization from one-sided or low-SNR events.',
                'Known-time single-event injections, not blind planet detection or a calibrated completeness limit.',
                'Aliases are sampled alternatives using assumed previous event centres; no posterior probability ranking.',
                'No automatic promotion to a confirmed planet or manual-review-free status.']}
    save(final,report);pd.DataFrame(events).to_csv(directory/'pixel_event_measurements.csv',index=False)
    pd.DataFrame(comparisons).to_csv(directory/'native_comparisons.csv',index=False)
    return summary


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--run-dir',type=Path,required=True);p.add_argument('--tic',type=int,action='append');p.add_argument('--workers',type=int,default=2)
    p.add_argument('--retry-errors',action='store_true',help='Recompute completed reports that contain archive errors')
    args=p.parse_args();targets=active_targets(json.loads((args.run_dir/'targets.json').read_text()))
    stamp=args.run_dir/'catalogue_input_fingerprint.json'
    if stamp.exists() and json.loads(stamp.read_text())['sha256']!=hashlib.sha256((args.run_dir/'targets.json').read_bytes()).hexdigest():
        raise RuntimeError('Frozen target manifest changed; start a new run')
    assert all(t['dashboard'].get('hz') in HZ_CLASSES for t in targets)
    if args.tic:targets=[t for t in targets if t['tic'] in args.tic]
    results={}
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures={pool.submit(run_target,t,str(args.run_dir),args.retry_errors):t for t in targets}
        for f in as_completed(futures):
            target=futures[f];tic=target['tic']
            try:results[str(tic)]=f.result();print(f'COMPLETE {len(results)}/{len(targets)} TIC {tic}: {results[str(tic)]["status"]}',flush=True)
            except Exception as e:
                results[str(tic)]={'status':'ERROR','error':str(e)};save(args.run_dir/f'TIC_{tic}'/'worker_error.json',{'error':str(e),'traceback':traceback.format_exc()});print(f'ERROR TIC {tic}: {e}',flush=True)
            save(args.run_dir/'pixel_progress.json',{'completed':len(results),'total':len(targets),'results':results})

if __name__=='__main__':main()
