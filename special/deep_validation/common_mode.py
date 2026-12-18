"""Common-mode test: same box depth at the same times for other stars on the same camera/CCD."""
import glob, json, math, sys
import numpy as np
from astropy.io import fits
BAD = 1|2|4|8|16|32|128|1024|2048|4096
DUR, WIN = 0.468, 1.5
events = {57: 2874.4611649999997, 77: 3401.963789, 83: 3577.7979969999997}
target = '/Users/koni/astro_projects/tess_fits/survey/TIC_407544108'
def ccd(path):
    with fits.open(path) as h: return h[0].header.get('CAMERA'), h[0].header.get('CCD')
def depth(path, tc):
    with fits.open(path) as h:
        d = h[1].data; t = np.array(d['TIME'], float); f = np.array(d['PDCSAP_FLUX'], float); q = np.array(d['QUALITY'], int)
    g = np.isfinite(t) & np.isfinite(f) & ((q & BAD) == 0) & (np.abs(t - tc) < WIN)
    if g.sum() < 100: return None
    t, f = t[g], f[g]; inn = np.abs(t - tc) < DUR / 2; out = np.abs(t - tc) > DUR
    if inn.sum() < 5 or out.sum() < 50: return None
    c = np.polyfit(t[out] - tc, f[out], 2); f = f / np.polyval(c, t - tc)
    s = np.std(f[out]); return (1 - f[inn].mean()) / (s / math.sqrt(inn.sum()))
res = {}
for sec, tc in events.items():
    tpath = glob.glob(f'{target}/*s00{sec}*')[0]; cam = ccd(tpath); own = depth(tpath, tc)
    others = []
    for p in glob.glob(f'/Users/koni/astro_projects/tess_fits/survey/TIC_*/hlsp_tess-spoc*-s00{sec}_*.fits'):
        if '407544108' in p: continue
        try:
            if ccd(p) != cam: continue
            v = depth(p, tc)
        except Exception: continue
        if v is not None: others.append(v)
        if len(others) >= 150: break
    o = np.array(others)
    res[sec] = {'camera_ccd': cam, 'target_snr': round(own, 2), 'n_other_stars': len(o), 'median_snr_others': round(float(np.median(o)), 2) if len(o) else None,
                'fraction_others_snr_ge_3': round(float(np.mean(o >= 3)), 3) if len(o) else None, 'fraction_others_ge_target': round(float(np.mean(o >= own)), 3) if len(o) else None}
    print(sec, res[sec], flush=True)
json.dump(res, open(sys.argv[1], 'w'), indent=1)
