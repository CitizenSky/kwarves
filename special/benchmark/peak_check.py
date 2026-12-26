"""Strongest BLS peak (period, SNR, robust SDE) of every pilot star with the survey's own functions (read only).

Shows whether a known planet is at the top of the periodogram but stopped by the SDE threshold.
  python peak_check.py
"""
import os, sys, glob, json, pathlib, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), 'survey'))
import search as S, config as C
from concurrent.futures import ProcessPoolExecutor
ref = {s['tic']: s for s in json.load(open(os.path.join(HERE, 'reference_set.json')))['stars']}
pilot = json.load(open(os.path.join(HERE, 'reference_set.json')))['pilot']
def one(tic):
    prods = []
    for f in sorted(glob.glob(f'/Users/koni/astro_projects/tess_fits/survey/TIC_{tic}/*.fits')):
        try: prods.append(S.load_product(pathlib.Path(f), tic, None))
        except Exception: pass
    flat = S.flatten(prods); fl_ = S.flatten(prods, C.LONG_TREND_DAYS)
    t, f = S._stitched(flat); tb, fb, eb = S._binned(t, f, C.BIN_MINUTES)
    _, fl, el = S._binned(*S._stitched(fl_), C.BIN_MINUTES)
    per = S.period_grid(tb, np.array(C.DURATIONS))
    r = S.segmented_bls(tb, fb, eb, per, fl, el, None, None, 0.0)
    i = int(np.nanargmax(r['power']))
    P = float(r['period'][i]); truth = [p['period'] for p in ref[tic]['truth'].get('PLANET', [])]
    m = any(abs(P / tp - 1) < 0.01 for tp in truth)
    return tic, ref[tic]['label'], round(P, 4), round(float(r['depth_snr'][i]), 1), round(float(S.robust_sde(r['power'], i)), 2), m, len({p['sector'] for p in prods}), round(float(t.max() - t.min()))
if __name__ == '__main__':
    with ProcessPoolExecutor(3) as ex:
        rows = list(ex.map(one, pilot))
    for r in sorted(rows, key=lambda r: (r[1], -r[3])): print(r)
