#!/usr/bin/env python3
"""Read-only deep check of one transit hypothesis from local original TESS light curves (SPOC, TESS-SPOC or QLP).

  python deep_check.py TIC P T0 DUR RSTAR MSTAR OUTDIR

Per epoch with data: trapezoid fit (depth, mid-time, T14), local depth, data gaps / sector edges / momentum
dumps (production near_gap), centroid and background shifts. Fold, chi2 of depths, O-C with a free linear
ephemeris, jackknife, aliases (P/3..3P, epochs with data but no dip), odd/even, a phase scan for secondary
eclipses at any phase, Lomb-Scargle rotation, and a common-mode test with other local stars on the same CCD.
Nothing in the database, matrix or dashboard is changed.
"""
import glob, json, math, os, sys
import numpy as np
from astropy.io import fits
from astropy.timeseries import LombScargle
from scipy.optimize import least_squares
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

TIC = int(sys.argv[1]); P0, T00, D0 = map(float, sys.argv[2:5]); RSTAR, MSTAR = map(float, sys.argv[5:7]); OUT = sys.argv[7]
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, "/Users/koni/astro_projects/scripts/main")
from single_transit_search import near_gap  # production gap rule

WIN = max(1.0, 3 * D0)
BAD = 1 | 2 | 4 | 8 | 16 | 32 | 128 | 1024 | 2048 | 4096
ROOT = "/Users/koni/astro_projects/tess_fits"
# light curves that only exist in the lightkurve download cache on the external disk "Astro"
CACHE = "/Volumes/Astro/lightkurve/cache/mastDownload"

def read(path):
    with fits.open(path, memmap=False) as h:
        d = h[1].data; names = set(d.names); hdr = h[0].header
        flux = "PDCSAP_FLUX" if "PDCSAP_FLUX" in names else "SYS_RM_FLUX" if "SYS_RM_FLUX" in names else "SAP_FLUX"
        cx = "MOM_CENTR1" if "MOM_CENTR1" in names else "SAP_X" if "SAP_X" in names else None
        cy = "MOM_CENTR2" if "MOM_CENTR2" in names else "SAP_Y" if "SAP_Y" in names else None
        t = np.array(d["TIME"], float); f = np.array(d[flux], float); sap = np.array(d["SAP_FLUX"], float)
        q = np.array(d["QUALITY"], int)
        x = np.array(d[cx], float) if cx else np.full(len(t), np.nan); y = np.array(d[cy], float) if cy else np.full(len(t), np.nan)
        b = np.array(d["SAP_BKG"], float) if "SAP_BKG" in names else np.full(len(t), np.nan)
        cam, ccd, sec = hdr.get("CAMERA"), hdr.get("CCD"), hdr.get("SECTOR")
    g = np.isfinite(t) & np.isfinite(f) & np.isfinite(sap) & ((q & BAD) == 0) & (f > 0)
    return dict(sector=sec, cam=cam, ccd=ccd, flux=flux, path=path, t=t[g], f=f[g] / np.median(f[g]), sap=sap[g] / np.median(sap[g]),
                x=x[g], y=y[g], b=b[g], tq=t, q=q)

files = sorted(glob.glob(f"{ROOT}/**/*{TIC:016d}*.fits", recursive=True))
if os.path.isdir(CACHE):
    have = {os.path.basename(f) for f in files}
    files += sorted(f for f in glob.glob(f"{CACHE}/*/*{TIC:016d}*/*{TIC:016d}*.fits")
                    if ("_lc.fits" in f or "_llc.fits" in f) and os.path.basename(f) not in have)
files = [f for f in files if "_tp.fits" not in f]
prods, seen = [], set()
for f in files:
    try:
        p = read(f)
    except Exception as e:
        continue
    if p["sector"] in seen or len(p["t"]) < 50: continue   # one product per sector
    seen.add(p["sector"]); prods.append(p)
prods.sort(key=lambda p: p["sector"])
alltime = np.concatenate([p["t"] for p in prods])
rep = {"tic": TIC, "files": len(files), "sectors": [p["sector"] for p in prods], "flux": sorted({p["flux"] for p in prods})}

def detrend(t, f, tc, dur):
    out = np.abs(t - tc) > 0.75 * dur
    if out.sum() < 20: return None
    return f / np.polyval(np.polyfit(t[out] - tc, f[out], 2), t - tc)

def trap(t, depth, tc, t14, ratio):
    tf = ratio * t14; x = np.abs(t - tc); m = np.zeros_like(t); m[x <= tf / 2] = depth
    ing = (x > tf / 2) & (x < t14 / 2)
    if t14 > tf: m[ing] = depth * (t14 / 2 - x[ing]) / ((t14 - tf) / 2)
    return 1 - m

def fit(t, f, tc0, dur, depth0):
    o = np.abs(t - tc0) > dur
    err = np.std(f[o]) if o.sum() > 10 else 1e-3
    r = least_squares(lambda p: (trap(t, *p) - f) / err, [depth0, tc0, dur, 0.5],
                      bounds=([0, tc0 - 0.25, 0.04, 0], [0.5, tc0 + 0.25, 1.5, 1]))
    cov = np.linalg.pinv(r.jac.T @ r.jac) * max(1.0, np.sum(r.fun ** 2) / max(1, len(f) - 4)); e = np.sqrt(np.diag(cov))
    return dict(depth=float(r.x[0]), depth_err=float(e[0]), tc=float(r.x[1]), tc_err=float(e[1]), t14=float(r.x[2]), t14_err=float(e[2]),
                ratio=float(r.x[3]), noise=float(err))

def box(t, f, tc, dur):
    i = np.abs(t - tc) < dur / 2; o = np.abs(t - tc) > 0.75 * dur
    if i.sum() < 5 or o.sum() < 20: return None
    n = i.sum(); err = np.std(f[o]) / math.sqrt(n)
    oo = f[o]; bins = [np.mean(oo[k:k + n]) for k in range(0, len(oo) - n, max(1, n // 2))]
    red = max(1.0, np.std(bins) / err) if len(bins) > 3 else 1.0
    dep = 1 - np.mean(f[i]); return dict(depth=float(dep), err=float(err * red), snr=float(dep / (err * red)), n_in=int(n))

def epochs(P, T0):
    return range(int((alltime.min() - T0) // P) - 1, int((alltime.max() - T0) // P) + 2)

def measure(P, T0, dur, key="f"):
    rows = []
    for n in epochs(P, T0):
        tc = T0 + n * P
        for p in prods:
            w = np.abs(p["t"] - tc) < WIN
            if (np.abs(p["t"][w] - tc) < dur / 2).sum() < 5: continue
            fd = detrend(p["t"][w], p[key][w], tc, dur)
            if fd is None: continue
            r = box(p["t"][w], fd, tc, dur)
            if r: rows.append(dict(epoch=n, sector=p["sector"], tc=tc, **r))
    return rows

def combine(rows):
    if not rows: return None
    d = np.array([r["depth"] for r in rows]); e = np.array([r["err"] for r in rows]); w = 1 / e ** 2
    m = float(np.sum(w * d) / np.sum(w)); return dict(n=len(rows), depth=m, err=float(math.sqrt(1 / np.sum(w))), snr=float(m * math.sqrt(np.sum(w))),
                                                   chi2=float(np.sum(((d - m) / e) ** 2)))

# ---- all epochs with data at the hypothesis ----
allrows = measure(P0, T00, D0)
rep["epochs_with_data"] = [dict(epoch=r["epoch"], sector=r["sector"], depth_ppm=round(r["depth"] * 1e6), err_ppm=round(r["err"] * 1e6), snr=round(r["snr"], 1)) for r in allrows]
rep["all_epochs_combined"] = combine(allrows)

# ---- per-event fits for epochs with a dip (snr >= 3) plus gap/edge/centroid diagnostics ----
events, xs, ys = [], [], []
for r in allrows:
    p = next(q for q in prods if q["sector"] == r["sector"]); tc = r["tc"]
    w = np.abs(p["t"] - tc) < WIN; t = p["t"][w]; fd = detrend(t, p["f"][w], tc, D0); sd = detrend(t, p["sap"][w], tc, D0)
    ev = dict(epoch=r["epoch"], sector=r["sector"], box_depth_ppm=r["depth"] * 1e6, box_err_ppm=r["err"] * 1e6, box_snr=r["snr"])
    ev.update(fit(t, fd, tc, D0, max(r["depth"], 1e-4)))
    sb = box(t, sd, tc, D0) if sd is not None else None
    ev["sap_depth_ppm"] = sb["depth"] * 1e6 if sb else None; ev["sap_err_ppm"] = sb["err"] * 1e6 if sb else None
    ev["near_gap"] = bool(near_gap(p["t"], tc, D0)); ev["sector_edge_d"] = float(min(tc - p["t"].min(), p["t"].max() - tc))
    qn = p["q"][np.abs(p["tq"] - tc) < 0.5]; ev["dumps_within_0p5d"] = int(((qn & 32) != 0).sum()); ev["flagged_within_0p5d"] = int(((qn & BAD) != 0).sum())
    inn = np.abs(t - tc) < D0 / 2; out = np.abs(t - tc) > 0.75 * D0
    for k in ("x", "y", "b"):
        a = p[k][w]; o = out & np.isfinite(a); i = inn & np.isfinite(a)
        if o.sum() > 10 and i.sum() > 3:
            res = a - np.polyval(np.polyfit(t[o] - tc, a[o], 1), t - tc)
            ev[f"{k}_sigma"] = float(np.mean(res[i]) / (np.std(res[o]) / math.sqrt(i.sum())))
    events.append(ev); xs.append(t - tc); ys.append(fd)
rep["events"] = events

dip = [k for k, e in enumerate(events) if e["box_snr"] >= 3]
rep["epochs_with_dip"] = [events[k]["epoch"] for k in dip]
rep["epochs_without_dip"] = [dict(epoch=e["epoch"], sector=e["sector"], depth_ppm=round(e["box_depth_ppm"]), err_ppm=round(e["box_err_ppm"]))
                             for k, e in enumerate(events) if k not in dip]

# ---- fold of dip events, depth chi2, Rp ----
if dip:
    xf = np.concatenate([xs[k] for k in dip]); yf = np.concatenate([ys[k] for k in dip])
    fo = fit(xf, yf, 0.0, D0, 1e-3)
    d = np.array([events[k]["depth"] for k in dip]); de = np.array([events[k]["depth_err"] for k in dip]); w = 1 / de ** 2
    m = float(np.sum(w * d) / np.sum(w))
    rho = MSTAR / RSTAR ** 3
    rep["fold"] = dict(**fo, median_depth=float(1 - np.median(yf[np.abs(xf) < D0 * 0.3]) / np.median(yf[np.abs(xf) > 0.75 * D0])),
                       per_event_chi2=float(np.sum(((d - m) / de) ** 2)), dof=len(d) - 1,
                       rp_earth=math.sqrt(max(fo["depth"], 0)) * RSTAR * 109.2,
                       t14_max_central_h=13.0 * (P0 / 365.25) ** (1 / 3) * rho ** (-1 / 3))
    # O-C with free linear ephemeris
    ep = np.array([events[k]["epoch"] for k in dip]); tcs = np.array([events[k]["tc"] for k in dip]); te = np.array([events[k]["tc_err"] for k in dip])
    if len(dip) >= 2:
        A = np.vstack([np.ones_like(ep), ep]).T; W = np.diag(1 / np.maximum(te, 1e-4) ** 2)
        c = np.linalg.solve(A.T @ W @ A, A.T @ W @ tcs); cv = np.linalg.inv(A.T @ W @ A); oc = tcs - A @ c
        rep["ephemeris_fit"] = dict(T0=float(c[0]), P=float(c[1]), P_err=float(math.sqrt(cv[1, 1])))
        rep["oc"] = [dict(epoch=int(a), oc_min=round(float(o * 1440), 1), err_min=round(float(s * 1440), 1), sigma=round(float(o / max(s, 1e-6)), 1)) for a, o, s in zip(ep, oc, te)]
    # jackknife
    rep["jackknife"] = []
    for k in dip:
        keep = [j for j in dip if j != k]
        if not keep: continue
        fj = fit(np.concatenate([xs[j] for j in keep]), np.concatenate([ys[j] for j in keep]), 0.0, D0, 1e-3)
        rep["jackknife"].append(dict(left_out=events[k]["epoch"], depth_ppm=round(fj["depth"] * 1e6), t14_h=round(fj["t14"] * 24, 2)))

# ---- aliases ----
Pf = rep.get("ephemeris_fit", {}).get("P", P0); Tf = rep.get("ephemeris_fit", {}).get("T0", T00)
rep["aliases"] = {}
for name, k in (("P/3", 1 / 3), ("P/2", 1 / 2), ("P", 1), ("2P", 2), ("3P", 3)):
    rows = measure(Pf * k, Tf, D0)
    rep["aliases"][name] = dict(period=Pf * k, **(combine(rows) or {"n": 0}),
                                epochs=[(r["epoch"], round(r["depth"] * 1e6), round(r["snr"], 1)) for r in rows])
rep["tess_ratios"] = dict(P_over_27p4=Pf / 27.4, P_over_13p7=Pf / 13.7)

# ---- odd/even ----
odd = [events[k] for k in dip if events[k]["epoch"] % 2]; even = [events[k] for k in dip if not events[k]["epoch"] % 2]
def wm(es):
    if not es: return None
    d = np.array([e["depth"] for e in es]); e = np.array([x["depth_err"] for x in es]); w = 1 / e ** 2
    return float(np.sum(w * d) / np.sum(w)), float(math.sqrt(1 / np.sum(w)))
o, e = wm(odd), wm(even)
rep["odd_even"] = dict(odd_epochs=[x["epoch"] for x in odd], even_epochs=[x["epoch"] for x in even], odd=o, even=e,
                       sigma=abs(o[0] - e[0]) / math.hypot(o[1], e[1]) if o and e else None)

# ---- secondary scan at any phase ----
scan = []
for ph in np.arange(0.05, 0.951, 0.005):
    c = combine(measure(Pf, Tf + ph * Pf, D0))
    if c and c["n"] >= 2: scan.append(dict(phase=round(float(ph), 3), **c))
scan.sort(key=lambda s: -s["snr"])
rep["secondary_at_0p5"] = next((s for s in scan if abs(s["phase"] - 0.5) < 1e-6), None)
rep["secondary_scan_top"] = scan[:5]
rep["secondary_scan_trials"] = len(scan)

# ---- rotation on masked light curve ----
tt, ff = [], []
for p in prods:
    ph = ((p["t"] - Tf + Pf / 2) % Pf) - Pf / 2; k = np.abs(ph) > D0
    tt.append(p["t"][k]); ff.append(p["sap"][k] / np.median(p["sap"][k]))
tt, ff = np.concatenate(tt), np.concatenate(ff)
fr, pw = LombScargle(tt, ff).autopower(minimum_frequency=1 / 60, maximum_frequency=1 / 0.2, samples_per_peak=5)
top = np.argsort(pw)[::-1]; peaks = []
for i in top:
    if all(abs(1 / fr[i] - q["period"]) / q["period"] > 0.05 for q in peaks): peaks.append(dict(period=float(1 / fr[i]), power=float(pw[i])))
    if len(peaks) == 5: break
rep["rotation_sap_masked"] = peaks

# ---- common mode on the same CCD ----
cm = []
for k in dip:
    ev = events[k]; p = next(q for q in prods if q["sector"] == ev["sector"]); tc = ev["tc"]
    others = []
    for f in glob.glob(f"{ROOT}/**/*s{ev['sector']:04d}*.fits", recursive=True):
        if f"{TIC:016d}" in f: continue
        try:
            with fits.open(f, memmap=False) as h:
                if (h[0].header.get("CAMERA"), h[0].header.get("CCD")) != (p["cam"], p["ccd"]): continue
            q = read(f)
        except Exception:
            continue
        w = np.abs(q["t"] - tc) < WIN
        fd = detrend(q["t"][w], q["f"][w], tc, D0) if w.sum() > 50 else None
        r = box(q["t"][w], fd, tc, D0) if fd is not None else None
        if r: others.append(r["snr"])
        if len(others) >= 60: break
    a = np.array(others)
    cm.append(dict(epoch=ev["epoch"], sector=ev["sector"], target_snr=round(ev["box_snr"], 1), n_other=len(a),
                   frac_other_snr_ge3=round(float(np.mean(a >= 3)), 2) if len(a) else None,
                   frac_other_ge_target=round(float(np.mean(a >= ev["box_snr"])), 2) if len(a) else None))
rep["common_mode"] = cm

# ---- plot ----
if dip:
    fig, ax = plt.subplots(1, len(dip) + 1, figsize=(3.6 * (len(dip) + 1), 3.2), sharey=True)
    for j, k in enumerate(dip):
        b = np.arange(-WIN, WIN, 0.5 / 24); ix = np.digitize(xs[k], b)
        ax[j].plot(xs[k] * 24, (ys[k] - 1) * 1e6, ".", ms=1, color="0.7")
        ax[j].plot([xs[k][ix == i].mean() * 24 for i in range(1, len(b)) if (ix == i).sum() > 3],
                   [(ys[k][ix == i].mean() - 1) * 1e6 for i in range(1, len(b)) if (ix == i).sum() > 3], "k.-", ms=3)
        ax[j].axvspan(-D0 * 12, D0 * 12, color="orange", alpha=.15); ax[j].set_title(f"S{events[k]['sector']} E{events[k]['epoch']}", fontsize=9)
    ax[-1].plot(xf * 24, (yf - 1) * 1e6, ".", ms=1, color="0.7"); xx = np.linspace(-WIN, WIN, 800)
    ax[-1].plot(xx * 24, (trap(xx, fo["depth"], fo["tc"], fo["t14"], fo["ratio"]) - 1) * 1e6, "r-"); ax[-1].set_title("Faltung")
    lim = max(3000, 4 * fo["depth"] * 1e6); ax[0].set_ylim(-lim, lim / 2); fig.tight_layout(); fig.savefig(f"{OUT}/events.png", dpi=110)
json.dump(rep, open(f"{OUT}/report.json", "w"), indent=1, default=float)
print("done", OUT)
