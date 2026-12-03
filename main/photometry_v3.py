"""Shared native-photometry measurements for reassessment and recurring QC.

No catalogue labels enter preprocessing, period refinement, or measurements.
Scores describe local evidence, never a planet probability or confirmation.
"""
from __future__ import annotations
import math
import numpy as np
from scipy.signal import savgol_filter
from scipy.stats import chi2
from astropy.timeseries import BoxLeastSquares

VERSION = '3.0.1'
CONFIG = {'trend_days': 2., 'positive_clip_sigma': 8., 'event_snr': 3.,
          'odd_even_sigma': 5., 'secondary_sigma': 7., 'period_fraction': .005,
          'period_phase_resolution': .2, 'max_bls_points': 15000}


def scatter(y):
    y = np.asarray(y);y = y[np.isfinite(y)]
    if not len(y):return np.nan
    return max(float(1.4826*np.median(np.abs(y-np.median(y)))),float(np.std(y))*.1,1e-10)


def phase(t,p,t0):return (t-t0+p/2)%p-p/2


def prepare(t,f,trend_days=None):
    """Keep negative excursions; iterative clipping masks the trend fit only.

    trend_days: length of the trend window (default CONFIG['trend_days'] = 2 d). Transits longer than
    about 6 h lose a large part of their depth in a 2-d window; long-period searches pass 4 d.
    """
    trend_days=CONFIG['trend_days'] if trend_days is None else float(trend_days)
    t,f=np.asarray(t,dtype=float),np.asarray(f,dtype=float)
    valid=np.isfinite(t)&np.isfinite(f)&(f>0);t,f=t[valid],f[valid]
    order=np.argsort(t);t,f=t[order],f[order]
    if len(t)<20:raise ValueError('Too few native photometric points')
    _,unique=np.unique(t,return_index=True);t,f=t[unique],f[unique]
    f=f/np.median(f);flat=np.empty_like(f)
    cuts=np.r_[0,np.where(np.diff(t)>.5)[0]+1,len(t)]
    for a,b in zip(cuts[:-1],cuts[1:]):
        x,y=t[a:b],f[a:b]
        if len(x)<7:flat[a:b]=y/np.median(y);continue
        cadence=np.median(np.diff(x));window=max(7,int(trend_days/cadence)|1)
        window=min(window,(len(x)-1)|1)
        if window>len(x):window-=2
        work=y.copy();trend=np.full_like(y,np.median(y))
        for _ in range(3):
            trend=savgol_filter(work,window,2,mode='interp')
            resid=y-trend;s=scatter(resid)
            mask=np.abs(resid)<3*s
            if mask.sum()>5:work=np.interp(x,x[mask],y[mask])
        flat[a:b]=y/np.maximum(trend,1e-6)
    # No transit-side point is removed, even for very deep signals.
    return t,flat


def event(t,f,center,duration):
    half=duration/2;local=np.abs(t-center)<max(4*duration,.25)
    x,y=t[local]-center,f[local];inside=np.abs(x)<=half
    left=x<-duration*.75;right=x>duration*.75
    cadence=np.median(np.diff(t)) if len(t)>1 else np.nan
    coverage=min(1.,inside.sum()*cadence/duration) if cadence>0 else 0.
    out={'center':float(center),'n_in':int(inside.sum()),'n_before':int(left.sum()),'n_after':int(right.sum()),'coverage':float(coverage)}
    if inside.sum()<3 or left.sum()<4 or right.sum()<4 or coverage<.5:
        return {**out,'status':'INSUFFICIENT_COVERAGE'}
    use=inside|left|right;x,y,inside=x[use],y[use],inside[use]
    X=np.column_stack((np.ones(len(x)),x,-inside.astype(float)))
    beta=np.linalg.lstsq(X,y,rcond=None)[0];r=y-X@beta;s=scatter(r)
    err=s*math.sqrt(max(np.linalg.pinv(X.T@X)[2,2],0))
    bins=np.floor((x-x.min())/max(duration/2,cadence)).astype(int)
    means=[np.mean(r[bins==k])*np.sqrt((bins==k).sum()) for k in np.unique(bins) if (bins==k).sum()>=3]
    inflation=max(1.,float(np.std(means)/s)) if len(means)>2 else 1.
    err=max(err*inflation,1e-10)
    return {**out,'status':'MEASURED','depth':float(beta[2]),'error':float(err),'snr':float(beta[2]/err),'red_noise_factor':inflation}


def events(products,p,t0,duration):
    rows=[]
    for product in products:
        t,f=product['time'],product['flux']
        first=math.ceil((float(t.min())-t0)/p);last=math.floor((float(t.max())-t0)/p)
        for k in range(first,last+1):
            row=event(t,f,t0+k*p,duration)
            rows.append({**row,'epoch':k,'sector':product['sector'],'product':product['product']})
    return rows


def weighted(rows):
    good=[r for r in rows if r.get('status')=='MEASURED']
    if not good:return None,None
    w=np.array([1/r['error']**2 for r in good]);d=np.array([r['depth'] for r in good])
    return float(np.sum(w*d)/w.sum()),float(1/np.sqrt(w.sum()))


def bin_points(t,f,width):
    # Fixed time bins retain original chronological gaps and instrument products.
    keys=np.floor((t-t.min())/width).astype(np.int64)
    _,idx,counts=np.unique(keys,return_index=True,return_counts=True)
    return np.add.reduceat(t,idx)/counts,np.add.reduceat(f,idx)/counts


def refine(products,p,t0,duration):
    t=np.concatenate([r['time'] for r in products]);f=np.concatenate([r['flux'] for r in products]);order=np.argsort(t);t,f=t[order],f[order]
    t,f=bin_points(t,f,max(duration/8,(t.max()-t.min())/2e6))
    # No label-informed centre: the original local hypothesis defines the search.
    baseline=t.max()-t.min();step=max(p*duration*CONFIG['period_phase_resolution']/max(baseline,p),p*1e-7)
    count=min(6001,max(101,int(2*CONFIG['period_fraction']*p/step)+1))
    periods=np.linspace(p*(1-CONFIG['period_fraction']),p*(1+CONFIG['period_fraction']),count)
    durations=np.unique(np.clip([duration*.65,duration,duration*1.4],.012,min(.35,p*.15)))
    bls=BoxLeastSquares(t,f);power=bls.power(periods,durations,oversample=5)
    i=int(np.nanargmax(power.power))
    return {'period':float(power.period[i]),'epoch':float(power.transit_time[i]),'duration':float(power.duration[i]),
            'depth':float(power.depth[i]),'power':float(power.power[i]),'grid_points':count,
            'search_type':'LOCAL_HYPOTHESIS_REFINEMENT','search_fraction':CONFIG['period_fraction'],
            'hit_search_boundary':i in {0,count-1}}


def assess(products,p,t0,duration):
    search=refine(products,p,t0,duration)
    original={'period':float(p),'epoch':float(t0),'duration':float(duration),'depth':None,'power':None,
              'grid_points':0,'search_type':'ORIGINAL_LOCAL_HYPOTHESIS','search_fraction':0.,'hit_search_boundary':False}
    def repeat_quality(hypothesis):
        measured=[r for r in events(products,hypothesis['period'],hypothesis['epoch'],hypothesis['duration']) if r['status']=='MEASURED']
        n=sum(r['snr']>=CONFIG['event_snr'] for r in measured)
        quality=float(np.median([r['snr'] for r in measured]))*math.sqrt(min(len(measured),10)) if measured else -np.inf
        return (n>=2,quality)
    # A single arbitrarily deep transient must not displace a repeating signal.
    proposed=search
    if repeat_quality(original)>repeat_quality(search):search={**original,'rejected_peak':proposed}
    p,t0,duration=search['period'],search['epoch'],search['duration']
    rows=events(products,p,t0,duration);good=[r for r in rows if r['status']=='MEASURED']
    depth,error=weighted(good);snr=depth/error if depth is not None and error else 0.
    detected=[r for r in good if r['snr']>=CONFIG['event_snr']]
    # Detrending/crowding offsets are controlled by comparing parities per product.
    contrasts=[]
    for product in products:
        group=[r for r in good if r['product']==product['product']]
        odd=[r for r in group if r['epoch']%2];even=[r for r in group if not r['epoch']%2]
        if len(odd)>=2 and len(even)>=2:
            od,oe=weighted(odd);ed,ee=weighted(even)
            contrasts.append({'difference':od-ed,'error':math.hypot(oe,ee),'ratio':od/ed if ed>0 else None})
    if contrasts:
        w=np.array([1/r['error']**2 for r in contrasts]);delta=np.sum(w*np.array([r['difference'] for r in contrasts]))/w.sum();ds=abs(delta)*math.sqrt(w.sum())
        oe_status='SIGNIFICANT_DIFFERENCE_REVIEW' if ds>=CONFIG['odd_even_sigma'] else 'NO_SIGNIFICANT_DIFFERENCE'
    else:ds=None;oe_status='INSUFFICIENT_PARITY_COVERAGE'
    secondary=[]
    for fraction in np.linspace(.1,.9,17):
        rr=events(products,p,t0+fraction*p,duration);d,e=weighted(rr)
        secondary.append({'phase':float(fraction),'depth':d,'error':e,'snr':d/e if d is not None and e else None})
    best=max(secondary,key=lambda r:r['snr'] if r['snr'] is not None else -np.inf)
    sec_status='SIGNIFICANT_DIP_REVIEW' if (best['snr'] or 0)>=CONFIG['secondary_sigma'] else 'NO_SIGNIFICANT_DIP' if any(r['snr'] is not None for r in secondary) else 'INSUFFICIENT_COVERAGE'
    # All measured events enter the consistency test, including zero/negative depths.
    chisq=sum(((r['depth']-depth)/r['error'])**2 for r in good) if depth is not None else None
    probability=float(chi2.sf(chisq,len(good)-1)) if chisq is not None and len(good)>1 else None
    stability='DEPTH_VARIATION_REVIEW' if probability is not None and probability<.001 else 'CONSISTENT_WITH_ERRORS' if probability is not None else 'INSUFFICIENT_EVENTS'
    sap=[]
    for product in products:
        if 'sap' not in product:continue
        rr=events([{**product,'flux':product['sap']}],p,t0,duration)
        pdrows=[r for r in good if r['product']==product['product']];d,e=weighted(rr);pd,pe=weighted(pdrows)
        if d is not None and pd is not None:
            sap.append({'sector':product['sector'],'sap_depth':d,'pdc_depth':pd,'difference_sigma':abs(d-pd)/math.hypot(e,pe),
                        'sap_snr':d/e,'pdc_snr':pd/pe,'crowdsap':product.get('crowdsap')})
    # SAP and PDC are correlated and may differ in dilution: mismatch is a review,
    # never a physical veto based solely on independent-error arithmetic.
    sap_status='COMPARISON_AVAILABLE' if sap else 'NOT_AVAILABLE'
    points={'signal':min(30,max(0,int(30*max(snr,0)/15))),
            'repeated_events':15 if len(detected)>=3 else 10 if len(detected)>=2 else 3 if detected else 0,
            'native_data':10,'sap_pdc':10 if sap else 0,
            'odd_even':15 if oe_status=='NO_SIGNIFICANT_DIFFERENCE' else 0 if oe_status=='SIGNIFICANT_DIFFERENCE_REVIEW' else 7,
            'secondary':10 if sec_status=='NO_SIGNIFICANT_DIP' else 0 if sec_status=='SIGNIFICANT_DIP_REVIEW' else 5,
            'depth_consistency':10 if stability=='CONSISTENT_WITH_ERRORS' else 3 if stability=='DEPTH_VARIATION_REVIEW' else 5}
    flags=[]
    if snr<7 or len(detected)<2:flags.append('SIGNAL_NOT_ESTABLISHED')
    if search['hit_search_boundary']:flags.append('PERIOD_SEARCH_BOUNDARY')
    if oe_status=='SIGNIFICANT_DIFFERENCE_REVIEW':flags.append('ODD_EVEN_REVIEW')
    if sec_status=='SIGNIFICANT_DIP_REVIEW':flags.append('SECONDARY_REVIEW')
    if stability=='DEPTH_VARIATION_REVIEW':flags.append('DEPTH_VARIATION_REVIEW')
    if not sap:flags.append('SAP_PDCSAP_NOT_AVAILABLE')
    return {'version':VERSION,'search':search,'depth':depth,'depth_error':error,'diagnostic_snr':snr,
            'covered_events':len(good),'detected_events':len(detected),'events':rows,
            'odd_even_status':oe_status,'odd_even_sigma':ds,'odd_even_by_product':contrasts,
            'secondary_status':sec_status,'secondary_search':secondary,'secondary_trials':len(secondary),
            'depth_status':stability,'depth_chi_square_pvalue':probability,'sap_pdc_status':sap_status,'sap_pdc':sap,
            'score_components':points,'evidence_score':sum(points.values()),'review_flags':flags,
            'confirmation':'NOT_A_PLANET_CONFIRMATION','blend_check':'NOT_RECOMPUTED',
            'limitations':'Local-period refinement, not an exhaustive blind search. Correlated-noise errors are diagnostic. Full blend, activity and orbital validation remain necessary.'}
