#!/usr/bin/env python3
"""Read-only deep check of TIC 276915851 from the original QLP light curves (all local sectors)."""
import glob, json, math
import numpy as np
from astropy.io import fits
from astropy.timeseries import LombScargle
from scipy.optimize import least_squares
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

TIC = 276915851
P0, T00, D0 = 91.094417, 2852.59554, 0.26
RSTAR = 0.677
OUT = "/private/tmp/claude-501/-Users-koni-astro-projects-scripts/39e9bb29-6299-5674-9851-c86896669916/scratchpad/deep/out276"
import os; os.makedirs(OUT, exist_ok=True)
WIN = 1.0

prods = []
for f in sorted(glob.glob(f"/Users/koni/astro_projects/tess_fits/survey/TIC_{TIC}/*.fits")):
    with fits.open(f) as h:
        d = h[1].data; s = h[0].header.get("SECTOR")
        t = np.array(d["TIME"], float); sap = np.array(d["SAP_FLUX"], float)
        q = np.array(d["QUALITY"], int); x = np.array(d["SAP_X"], float); y = np.array(d["SAP_Y"], float); bkg = np.array(d["SAP_BKG"], float)
    g = np.isfinite(t) & np.isfinite(sap) & (q == 0)
    prods.append(dict(sector=s, t=t[g], sap=sap[g] / np.nanmedian(sap[g]), x=x[g], y=y[g], bkg=bkg[g], tq=t, q=q))
alltime = np.concatenate([p["t"] for p in prods])
rep = {"sectors": [p["sector"] for p in prods]}

def window(p, tc, win=WIN):
    m = np.abs(p["t"] - tc) < win
    return p["t"][m], p["sap"][m], p["x"][m], p["y"][m], p["bkg"][m]

def detrend(t, f, tc, dur):
    out = np.abs(t - tc) > 0.75 * dur
    if out.sum() < 15: return None
    c = np.polyfit(t[out] - tc, f[out], 2)
    return f / np.polyval(c, t - tc)

def trap(t, depth, tc, t14, ratio):
    tf = ratio * t14; x = np.abs(t - tc); m = np.zeros_like(t)
    m[x <= tf / 2] = depth
    ing = (x > tf / 2) & (x < t14 / 2)
    if t14 > tf: m[ing] = depth * (t14 / 2 - x[ing]) / ((t14 - tf) / 2)
    return 1 - m

def fit_event(t, f, tc0, dur):
    err = np.std(f[np.abs(t - tc0) > dur]) if (np.abs(t - tc0) > dur).sum() > 10 else 0.005
    r = least_squares(lambda p: (trap(t, *p) - f) / err, [0.13, tc0, dur, 0.5],
                      bounds=([0, tc0 - 0.2, 0.05, 0.0], [0.6, tc0 + 0.2, 0.8, 1.0]))
    J = r.jac; cov = np.linalg.pinv(J.T @ J) * max(1.0, np.sum(r.fun ** 2) / max(1, len(f) - 4))
    e = np.sqrt(np.diag(cov))
    return dict(depth=r.x[0], depth_err=e[0], tc=r.x[1], tc_err=e[1], t14=r.x[2], t14_err=e[2], ratio=r.x[3], ratio_err=e[3],
                chi2=float(np.sum(r.fun ** 2)), n=len(f), noise=err)

# ---------------- events at the pipeline ephemeris (all epochs with data) ----------------
events = []
for n in range(int((alltime.min() - T00) // P0) - 1, int((alltime.max() - T00) // P0) + 2):
    tc = T00 + n * P0
    for p in prods:
        t, f, x, y, b = window(p, tc)
        if (np.abs(t - tc) < D0 / 2).sum() < 5: continue
        fd = detrend(t, f, tc, D0)
        if fd is None: continue
        ev = dict(epoch=n, sector=p["sector"], tc_pred=tc, **fit_event(t, fd, tc, D0))
        inn = np.abs(t - tc) < D0 / 2; out = np.abs(t - tc) > 0.75 * D0
        ev["median_depth"] = float(1 - np.median(fd[inn]) / np.median(fd[out]))
        # data gaps / sector edges / quality flags around the event
        tg = np.sort(p["t"]); near = tg[np.abs(tg - tc) < 1.0]
        ev["max_gap_h_within_1d"] = float(np.max(np.diff(near)) * 24) if len(near) > 2 else None
        ev["dist_sector_edge_d"] = float(min(tc - p["t"].min(), p["t"].max() - tc))
        qn = p["q"][np.abs(p["tq"] - tc) < 0.5]; ev["flagged_points_within_0p5d"] = int((qn != 0).sum())
        # centroid (SAP_X/Y) and background in vs out
        for key, arr in (("x", x), ("y", y), ("bkg", b)):
            o = out & np.isfinite(arr); i = inn & np.isfinite(arr)
            if o.sum() > 10 and i.sum() > 3:
                base = np.polyval(np.polyfit(t[o] - tc, arr[o], 1), t - tc); r = arr - base
                ev[f"{key}_shift"] = float(np.mean(r[i])); ev[f"{key}_sigma"] = float(np.mean(r[i]) / (np.std(r[o]) / math.sqrt(i.sum())))
        events.append(ev)
rep["events"] = events

# ---------------- 1. depth: fold, per event, chi2 ----------------
xs, ys = [], []
for ev in events:
    p = next(q for q in prods if q["sector"] == ev["sector"])
    t, f, *_ = window(p, ev["tc_pred"]); fd = detrend(t, f, ev["tc_pred"], D0)
    xs.append(t - ev["tc_pred"]); ys.append(fd)
xf, yf = np.concatenate(xs), np.concatenate(ys)
inn = np.abs(xf) < D0 / 2 * 0.6; out = np.abs(xf) > 0.75 * D0
fold_med = float(1 - np.median(yf[inn]) / np.median(yf[out]))
fold = fit_event(xf, yf, 0.0, D0)
d = np.array([e["depth"] for e in events]); de = np.array([e["depth_err"] for e in events])
w = 1 / de ** 2; mean = float(np.sum(w * d) / np.sum(w)); chi2 = float(np.sum(((d - mean) / de) ** 2))
rp_re = math.sqrt(fold["depth"]) * RSTAR * 109.2
rep["depth"] = dict(fold_median=fold_med, fold_trapezoid=fold["depth"], fold_err=fold["depth_err"], weighted_mean=mean,
                    chi2=chi2, dof=len(d) - 1, rp_earth=rp_re, rp_jup=rp_re / 11.2)
rep["fold_shape"] = fold

# ---------------- 3. O-C ----------------
ep = np.array([e["epoch"] for e in events]); tcs = np.array([e["tc"] for e in events]); tce = np.array([e["tc_err"] for e in events])
A = np.vstack([np.ones_like(ep), ep]).T; W = np.diag(1 / tce ** 2)
coef = np.linalg.solve(A.T @ W @ A, A.T @ W @ tcs); cov = np.linalg.inv(A.T @ W @ A)
oc = tcs - A @ coef
rep["ephemeris_fit"] = dict(T0=float(coef[0]), P=float(coef[1]), P_err=float(math.sqrt(cov[1, 1])), T0_err=float(math.sqrt(cov[0, 0])))
rep["oc"] = [dict(epoch=int(e), oc_min=float(o * 1440), err_min=float(s * 1440), sigma=float(o / s), vs_pipeline_min=float((t - (T00 + e * P0)) * 1440))
             for e, o, s, t in zip(ep, oc, tce, tcs)]

# ---------------- 4. jackknife ----------------
jk = []
for i in range(len(events)):
    keep = [k for k in range(len(events)) if k != i]
    xj = np.concatenate([xs[k] for k in keep]); yj = np.concatenate([ys[k] for k in keep])
    fj = fit_event(xj, yj, 0.0, D0)
    jk.append(dict(left_out_epoch=events[i]["epoch"], depth=fj["depth"], t14_h=fj["t14"] * 24))
rep["jackknife"] = jk

# ---------------- 5. aliases: box SNR at P/3, P/2, P, 2P, 3P and free-period fit ----------------
def box_stats(P, T0, dur):
    vals, missing = [], 0
    for n in range(int((alltime.min() - T0) // P) - 1, int((alltime.max() - T0) // P) + 2):
        tc = T0 + n * P
        if tc < alltime.min() - 1 or tc > alltime.max() + 1: continue
        hit = False
        for p in prods:
            t, f, *_ = window(p, tc)
            if (np.abs(t - tc) < dur / 2).sum() < 5: continue
            fd = detrend(t, f, tc, dur)
            if fd is None: continue
            i = np.abs(t - tc) < dur / 2; o = np.abs(t - tc) > 0.75 * dur
            vals.append((1 - np.mean(fd[i]), np.std(fd[o]) / math.sqrt(i.sum()), n)); hit = True
        if not hit and any(p["t"].min() - 1 < tc < p["t"].max() + 1 for p in prods): missing += 1
    if not vals: return dict(events=0)
    dd = np.array([v[0] for v in vals]); ee = np.array([v[1] for v in vals]); ww = 1 / ee ** 2
    m = float(np.sum(ww * dd) / np.sum(ww))
    return dict(events=len(vals), in_gap=missing, depth=m, snr=float(m / math.sqrt(1 / np.sum(ww))),
                chi2_const=float(np.sum(((dd - m) / ee) ** 2)), depths=[round(float(v), 4) for v in dd])
T0f, Pf = rep["ephemeris_fit"]["T0"], rep["ephemeris_fit"]["P"]
rep["aliases"] = {name: dict(period=Pf * k, **box_stats(Pf * k, T0f, D0)) for name, k in
                  (("P/3", 1 / 3), ("P/2", 1 / 2), ("P", 1), ("2P", 2), ("3P", 3))}
rep["tess_artifact_ratios"] = dict(P_over_sector=Pf / 27.4, P_over_orbit=Pf / 13.7)

# ---------------- 6. odd/even, secondary, rotation ----------------
odd = [e for e in events if e["epoch"] % 2]; even = [e for e in events if not e["epoch"] % 2]
def wmean(es):
    if not es: return None
    dd = np.array([e["depth"] for e in es]); ee = np.array([e["depth_err"] for e in es]); ww = 1 / ee ** 2
    return float(np.sum(ww * dd) / np.sum(ww)), float(math.sqrt(1 / np.sum(ww)))
o, e_ = wmean(odd), wmean(even)
rep["odd_even"] = dict(odd_epochs=[e["epoch"] for e in odd], even_epochs=[e["epoch"] for e in even], odd=o, even=e_,
                       sigma=(abs(o[0] - e_[0]) / math.hypot(o[1], e_[1])) if o and e_ else None)
rep["secondary_0p5"] = box_stats(Pf, T0f + Pf / 2, D0)
mask = np.ones(len(alltime), bool)
tt, ff = [], []
for p in prods:
    ph = ((p["t"] - T0f + Pf / 2) % Pf) - Pf / 2
    k = np.abs(ph) > D0
    tt.append(p["t"][k]); ff.append(p["sap"][k] / np.median(p["sap"][k]))
tt, ff = np.concatenate(tt), np.concatenate(ff)
freq, power = LombScargle(tt, ff).autopower(minimum_frequency=1 / 45, maximum_frequency=1 / 0.2, samples_per_peak=10)
top = np.argsort(power)[::-1][:5]
rep["rotation"] = [dict(period=float(1 / freq[i]), power=float(power[i])) for i in top]
rep["rotation_note"] = dict(P_over_2=Pf / 2)

# ---------------- plots ----------------
fig, ax = plt.subplots(1, len(events) + 1, figsize=(4 * (len(events) + 1), 3.5), sharey=True)
for k, ev in enumerate(events):
    ax[k].plot(xs[k] * 24, (ys[k] - 1) * 100, ".", ms=2); ax[k].set_title(f"S{ev['sector']} E{ev['epoch']}  d={ev['depth']*100:.1f}%")
    ax[k].set_xlabel("h")
ax[-1].plot(xf * 24, (yf - 1) * 100, ".", ms=1, color="0.5"); xx = np.linspace(-WIN, WIN, 1000)
ax[-1].plot(xx * 24, (trap(xx, fold["depth"], fold["tc"], fold["t14"], fold["ratio"]) - 1) * 100, "r-"); ax[-1].set_title("Faltung")
ax[0].set_ylabel("%"); fig.tight_layout(); fig.savefig(f"{OUT}/events.png", dpi=110)
json.dump(rep, open(f"{OUT}/report.json", "w"), indent=1, default=float)
print(json.dumps(rep, indent=1, default=float))
