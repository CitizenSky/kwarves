#!/usr/bin/env python3
"""Audit a sparse transit ephemeris against downloaded TESS FITS products.

No blind discovery or planet validation: signed local box+linear fits, masked
sector flattening, sampling-aware period aliases and single-event injections.
The products manifest records the archive URI, author, sector and local path.
"""
import argparse
import json
import shutil
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import lightkurve as lk
from astropy.io import fits


def phase_distance(time, period, epoch):
    return (time - epoch + period / 2) % period - period / 2


def measure(time, flux, center, duration):
    valid = np.isfinite(time) & np.isfinite(flux)
    t, f = np.asarray(time)[valid], np.asarray(flux)[valid]
    local = np.abs(t - center) <= max(1.25, duration * 4)
    x, y = t[local] - center, f[local]
    inside = np.abs(x) <= duration / 2
    left = (x < -duration * .75)
    right = (x > duration * .75)
    result = dict(center_btjd=float(center), n_in=int(inside.sum()),
                  n_before=int(left.sum()), n_after=int(right.sum()))
    cadence = np.median(np.diff(t)) if len(t) > 1 else np.nan
    expected = duration / cadence if cadence > 0 else np.nan
    result['transit_sampling_fraction'] = min(1., float(inside.sum() / expected)) if expected > 0 else 0.
    result['two_sided_baseline'] = bool(left.sum() >= 5 and right.sum() >= 5)
    if inside.sum() < 3 or (~inside).sum() < 8:
        return {**result, 'status': 'INSUFFICIENT_COVERAGE'}
    # Exclude the ingress/egress buffer from the baseline fit.
    use = inside | (np.abs(x) >= duration * .75)
    x, y, inside = x[use], y[use], inside[use]
    design = np.column_stack([np.ones(len(x)), x, -inside.astype(float)])
    beta = np.linalg.lstsq(design, y, rcond=None)[0]
    residual = y - design @ beta
    sigma = 1.4826 * np.median(np.abs(residual - np.median(residual)))
    error = float(np.sqrt(max(0., np.linalg.pinv(design.T @ design)[2, 2])) * sigma)
    # Correlated residuals inflate the white-noise error. This is a diagnostic,
    # not a calibrated false-alarm probability or a posterior uncertainty.
    bins = np.floor((x - x.min()) / max(duration / 2, cadence)).astype(int)
    means = [np.mean(residual[bins == b]) * np.sqrt(np.sum(bins == b)) for b in np.unique(bins) if np.sum(bins == b) >= 3]
    inflation = max(1., float(np.std(means) / sigma)) if len(means) >= 3 and sigma > 0 else 1.
    result.update(status='MEASURED', signed_depth_ppt=float(beta[2] * 1000),
                  white_noise_snr=float(beta[2] / error) if error > 0 else None,
                  correlated_noise_factor=inflation,
                  diagnostic_snr=float(beta[2] / (error * inflation)) if error > 0 else None,
                  depth_error_ppt=float(error * inflation * 1000))
    return result


def flatten(time, flux, duration, period, epoch, window_days, extra_mask=None):
    cadence = np.median(np.diff(time))
    window = max(7, int(round(window_days / cadence)) | 1)
    mask = np.abs(phase_distance(time, period, epoch)) < duration
    if extra_mask is not None:
        mask |= extra_mask
    lc = lk.LightCurve(time=time, flux=flux)
    return np.asarray(lc.flatten(window_length=window, mask=mask, break_tolerance=5, niters=3).flux.value)


def alias_scan(time, flux, centers, duration, max_cycles=40):
    first, last = sorted(centers)[0], sorted(centers)[-1]
    rows = []
    for cycles in range(1, max_cycles + 1):
        period = (last - first) / cycles
        lower = int(np.ceil((time.min() - first) / period))
        upper = int(np.floor((time.max() - first) / period))
        measured = []
        for k in range(lower, upper + 1):
            m = measure(time, flux, first + k * period, duration)
            if m['n_in'] >= 3:
                measured.append(m)
        additional = [m for m in measured if min(abs(m['center_btjd'] - c) for c in centers) > duration]
        missing = [m for m in additional if m.get('two_sided_baseline') and m['transit_sampling_fraction'] >= .7
                   and m.get('diagnostic_snr') is not None and m['diagnostic_snr'] < 3]
        rows.append(dict(cycles_between_events=cycles, period_days=float(period), covered_events=len(measured),
                         additional_covered_events=len(additional), diagnostic_missing_events=len(missing),
                         status='TENSION_WITH_COVERED_EVENTS' if missing else 'NOT_EXCLUDED_BY_SAMPLING',
                         note='Sampling screen only; no probability ranking; observed event centres held fixed.'))
    return rows


def clean_json(value):
    if isinstance(value, dict):return {k: clean_json(v) for k,v in value.items()}
    if isinstance(value, (list,tuple)):return [clean_json(v) for v in value]
    if isinstance(value, (float,np.floating)):return float(value) if np.isfinite(value) else None
    if isinstance(value, np.integer):return int(value)
    return value


def summarize(results, aliases, injections, products):
    partial = any(not row['two_sided_baseline'] for row in results if row['column']=='pdcsap_flux')
    non_reproduced = []
    for center in sorted({row['center_btjd'] for row in results}):
        rows = [row for row in results if row['center_btjd']==center and row['processing']=='masked_flatten_2d']
        clean_sap = [row for row in rows if row['column']=='sap_flux' and row.get('two_sided_baseline')
                     and row['transit_sampling_fraction']>=.8 and row.get('diagnostic_snr') is not None]
        corrected = [row for row in rows if row['column']=='pdcsap_flux' and row.get('diagnostic_snr',0) is not None
                     and (row.get('diagnostic_snr') or 0)>=2]
        if corrected and len({row['author'] for row in clean_sap})>=2 and all(row['diagnostic_snr']<3 for row in clean_sap):
            non_reproduced.append(center)
    alternatives = sum(row['status']=='NOT_EXCLUDED_BY_SAMPLING' for row in aliases)
    flags = []
    if partial:flags.append('FOCUS_ONE_SIDED_BASELINE')
    if non_reproduced:flags.append('FOCUS_SIGNAL_NOT_REPRODUCED_IN_SAP_QLP')
    if alternatives>1:flags.append('FOCUS_PERIOD_ALIAS_AMBIGUOUS')
    return dict(review_flags=flags, product_count=sum(not p.get('error') for p in products),
                event_measurement_count=len(results),single_event_injection_count=len(injections),
                sampling_not_excluded_aliases=alternatives,non_reproduced_events_btjd=non_reproduced,
                interpretation_de=('Korrigiertes Signal nicht in den verglichenen SAP/QLP-Daten reproduziert; '
                  'einseitige Basislinie und mehrdeutige Periode. Aufbereitungsartefakt ernsthaft möglich; keine Bestätigung.'
                  if non_reproduced else 'Gezielte Zusatzprüfung abgeschlossen; Quellen und Abdeckung einzeln prüfen.'),
                radius_hz_status='CONDITIONAL_ON_UNCONFIRMED_SIGNAL_AND_PERIOD',
                next_step_de='Zuerst Datenrand und SAP/QLP-Widerspruch klären; Periode, Planetenradius und HZ-Zuordnung sind vorläufig. Zusätzliche Sektoren allein ersetzen diese Prüfung nicht.',
                injection_scope='Known-time single-event sensitivity, not blind period recovery')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report-dir', type=Path, required=True)
    parser.add_argument('--tic', type=int, required=True)
    parser.add_argument('--period', type=float, required=True)
    parser.add_argument('--epoch', type=float, required=True)
    parser.add_argument('--duration', type=float, required=True)
    parser.add_argument('--depth', type=float, required=True)
    parser.add_argument('--events', type=float, nargs='+', required=True)
    parser.add_argument('--local-csv', type=Path, required=True)
    parser.add_argument('--dashboard-dir', type=Path, help='Optionally copy comparison plots into the dashboard lightcurves directory')
    args = parser.parse_args()
    products = json.loads((args.report_dir / 'products.json').read_text())
    results, injections, quality, diagnostics = [], [], [], []
    for product in products:
        if product.get('error'):continue
        path = Path(product['path'])
        lc = lk.read(path, quality_bitmask='default')
        t = np.asarray(lc.time.value, dtype=float)
        with fits.open(path) as hdul:
            raw = hdul[1].data
            q = np.asarray(raw['QUALITY'])
            for center in args.events:
                near = np.abs(np.asarray(raw['TIME']) - center) <= args.duration / 2
                quality.append(dict(author=product['author'],sector=product['sector'],center_btjd=center,
                                    total_in_transit=int(near.sum()),unflagged_in_transit=int(np.sum(near & (q == 0))),
                                    quality_values=sorted(set(int(n) for n in q[near]))))
        columns = [k for k in ['sap_flux','pdcsap_flux','kspsap_flux','det_flux','kspsap_flux_sml','kspsap_flux_lag','det_flux_sml','det_flux_lag'] if k in lc.colnames]
        for column in columns:
            f = np.asarray(lc[column].value,dtype=float)
            finite = np.isfinite(t) & np.isfinite(f)
            time, flux = t[finite], f[finite]
            if len(time) < 20:continue
            order = np.argsort(time);time,flux = time[order],flux[order]
            flux = flux / np.median(flux)
            flat_versions = {'local_linear_raw': flux}
            for window in [1.,2.,4.]:
                flat_versions[f'masked_flatten_{window:g}d'] = flatten(time,flux,args.duration,args.period,args.epoch,window)
            for name,values in flat_versions.items():
                for center in args.events:
                    if center < time.min()-args.duration or center > time.max()+args.duration:continue
                    m = measure(time,values,center,args.duration)
                    results.append(dict(author=product['author'],sector=product['sector'],exptime=product['exptime'],column=column,processing=name,**m))
            if column in ['sap_flux','pdcsap_flux','kspsap_flux','det_flux']:
                diagnostics.append((product,column,time,flat_versions))
                # Synthetic single-event sensitivity; injection centres avoid
                # original ephemeris. No claimed blind period recovery.
                for center in np.linspace(time.min()+1.5,time.max()-1.5,6):
                    if np.min(np.abs(phase_distance(np.array([center]),args.period,args.epoch))) < 2*args.duration:continue
                    before = measure(time,flat_versions['masked_flatten_2d'],center,args.duration)
                    if before.get('status')!='MEASURED' or not before['two_sided_baseline'] or before['transit_sampling_fraction']<.8:continue
                    injected = flux.copy();injected[np.abs(time-center)<=args.duration/2] *= 1-args.depth
                    recovered = flatten(time,injected,args.duration,args.period,args.epoch,2.)
                    after = measure(time,recovered,center,args.duration)
                    injections.append(dict(author=product['author'],sector=product['sector'],column=column,center_btjd=float(center),
                        injected_depth_ppt=args.depth*1000,
                        incremental_depth_ppt=after['signed_depth_ppt']-before['signed_depth_ppt'],
                        recovered_fraction=(after['signed_depth_ppt']-before['signed_depth_ppt'])/(args.depth*1000),
                        diagnostic_snr_after=after['diagnostic_snr'],scope='single-event, known timing, no blind period search'))
        print(f"Audited {product['author']} S{product['sector']}",flush=True)
    data = pd.read_csv(args.local_csv)
    aliases = alias_scan(data.time.to_numpy(),data.flux.to_numpy(),args.events,args.duration)
    pd.DataFrame(results).to_csv(args.report_dir/'event_measurements.csv',index=False)
    pd.DataFrame(injections).to_csv(args.report_dir/'single_event_injections.csv',index=False)
    pd.DataFrame(quality).to_csv(args.report_dir/'quality_at_events.csv',index=False)
    pd.DataFrame(aliases).to_csv(args.report_dir/'period_alias_sampling.csv',index=False)
    plot_files = []
    for event_index, center in enumerate(args.events):
        eligible = [(p,c,t,v) for p,c,t,v in diagnostics if t.min()-args.duration<=center<=t.max()+args.duration]
        fig, axes = plt.subplots(len(eligible),1,figsize=(10,max(3,2*len(eligible))),squeeze=False,sharex=True)
        for ax,(product,column,time,versions) in zip(axes[:,0],eligible):
            for name in ['local_linear_raw','masked_flatten_2d']:
                y=versions[name];local=np.abs(time-center)<1.25
                ax.scatter((time[local]-center)*24,(y[local]-np.median(y[local]))*1000,s=3,alpha=.45,label=name)
            ax.axvspan(-args.duration*12,args.duration*12,color='orange',alpha=.15)
            ax.set_ylabel('relative flux (ppt)');ax.set_title(f"{product['author']} S{product['sector']} {column}",fontsize=10);ax.legend(fontsize=7)
        axes[-1,0].set_xlabel('Hours from predicted centre (BTJD '+f'{center:.6f}'+')')
        plot_path = args.report_dir/f'event_{center:.3f}.png'
        fig.tight_layout();fig.savefig(plot_path,dpi=140);plt.close(fig)
        if args.dashboard_dir:
            relative = f'lightcurves/TIC_{args.tic}_focus_event_{event_index}.png'
            destination = args.dashboard_dir/relative;destination.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(plot_path,destination);plot_files.append(relative)
    report = dict(TIC=args.tic,period=args.period,epoch=args.epoch,duration=args.duration,
                  summary=summarize(results,aliases,injections,products),
                  status='FOCUSED_REVIEW',products=products,event_measurements=results,quality_at_events=quality,
                  period_alias_sampling=aliases,single_event_injections=injections,
                  limitations=['Signed box+linear fits are diagnostics, not planet validation.',
                   'Diagnostic SNR includes a residual-bin inflation factor; not a false-alarm probability.',
                   'Pipelines share telescope observations and are not independent astrophysical confirmations.',
                   'Aliases use the original two event centres, not newly fitted transit timing.',
                   'Injections assess known-time single-event sensitivity, not blind period recovery.',
                   'No pixel-level source localization or radial-velocity confirmation in this report.'])
    report['summary']['plot_files'] = plot_files
    (args.report_dir/'focused_analysis.json').write_text(json.dumps(clean_json(report),indent=2,allow_nan=False))
    print('Wrote focused_analysis.json',flush=True)

if __name__=='__main__':main()
