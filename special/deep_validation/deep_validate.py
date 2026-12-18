#!/usr/bin/env python3
"""Deep validation of one transit candidate from the original TESS light curves (read only).

Checks per event and for the fold: SAP vs PDCSAP, quality flags and gaps, local depth and SNR, centroid and
background behaviour, odd/even, secondary eclipse, rotation, trapezoid shape (U/V, tF/tT), expected duration,
and a phase-scramble false-alarm test (same period, random epochs). Writes report.json and plots.
Nothing in the database, the matrix or the dashboard is changed.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.timeseries import LombScargle
from scipy.optimize import least_squares

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

TIC = int(sys.argv[1])
FITS_DIR = Path(sys.argv[2])
OUT = Path(sys.argv[3])
P, T0, DUR = float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6])   # days, BTJD, days
RSTAR, MSTAR = float(sys.argv[7]), float(sys.argv[8])
OUT.mkdir(parents=True, exist_ok=True)
WIN = 1.5          # days either side of an event
BAD_BITS = 1 | 2 | 4 | 8 | 16 | 32 | 128 | 1024 | 2048 | 4096   # SPOC quality bits treated as bad
DESAT = 32         # reaction wheel desaturation (momentum dump)


def load(path: Path) -> dict:
    with fits.open(path) as h:
        d = h[1].data
        hdr = h[0].header
        cols = d.columns.names
        get = lambda n: np.array(d[n], float) if n in cols else np.full(len(d), np.nan)
        out = {"time": get("TIME"), "pdc": get("PDCSAP_FLUX"), "pdc_err": get("PDCSAP_FLUX_ERR"), "sap": get("SAP_FLUX"),
               "bkg": get("SAP_BKG"), "c1": get("MOM_CENTR1"), "c2": get("MOM_CENTR2"), "q": np.array(d["QUALITY"], int),
               "sector": int(hdr.get("SECTOR", 0)), "crowdsap": h[1].header.get("CROWDSAP"), "flfrcsap": h[1].header.get("FLFRCSAP")}
    return out


def local_fit(t, f, mask_in, deg=2):
    """Polynomial baseline from out-of-transit points; returns normalised flux."""
    ok = ~mask_in & np.isfinite(f)
    if ok.sum() < 20:
        return None
    x = t - t.mean()
    coef = np.polyfit(x[ok], f[ok], deg)
    return f / np.polyval(coef, x)


def box_depth(t, f, center, dur):
    inn = np.abs(t - center) < dur / 2
    out = (np.abs(t - center) > dur) & (np.abs(t - center) < WIN)
    if inn.sum() < 5 or out.sum() < 20:
        return None
    sigma = np.nanstd(f[out])
    depth = 1 - np.nanmean(f[inn])
    err = sigma / math.sqrt(inn.sum())
    # red noise: scatter of binned out-of-transit means with the same number of points
    n = inn.sum()
    o = f[out]
    bins = [np.nanmean(o[i:i + n]) for i in range(0, len(o) - n, max(1, n // 2))]
    red = np.nanstd(bins) / err if len(bins) > 3 else 1.0
    err_red = err * max(1.0, red)
    return {"depth_ppm": depth * 1e6, "err_ppm": err * 1e6, "red_factor": float(max(1.0, red)), "snr": depth / err_red,
            "n_in": int(n), "n_out": int(out.sum())}


def trapezoid(t, depth, tc, tt, tf):
    tf = min(tf, tt)
    x = np.abs(t - tc)
    m = np.zeros_like(t)
    m[x <= tf / 2] = depth
    ing = (x > tf / 2) & (x < tt / 2)
    if tt > tf:
        m[ing] = depth * (tt / 2 - x[ing]) / ((tt - tf) / 2)
    return 1 - m


products = [load(p) for p in sorted(FITS_DIR.glob("*.fits"))]
report = {"tic": TIC, "period_days": P, "epoch_btjd": T0, "duration_days": DUR, "products": [], "events": []}
for pr in products:
    good = np.isfinite(pr["time"]) & np.isfinite(pr["pdc"]) & ((pr["q"] & BAD_BITS) == 0)
    report["products"].append({"sector": pr["sector"], "points": int(good.sum()), "span": [float(np.nanmin(pr["time"])), float(np.nanmax(pr["time"]))],
                               "crowdsap": pr["crowdsap"], "flfrcsap": pr["flfrcsap"]})

# --- 1-3, 5: per event ------------------------------------------------------------------------------------------
fig, axes = plt.subplots(3, 4, figsize=(16, 9))
folded = []
n_epochs = range(int((min(p["time"][np.isfinite(p["time"])].min() for p in products) - T0) // P) - 1,
                 int((max(p["time"][np.isfinite(p["time"])].max() for p in products) - T0) // P) + 2)
covered = []
for n in n_epochs:
    tc = T0 + n * P
    for pr in products:
        t = pr["time"]
        w = np.isfinite(t) & (np.abs(t - tc) < WIN)
        if w.sum() < 50:
            continue
        good = w & np.isfinite(pr["pdc"]) & ((pr["q"] & BAD_BITS) == 0)
        tt = t[good]
        inn = np.abs(tt - tc) < DUR / 2
        if inn.sum() < 5:
            covered.append({"epoch": n, "sector": pr["sector"], "status": "NO_IN_TRANSIT_DATA"})
            continue
        pdc = local_fit(tt, pr["pdc"][good], np.abs(tt - tc) < DUR)
        sap = local_fit(tt, pr["sap"][good], np.abs(tt - tc) < DUR)
        ev = {"epoch": n, "sector": pr["sector"], "center": tc, "pdc": box_depth(tt, pdc, tc, DUR) if pdc is not None else None,
              "sap": box_depth(tt, sap, tc, DUR) if sap is not None else None}
        # quality: flagged points, momentum dumps and gaps near the event
        q = pr["q"][w]
        tw = t[w]
        ev["flagged_points_in_window"] = int(((q & BAD_BITS) != 0).sum())
        dumps = tw[(q & DESAT) != 0]
        ev["momentum_dump_min_distance_h"] = float(np.min(np.abs(dumps - tc)) * 24) if len(dumps) else None
        tg = np.sort(tt)
        gaps = np.where(np.diff(tg) > 0.1)[0]
        ev["gaps_in_window"] = [[float(tg[i]), float(tg[i + 1])] for i in gaps]
        ev["in_transit_coverage"] = float(inn.sum() * np.median(np.diff(tg)) / DUR)
        # centroid and background: in vs out
        for key in ("c1", "c2", "bkg"):
            v = pr[key][good]
            o = (np.abs(tt - tc) > DUR) & np.isfinite(v)
            i = inn & np.isfinite(v)
            if o.sum() > 20 and i.sum() > 5:
                base = np.polyval(np.polyfit(tt[o] - tc, v[o], 1), tt - tc)
                r = v - base
                ev[f"{key}_shift"] = float(np.nanmean(r[i]))
                ev[f"{key}_shift_sigma"] = float(np.nanmean(r[i]) / (np.nanstd(r[o]) / math.sqrt(i.sum())))
        report["events"].append(ev)
        folded.append((tt - tc, pdc, sap, n, pr["sector"]))
        k = len(folded) - 1
        if k < 4:
            for row, (arr, lab) in enumerate([(pdc, "PDCSAP"), (sap, "SAP")]):
                ax = axes[row, k]
                ax.plot((tt - tc) * 24, (arr - 1) * 1e6, ".", ms=2, color="0.6")
                b = np.arange(-WIN, WIN, 1 / 24)
                idx = np.digitize(tt - tc, b)
                ax.plot([((tt - tc)[idx == j]).mean() * 24 for j in range(1, len(b)) if (idx == j).sum() > 3],
                        [((arr - 1)[idx == j]).mean() * 1e6 for j in range(1, len(b)) if (idx == j).sum() > 3], "k.-", ms=4)
                ax.axvspan(-DUR * 12, DUR * 12, color="orange", alpha=.15)
                ax.set_ylim(-900, 600); ax.set_title(f"S{pr['sector']} E{n} {lab}", fontsize=9)
            ax = axes[2, k]
            ax.plot((tt - tc) * 24, pr["c1"][good] - np.nanmedian(pr["c1"][good]), ".", ms=2, label="col")
            ax.plot((tt - tc) * 24, pr["c2"][good] - np.nanmedian(pr["c2"][good]), ".", ms=2, label="row")
            ax.axvspan(-DUR * 12, DUR * 12, color="orange", alpha=.15); ax.set_ylim(-0.05, 0.05); ax.set_title("centroid (px)", fontsize=9)
fig.tight_layout(); fig.savefig(OUT / "events.png", dpi=110); plt.close(fig)
report["epochs_without_in_transit_data"] = covered

# --- 3, 8: fold, trapezoid fit, U/V and duration -----------------------------------------------------------------
x = np.concatenate([f[0] for f in folded]); y = np.concatenate([f[1] for f in folded])
ok = np.isfinite(y)
x, y = x[ok], y[ok]
def resid(p):
    d, tc, tt, tf = p
    return trapezoid(x, d, tc, tt, tf * tt) - y
fit = least_squares(resid, [2e-4, 0.0, DUR, 0.7], bounds=([0, -0.2, 0.1, 0.0], [2e-3, 0.2, 1.0, 1.0]))
d, tc, tt, ratio = fit.x
J = fit.jac; cov = np.linalg.pinv(J.T @ J) * np.sum(fit.fun ** 2) / (len(y) - 4)
err = np.sqrt(np.diag(cov))
flat = least_squares(lambda p: trapezoid(x, p[0], p[1], p[2], p[2]) - y, [2e-4, 0, DUR], bounds=([0, -.2, .1], [2e-3, .2, 1.0]))
vshape = least_squares(lambda p: trapezoid(x, p[0], p[1], p[2], 0.0) - y, [2e-4, 0, DUR], bounds=([0, -.2, .1], [2e-3, .2, 1.0]))
chi = lambda r: float(np.sum(r ** 2))
rho = MSTAR / RSTAR ** 3
t_max_h = 13.0 * (P / 365.25) ** (1 / 3) * rho ** (-1 / 3)
report["shape"] = {"depth_ppm": d * 1e6, "depth_err_ppm": err[0] * 1e6, "tc_offset_h": tc * 24, "t14_h": tt * 24, "t14_err_h": err[2] * 24,
                   "tF_over_tT": ratio, "tF_over_tT_err": err[3],
                   "delta_chi2_box_minus_trapezoid": chi(flat.fun) - chi(fit.fun), "delta_chi2_V_minus_trapezoid": chi(vshape.fun) - chi(fit.fun),
                   "expected_t14_max_central_circular_h": t_max_h, "rho_star_solar": rho}
fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(x * 24, (y - 1) * 1e6, ".", ms=1.5, color="0.7")
b = np.arange(-WIN, WIN, 0.5 / 24); idx = np.digitize(x, b)
bx = [x[idx == j].mean() * 24 for j in range(1, len(b)) if (idx == j).sum() > 5]
by = [(y[idx == j].mean() - 1) * 1e6 for j in range(1, len(b)) if (idx == j).sum() > 5]
ax.plot(bx, by, "ko", ms=4, label="30-min bins")
xs = np.linspace(-WIN, WIN, 2000)
ax.plot(xs * 24, (trapezoid(xs, d, tc, tt, ratio * tt) - 1) * 1e6, "r-", label=f"trapezoid t14={tt*24:.1f} h, tF/tT={ratio:.2f}")
ax.set_ylim(-700, 400); ax.set_xlabel("hours from mid-transit"); ax.set_ylabel("ppm"); ax.legend(fontsize=8)
ax.set_title(f"TIC {TIC} fold of {len(folded)} events (PDCSAP)")
fig.tight_layout(); fig.savefig(OUT / "fold.png", dpi=120); plt.close(fig)

# --- 6: odd/even and secondary eclipse ----------------------------------------------------------------------------
def depth_of(sel):
    if not sel:
        return None
    xx = np.concatenate([folded[i][0] for i in sel]); yy = np.concatenate([folded[i][1] for i in sel])
    k = np.isfinite(yy)
    return box_depth(xx[k], yy[k], 0.0, DUR)
odd = [i for i, f in enumerate(folded) if f[3] % 2]
even = [i for i, f in enumerate(folded) if not f[3] % 2]
do, de = depth_of(odd), depth_of(even)
report["odd_even"] = {"odd_epochs": [folded[i][3] for i in odd], "even_epochs": [folded[i][3] for i in even], "odd": do, "even": de,
                      "difference_sigma": (abs(do["depth_ppm"] - de["depth_ppm"]) / math.hypot(do["err_ppm"] * do["red_factor"], de["err_ppm"] * de["red_factor"]))
                      if do and de else None}
sec = []
for n in n_epochs:
    tc = T0 + (n + 0.5) * P
    for pr in products:
        t = pr["time"]; good = np.isfinite(t) & np.isfinite(pr["pdc"]) & ((pr["q"] & BAD_BITS) == 0) & (np.abs(t - tc) < WIN)
        if good.sum() < 50 or (np.abs(t[good] - tc) < DUR / 2).sum() < 5:
            continue
        f = local_fit(t[good], pr["pdc"][good], np.abs(t[good] - tc) < DUR)
        r = box_depth(t[good], f, tc, DUR) if f is not None else None
        if r:
            sec.append({"epoch": n + 0.5, "sector": pr["sector"], **r})
report["secondary_phase_0_5"] = sec

# --- 4: rotation / activity ---------------------------------------------------------------------------------------
rot = []
for pr in products:
    good = np.isfinite(pr["time"]) & np.isfinite(pr["sap"]) & ((pr["q"] & BAD_BITS) == 0)
    if good.sum() < 200:
        continue
    for key in ("pdc", "sap"):
        t, f = pr["time"][good], pr[key][good] / np.nanmedian(pr[key][good])
        freq, power = LombScargle(t, f).autopower(minimum_frequency=1 / 13, maximum_frequency=1 / 0.2, samples_per_peak=10)
        i = int(np.argmax(power))
        rot.append({"sector": pr["sector"], "flux": key, "period_d": float(1 / freq[i]), "power": float(power[i]),
                    "p2p_ppm": float((np.nanpercentile(f, 95) - np.nanpercentile(f, 5)) * 1e6), "rms_ppm": float(np.nanstd(f) * 1e6)})
report["rotation"] = rot

# --- false-alarm: same period, random epochs (phase scramble) ----------------------------------------------------
rng = np.random.default_rng(42)
def combined_snr(t0):
    vals = []
    for n in n_epochs:
        tc = t0 + n * P
        for pr in products:
            t = pr["time"]; good = np.isfinite(t) & np.isfinite(pr["pdc"]) & ((pr["q"] & BAD_BITS) == 0) & (np.abs(t - tc) < WIN)
            if good.sum() < 50 or (np.abs(t[good] - tc) < DUR / 2).sum() < 5:
                continue
            f = local_fit(t[good], pr["pdc"][good], np.abs(t[good] - tc) < DUR)
            r = box_depth(t[good], f, tc, DUR) if f is not None else None
            if r:
                vals.append((r["depth_ppm"], r["err_ppm"] * r["red_factor"]))
    if len(vals) < 2:
        return None, 0
    w = np.array([1 / e ** 2 for _, e in vals]); dd = np.array([v for v, _ in vals])
    return float(np.sum(w * dd) / np.sum(w) / math.sqrt(1 / np.sum(w))), len(vals)
real, nreal = combined_snr(T0)
trials = []
for _ in range(400):
    s, n = combined_snr(T0 + rng.uniform(DUR * 2, P - DUR * 2))
    if s is not None and n >= 2:
        trials.append(s)
trials = np.array(trials)
report["phase_scramble"] = {"real_snr": real, "real_events": nreal, "trials": int(len(trials)),
                            "fraction_trials_ge_real": float(np.mean(trials >= real)) if len(trials) else None,
                            "trial_snr_p95": float(np.percentile(trials, 95)) if len(trials) else None,
                            "trial_snr_max": float(trials.max()) if len(trials) else None}
fig, ax = plt.subplots(figsize=(6, 3.5))
ax.hist(trials, bins=40, color="0.6"); ax.axvline(real, color="r", label=f"real SNR {real:.1f}")
ax.set_xlabel("combined SNR at random epochs (same P, same duration)"); ax.legend(); fig.tight_layout(); fig.savefig(OUT / "phase_scramble.png", dpi=110); plt.close(fig)

(OUT / "report.json").write_text(json.dumps(report, indent=1, default=float))
print(json.dumps({k: report[k] for k in ("shape", "odd_even", "phase_scramble")}, indent=1, default=float))
