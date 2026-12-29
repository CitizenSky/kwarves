#!/usr/bin/env python3
"""Render measured native-v3 photometry for the dashboard; never refit or rescore."""
import argparse, hashlib, json, os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from PIL import Image
from candidate_lifecycle import active_targets

SCRIPTS = Path(__file__).resolve().parents[1]
DASHBOARD = SCRIPTS / 'dashboard'
POINT_COLOUR, MEDIAN_COLOUR, WINDOW_COLOUR = '#27788a', '#bd5222', '#e3ad39'
# Plot colours that must survive the palette reduction exactly (the median points are few
# pixels, so an adaptive 64-colour palette used to merge them into a dark brown).
KEY_COLOURS = [(255, 255, 255), (0, 0, 0), (39, 120, 138), (189, 82, 34), (227, 173, 57), (251, 245, 231)]


def optimize_png(path, colours=64):
    """Reduce the PNG to a small palette while keeping the key plot colours exact."""
    with Image.open(path) as image:
        rgb = image.convert('RGB')
    adaptive = rgb.quantize(colors=colours - len(KEY_COLOURS), dither=Image.Dither.NONE)
    flat = adaptive.getpalette()[:3 * (colours - len(KEY_COLOURS))]
    for colour in KEY_COLOURS:
        flat.extend(colour)
    palette = Image.new('P', (1, 1))
    palette.putpalette(flat + [0] * (768 - len(flat)))
    rgb.quantize(palette=palette, dither=Image.Dither.NONE).save(path, optimize=True)


def render(record_path):
    record = json.loads(Path(record_path).read_text())
    tic = record['TIC']; m = record['summary']; search = m['search']
    source = Path(record['lightcurve_path'])
    values = np.loadtxt(source, delimiter=',', skiprows=1)
    if values.ndim != 2 or values.shape[1] != 2 or not np.isfinite(values).all():
        raise ValueError(f'Invalid photometry for TIC {tic}')
    t, flux = values.T
    period, epoch, duration = (search[k] for k in ('period', 'epoch', 'duration'))
    if period <= 0 or duration <= 0:
        raise ValueError(f'Invalid ephemeris for TIC {tic}')
    hours = ((t - epoch + period / 2) % period - period / 2) * 24
    relative = f'lightcurves/v3_TIC_{tic}_lightcurve.png'
    fig, axes = plt.subplots(3, 1, figsize=(12, 8.5), layout='constrained')
    for ax in axes:
        ax.grid(alpha=.18); ax.set_ylabel('Normalisierter Fluss')
        ax.ticklabel_format(useOffset=False, style='plain')
    # Every measured point is plotted; no negative-dip clipping or model curve.
    axes[0].plot(t, flux, '.', color=POINT_COLOUR, markersize=1, alpha=.55, rasterized=True)
    axes[0].set_xlabel('Zeit [BTJD = BJD − 2457000]')
    axes[0].set_title(f'TIC {tic} · vollständiger Verlauf der neu ausgewerteten Messpunkte')
    axes[1].plot(hours, flux, '.', color=POINT_COLOUR, markersize=1, alpha=.35, rasterized=True)
    axes[1].set_xlabel('Zeit relativ zum erwarteten Transit [Stunden] · gesamte Phase')
    window = min(period * 12, max(duration * 24 * 3, 3))
    mask = np.abs(hours) <= window
    axes[2].plot(hours[mask], flux[mask], '.', color=POINT_COLOUR, markersize=1.8, alpha=.4, rasterized=True)
    edges = np.linspace(-window, window, 81)
    bins = np.digitize(hours[mask], edges) - 1
    centers=[]; medians=[]
    for i in range(80):
        samples=flux[mask][bins == i]
        if len(samples) >= 3:
            centers.append((edges[i]+edges[i+1])/2); medians.append(np.median(samples))
    axes[2].plot(centers, medians, '.', color=MEDIAN_COLOUR, markersize=4, label='Median je Zeitintervall (≥ 3 Punkte)')
    axes[2].axvspan(-duration * 12, duration * 12, color=WINDOW_COLOUR, alpha=.12, label='Erwartetes Transitfenster')
    axes[2].set_xlim(-window, window); axes[2].set_xlabel('Phasengefaltete Transitvergrößerung [Stunden]')
    axes[2].legend(fontsize=8, loc='best')
    fig.suptitle(f'TESS · trendbereinigte PDCSAP-Photometrie · P = {period:.8g} d · {len(t):,} Messpunkte', fontsize=12)
    fig.supxlabel('Nur vorhandene native Sektoren · Phasenlage nach lokaler Hypothese · keine Planetenbestätigung', fontsize=9)
    output=DASHBOARD / relative
    fig.savefig(output, dpi=100, metadata={'Title':f'TIC {tic} native-v3 measured light curve'})
    plt.close(fig)
    optimize_png(output)
    return str(tic), {'tic':tic,'image':relative,'image_sha256':hashlib.sha256(output.read_bytes()).hexdigest(),
        'csv_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'points':len(t),
        'period':period,'epoch':epoch,'duration':duration,'core_sha256':record['core_sha256'],
        'version':record['version'],'coverage_status':m['native_coverage_status'],
        'event_plot':m['plot_file'],'processing':'NATIVE_V3_TREND_CORRECTED_PDCSAP'}


def reuse(record_path, existing):
    """Delta run: an image is redrawn only when its light curve or ephemeris changed. Returns the updated metadata
    of an unchanged image (coverage status and event plot follow the current record), or None to redraw."""
    record = json.loads(Path(record_path).read_text())
    old = existing.get(str(record['TIC']))
    if not old:
        return None
    m = record['summary']; search = m['search']; image = DASHBOARD / old['image']
    source = Path(record['lightcurve_path'])
    same = (image.exists() and source.exists() and old.get('core_sha256') == record['core_sha256']
            and old.get('version') == record['version']
            and all(old.get(k) == search[k] for k in ('period', 'epoch', 'duration'))
            and old.get('csv_sha256') == hashlib.sha256(source.read_bytes()).hexdigest()
            and old.get('image_sha256') == hashlib.sha256(image.read_bytes()).hexdigest())
    return {**old, 'coverage_status': m['native_coverage_status'], 'event_plot': m['plot_file']} if same else None


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-dir',type=Path,required=True)
    parser.add_argument('--workers',type=int,default=4)
    args=parser.parse_args()
    targets=active_targets(json.loads((args.run_dir/'targets.json').read_text()))
    files=[str(args.run_dir/f"TIC_{t['TIC']}/reassessment.json") for t in targets]
    existing=DASHBOARD/'native-lightcurves.json'
    records=json.loads(existing.read_text())['candidates'] if existing.exists() else {}
    todo = []
    for path in files:
        kept = reuse(path, records)
        if kept: records[str(kept['tic'])] = kept
        else: todo.append(path)
    print(f'Delta: {len(files) - len(todo)} images unchanged, {len(todo)} to draw', flush=True)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for count, (tic, metadata) in enumerate(pool.map(render, todo, chunksize=4),1):
            records[tic]=metadata
            if count%100 == 0:print(f'Rendered {count}/{len(files)}',flush=True)
    (DASHBOARD/'native-lightcurves.json').write_text(json.dumps({'schema':1,'candidates':records},indent=2)+'\n')
    # Update the existing published bundle without altering scientific results.
    path=DASHBOARD/'candidates-summary.json'; summary=json.loads(path.read_text())
    for c in summary['candidates']:
        metadata=records[str(c['tic'])]; c['lightcurveImg']=metadata['image']
        detailpath=DASHBOARD/c['detailsPath']; detail=json.loads(detailpath.read_text())
        for field in ('lightcurveImg','lightcurveImgLocal','lightcurveImgDeploy'):detail[field]=metadata['image']
        detail['nativeLightcurve']=metadata
        detailpath.write_text(json.dumps(detail,ensure_ascii=False,separators=(',',':')))
    path.write_text(json.dumps(summary,ensure_ascii=False,separators=(',',':')))
    print(f'Published {len(records)} measured light curves',flush=True)

if __name__=='__main__':main()
