#!/usr/bin/env python3
"""Hypothesis comparison for one transit signal: planet, eclipsing binary, stellar activity, instrumental artefact.

  python compare.py TIC PERIOD T0 T14 [--out DIR] [--half-width DAYS]

Runs in the conda environment "vetting" (batman, scipy). Read only: nothing in the database, matrix, score or
dashboard is changed. No hypothesis is a confirmation; with too little data the result is "unentschieden".

Same data, same likelihood for every hypothesis:
  * points: windows around every predicted transit AND around phase 0.5 (secondary eclipse), from data.py (all local
    light curves, one product per sector, production gap rule);
  * errors: per window the robust scatter of the out-of-transit residuals of a quadratic baseline, inflated by the
    red-noise factor beta (binned scatter / expected white scatter, 1 h bins), fixed before any model is fitted;
  * every model multiplies a per-window quadratic baseline (fitted linearly) with its own shape, so the Gaussian
    likelihoods are directly comparable: chi2 = sum(((f - model) / err)^2), BIC = chi2 + k ln n, AICc = chi2 + 2k +
    2k(k+1)/(n-k-1).

Hypotheses:
  H0  no signal (baseline only, reference)
  H1  planet: batman transit, circular orbit, a/R* fixed by the stellar density, quadratic limb darkening
  H1f planet with free density (a diluted signal of another, larger star fits here, the implied density is reported)
  H2  eclipsing binary: separate odd/even depths, free duration, a secondary eclipse at phase 0.5 with free depth
  H3  stellar activity: no transit, a smooth quintic variation per window instead of the quadratic baseline
  H4  instrumental: no transit, a step and an exponential ramp at every data gap inside a window (one shared tau)
ΔBIC >= 10 strong, 6-10 positive, < 6 inconclusive (relative to the next best hypothesis).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

import numpy as np
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import data as D  # noqa: E402

G = 6.674e-11; RSUN = 6.957e8; MSUN = 1.989e30; DAY = 86400.0
LIMB = (0.45, 0.25)        # quadratic limb darkening, TESS band, cool K/M dwarf (approximate; same for all models)


def load_star(tic: int) -> dict:
    import pandas as pd
    t = pd.read_csv(os.path.join(D.REPO, "survey/data/targets.csv.gz"))
    r = t[t.tic == tic]
    if r.empty:
        raise SystemExit(f"TIC {tic} not in survey/data/targets.csv.gz")
    r = r.iloc[0]
    return dict(teff=float(r.teff), rstar=float(r.rstar), mstar=float(r.mstar))


def a_over_r(period: float, rstar: float, mstar: float) -> float:
    a = (G * mstar * MSUN * (period * DAY) ** 2 / (4 * math.pi ** 2)) ** (1 / 3)
    return a / (rstar * RSUN)


def t14(period, ars, b, rp):
    """Total transit duration (days) of a circular orbit."""
    x = ((1 + rp) ** 2 - b ** 2)
    if x <= 0 or ars <= b:
        return 0.0
    return period / math.pi * math.asin(min(1.0, math.sqrt(x) / math.sqrt(ars ** 2 - b ** 2)))


class Data:
    """Concatenated windows with fixed errors; kind 0 = primary, 1 = secondary window."""

    def __init__(self, wins: list, kinds: list, dur: float):
        self.wins, self.kinds = wins, kinds
        self.t = np.concatenate([w.t for w in wins]); self.f = np.concatenate([w.f / np.median(w.f) for w in wins])
        self.win = np.concatenate([np.full(len(w.t), i) for i, w in enumerate(wins)])
        self.err = np.empty_like(self.f); self.beta = []
        for i, w in enumerate(wins):
            m = self.win == i
            x = self.t[m] - w.tc
            out = np.abs(x) > max(0.75 * dur, 0.3)
            if out.sum() < 20:
                out = np.ones(m.sum(), bool)
            c = np.polyfit(x[out], self.f[m][out], 2)
            res = self.f[m][out] - np.polyval(c, x[out])
            sig = 1.4826 * np.median(np.abs(res - np.median(res)))
            cad = np.median(np.diff(self.t[m])) if m.sum() > 1 else 0.02
            nbin = max(2, int(round((1 / 24) / cad)))
            binned = [res[k:k + nbin].mean() for k in range(0, len(res) - nbin, nbin)]
            beta = max(1.0, float(np.std(binned) / (sig / math.sqrt(nbin)))) if len(binned) > 5 and sig > 0 else 1.0
            self.err[m] = sig * beta; self.beta.append(round(beta, 2))
        self.n = len(self.t)


def baseline_fit(d: Data, shape: np.ndarray, degree: int = 2, extra: list | None = None) -> tuple[np.ndarray, int]:
    """Per window: f = (poly_degree(x) [+ extra columns]) * shape, solved by weighted least squares; returns model
    and the number of linear parameters."""
    model = np.empty_like(d.f); k = 0
    for i, w in enumerate(d.wins):
        m = d.win == i
        x = (d.t[m] - w.tc) / 2.0
        cols = [x ** p for p in range(degree + 1)]
        if extra is not None:
            cols += [c[m] for c in extra[i]]
        A = np.vstack(cols).T * shape[m][:, None]
        wgt = 1 / d.err[m]
        coef, *_ = np.linalg.lstsq(A * wgt[:, None], d.f[m] * wgt, rcond=None)
        model[m] = A @ coef; k += A.shape[1]
    return model, k


class Transit:
    """batman light curves per window, re-used for every parameter set (exposure time from the cadence)."""

    def __init__(self, d: Data, period: float):
        import batman
        self.period, self.models, self.params = period, [], []
        for i, w in enumerate(d.wins):
            p = batman.TransitParams()
            p.t0, p.per, p.rp, p.a, p.inc, p.ecc, p.w, p.u, p.limb_dark = w.tc, period, 0.1, 30.0, 89.0, 0.0, 90.0, list(LIMB), "quadratic"
            cad = float(np.median(np.diff(w.t))) if len(w.t) > 1 else 0.0014
            ss = max(1, int(round(cad / 0.0014)))       # supersample to ~2 min
            self.models.append(batman.TransitModel(p, w.t, supersample_factor=ss, exp_time=cad))
            self.params.append(p)

    def shape(self, d: Data, rps: list, ars: float, b: float, dt: float, which: list) -> np.ndarray:
        out = np.ones(d.n)
        inc = math.degrees(math.acos(min(1.0, b / ars)))
        for i, (mdl, p) in enumerate(zip(self.models, self.params)):
            rp = rps[i]
            if rp is None:
                continue
            p.rp, p.a, p.inc, p.t0 = rp, ars, inc, d.wins[i].tc + dt
            out[d.win == i] = mdl.light_curve(p)
        return out


def scores(d: Data, model: np.ndarray, k: int) -> dict:
    chi2 = float(np.sum(((d.f - model) / d.err) ** 2))
    aicc = chi2 + 2 * k + (2 * k * (k + 1) / (d.n - k - 1) if d.n - k - 1 > 0 else np.inf)
    return dict(chi2=round(chi2, 2), k=int(k), n=int(d.n), bic=round(chi2 + k * math.log(d.n), 2), aicc=round(aicc, 2))


def fit_planet(d, tr, ars_star, free_density, starts):
    prim = [i for i, kd in enumerate(d.kinds) if kd == 0]

    def model(theta):
        dt, rp, b = theta[:3]
        ars = math.exp(theta[3]) if free_density else ars_star
        rps = [rp if i in prim else None for i in range(len(d.wins))]
        m, k = baseline_fit(d, tr.shape(d, rps, ars, b, dt, prim))
        return m, k

    best = None
    for x0 in starts:
        lo = [-0.3, 0.005, 0.0] + ([math.log(1.5)] if free_density else [])
        hi = [0.3, 0.6, 1.2] + ([math.log(500.0)] if free_density else [])
        x0 = np.clip(x0, np.array(lo) + 1e-6, np.array(hi) - 1e-6)
        r = least_squares(lambda th: (d.f - model(th)[0]) / d.err, x0, bounds=(lo, hi), x_scale="jac", max_nfev=400)
        if best is None or r.cost < best.cost:
            best = r
    m, k = model(best.x)
    at_bound = bool(np.any(np.isclose(best.x, lo, atol=1e-3) | np.isclose(best.x, hi, atol=1e-3)))
    nonlin = 4 if free_density else 3
    dt, rp, b = best.x[:3]; ars = math.exp(best.x[3]) if free_density else ars_star
    return m, k + nonlin, dict(dt_days=round(dt, 4), rp_rs=round(rp, 4), b=round(b, 3), a_rs=round(ars, 2),
                               t14_hours=round(24 * t14(tr.period, ars, b, rp), 2), at_bound=at_bound)


def fit_binary(d, tr, ars_star, starts):
    prim = [i for i, kd in enumerate(d.kinds) if kd == 0]
    sec = [i for i, kd in enumerate(d.kinds) if kd == 1]
    parity = {i: d.wins[i].epoch % 2 for i in prim}

    def model(theta):
        dt, rpo, rpe, b, lars, d2 = theta
        ars = math.exp(lars)
        rps = [(rpo if parity[i] else rpe) if i in prim else None for i in range(len(d.wins))]
        s = tr.shape(d, rps, ars, b, dt, prim)
        if sec and d2 > 0:   # secondary: the primary shape (even depth) scaled to depth d2, centred at phase 0.5
            unit = tr.shape(d, [rpe if i in sec else None for i in range(len(d.wins))], ars, b, dt, sec)
            dep = max(1e-9, 1 - unit.min())
            s = s * (1 - d2 * (1 - unit) / dep)
        return baseline_fit(d, s)

    best = None
    lo = [-0.3, 0.005, 0.005, 0.0, math.log(1.5), 0.0]; hi = [0.3, 0.9, 0.9, 1.5, math.log(500.0), 0.5]
    for x0 in starts:
        x0 = np.clip(x0, np.array(lo) + 1e-6, np.array(hi) - 1e-6)
        r = least_squares(lambda th: (d.f - model(th)[0]) / d.err, x0, bounds=(lo, hi), x_scale="jac", max_nfev=500)
        if best is None or r.cost < best.cost:
            best = r
    m, k = model(best.x)
    at_bound = bool(np.any(np.isclose(best.x[1:5], np.array(lo[1:5]), atol=1e-3) | np.isclose(best.x[1:5], np.array(hi[1:5]), atol=1e-3)))
    dt, rpo, rpe, b, lars, d2 = best.x
    return m, k + 6, dict(dt_days=round(dt, 4), rp_odd=round(rpo, 4), rp_even=round(rpe, 4), b=round(b, 3),
                          a_rs=round(math.exp(lars), 2), secondary_depth_ppm=round(d2 * 1e6, 1),
                          t14_hours=round(24 * t14(tr.period, math.exp(lars), b, max(rpo, rpe)), 2), at_bound=at_bound)


def fit_activity(d):
    return baseline_fit(d, np.ones(d.n), degree=5)


def fit_instrumental(d):
    edges = [[e for pair in w.gap_edges for e in pair] for w in d.wins]

    def extra_cols(tau):
        out = []
        for i, w in enumerate(d.wins):
            cols = []
            for e in edges[i]:
                step = (d.t > e).astype(float)
                ramp = np.where(d.t > e, np.exp(-np.clip(d.t - e, 0, None) / tau), 0.0)
                cols += [step, ramp]
            out.append(cols)
        return out

    best = None
    for tau in (0.05, 0.1, 0.2, 0.4, 0.8, 1.6):
        m, k = baseline_fit(d, np.ones(d.n), extra=extra_cols(tau))
        c = float(np.sum(((d.f - m) / d.err) ** 2))
        if best is None or c < best[0]:
            best = (c, m, k, tau)
    return best[1], best[2] + (1 if any(edges) else 0), dict(tau_days=best[3], gap_edges=sum(len(e) for e in edges))


def plot(d: Data, curves: dict, report: dict, path: str) -> None:
    """Every window: data binned to 30 min, and the models H1, H2, H4 (each divided by nothing: full model)."""
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    n = len(d.wins); cols = 4; rows = math.ceil(n / cols)
    fig, axes = plt.subplots(rows, cols, figsize=(4.2 * cols, 3.2 * rows), squeeze=False)
    style = {"H1": ("#1f77b4", "H1 Planet"), "H2": ("#d62728", "H2 Doppelstern"), "H4": ("#2ca02c", "H4 Artefakt"), "H3": ("#9467bd", "H3 Aktivität")}
    for i, w in enumerate(d.wins):
        ax = axes[i // cols][i % cols]; m = d.win == i; x = (d.t[m] - w.tc) * 24
        ax.plot(x, d.f[m], ".", ms=1.5, color="#bbbbbb", zorder=1)
        edges = np.arange(x.min(), x.max() + 0.5, 0.5)
        idx = np.digitize(x, edges); xb = [x[idx == j].mean() for j in np.unique(idx)]; yb = [d.f[m][idx == j].mean() for j in np.unique(idx)]
        ax.plot(xb, yb, "o", ms=2.5, color="#333333", zorder=2)
        for h, (c, lab) in style.items():
            ax.plot(x, curves[h][m], "-", lw=1.1, color=c, label=lab, zorder=3)
        for pair in w.gap_edges:
            for e in pair:
                ax.axvline((e - w.tc) * 24, color="#ff9900", lw=0.8, ls=":")
        ax.set_title(f"{'Transit' if d.kinds[i] == 0 else 'Phase 0,5'} E{w.epoch} · S{w.sector}", fontsize=9)
        ax.set_xlabel("Stunden zur erwarteten Mitte", fontsize=8); ax.tick_params(labelsize=7)
    for j in range(n, rows * cols):
        axes[j // cols][j % cols].axis("off")
    axes[0][0].legend(fontsize=7, loc="lower left")
    v = report["verdict"]
    fig.suptitle(f"TIC {report['tic']} · P = {report['period']} d · bestes Modell {v['best']} (ΔBIC {v['delta_bic']} zu {v['second']}, {v['strength']}) · orange: Datenlücken", fontsize=10)
    fig.tight_layout(); fig.savefig(path, dpi=110); plt.close(fig)


def window_shares(d: Data, curves: dict, best: str) -> list:
    """Share of each window in the chi2 improvement H0 -> best model (which events carry the decision)."""
    gain = []
    for i in range(len(d.wins)):
        m = d.win == i
        c0 = float(np.sum(((d.f[m] - curves["H0"][m]) / d.err[m]) ** 2))
        c1 = float(np.sum(((d.f[m] - curves[best][m]) / d.err[m]) ** 2))
        gain.append(c0 - c1)
    total = sum(g for g in gain if g > 0) or 1.0
    return [round(max(g, 0) / total, 3) for g in gain]


DENSITY_RATIO_RANGE = (0.2, 5.0)   # fitted / catalogue stellar density for a planet-consistent transit
MAX_PLANET_RADIUS_EARTH = 22.0      # same limit as the survey veto TOO_LARGE_FOR_PLANET
REARTH_PER_RSUN = 109.1


def planet_consistency(params: dict, rstar: float) -> list:
    """Physical checks of the transit fits: a transit that only fits with an impossible stellar density or a
    radius above the planet limit is not planet-consistent (typical of eclipsing binaries, blends or a wrong
    period). Returns the failed checks."""
    out = []
    h1f = params.get("H1f", {})
    ratio = h1f.get("implied_density_ratio")
    if ratio is not None and not DENSITY_RATIO_RANGE[0] <= ratio <= DENSITY_RATIO_RANGE[1]:
        out.append("STELLAR_DENSITY_MISMATCH")
    rp = max(params.get("H1", {}).get("rp_rs", 0), h1f.get("rp_rs", 0))
    if rstar and rp * rstar * REARTH_PER_RSUN > MAX_PLANET_RADIUS_EARTH:
        out.append("TOO_LARGE_FOR_PLANET")
    return out


def verdict(table: dict, params: dict, shares: list, kinds: list, rstar: float = 0.0) -> dict:
    order = sorted(((k, v["bic"]) for k, v in table.items() if k != "H0"), key=lambda x: x[1])
    (best, bic1), (second, bic2) = order[0], order[1]
    gap = bic2 - bic1
    strength = "stark" if gap >= 10 else "positiv" if gap >= 6 else "unentschieden"
    caveats = []
    if params.get(best, {}).get("at_bound"):
        caveats.append("FIT_AT_PARAMETER_BOUND")
    top = max(shares) if shares else 0
    if top > 0.5:
        caveats.append("CARRIED_BY_ONE_WINDOW")
    # a primary window "supports" the fit when it carries at least half of an equal share (0.1 for 5 windows,
    # 0.017 for 30); a fixed 0.1 could never be reached by short-period signals with many windows
    n_prim = max(1, sum(1 for k in kinds if k == 0))
    primary_with_gain = sum(1 for s, k in zip(shares, kinds) if k == 0 and s >= 0.5 / n_prim)
    if primary_with_gain < 2:
        caveats.append("FEWER_THAN_TWO_SUPPORTING_EVENTS")
    physics = planet_consistency(params, rstar)
    if best in ("H1", "H1f") and physics:
        caveats += physics          # the preferred "transit" is not a planet-consistent transit
    if caveats:
        strength = "unentschieden"
    return dict(best=best, second=second, delta_bic=round(gap, 2), strength=strength, caveats=caveats,
                planet_consistent=not physics, physics_checks_failed=physics,
                delta_bic_to_h0=round(table["H0"]["bic"] - bic1, 2), window_share_of_improvement=shares)


MAX_WINDOWS = 30


def thin(wins: list) -> list:
    if len(wins) <= MAX_WINDOWS:
        return wins
    idx = np.unique(np.linspace(0, len(wins) - 1, MAX_WINDOWS).round().astype(int))
    return [wins[i] for i in idx]


def run(tic: int, period: float, t0: float, dur: float, out_dir: str, half_width: float | None) -> dict:
    star = load_star(tic)
    products = D.load_products(tic)
    # windows at most a quarter period wide, so primary and secondary windows never overlap; at most MAX_WINDOWS
    # of each kind, spread evenly over the data (a 0.5-d binary would otherwise give thousands)
    hw = half_width or min(max(2.0, 3 * dur), period / 4)
    prim = thin(D.windows(products, period, t0, dur, half_width=hw))
    sec = thin(D.windows(products, period, t0 + period / 2, dur, half_width=hw))
    if not prim:
        raise SystemExit("no transit window with data")
    d = Data(prim + sec, [0] * len(prim) + [1] * len(sec), dur)
    ars_star = a_over_r(period, star["rstar"], star["mstar"])
    tr = Transit(d, period)
    depth0 = max(1e-4, 1 - np.median(d.f[(d.win < len(prim)) & (np.abs(d.t - np.repeat([w.tc for w in d.wins], [len(w.t) for w in d.wins])) < dur / 2)]))
    rp0 = min(0.5, math.sqrt(depth0))
    table, params, curves = {}, {}, {}
    m, k = baseline_fit(d, np.ones(d.n)); table["H0"] = scores(d, m, k); curves["H0"] = m
    m, k, p = fit_planet(d, tr, ars_star, False, [[0, rp0, b] for b in (0.1, 0.5, 0.85)]); table["H1"] = scores(d, m, k); params["H1"] = p; curves["H1"] = m
    m, k, p = fit_planet(d, tr, ars_star, True, [[0, rp0, b, math.log(a)] for b in (0.2, 0.7) for a in (ars_star, ars_star / 4)])
    table["H1f"] = scores(d, m, k); params["H1f"] = p; curves["H1f"] = m
    params["H1f"]["implied_density_ratio"] = round((p["a_rs"] / ars_star) ** 3, 3)   # rho_fit / rho_star
    m, k, p = fit_binary(d, tr, ars_star, [[0, rp0, rp0, b, math.log(a), 0.0] for b in (0.3, 0.9) for a in (ars_star, ars_star / 4)])
    table["H2"] = scores(d, m, k); params["H2"] = p; curves["H2"] = m
    m, k = fit_activity(d); table["H3"] = scores(d, m, k); curves["H3"] = m
    m, k, p = fit_instrumental(d); table["H4"] = scores(d, m, k); params["H4"] = p; curves["H4"] = m
    for h in table:
        table[h]["delta_bic"] = round(table[h]["bic"] - min(v["bic"] for v in table.values()), 2)
    tmax = 24 * t14(period, ars_star, 0.0, rp0)
    best_h = min((h for h in table if h != "H0"), key=lambda h: table[h]["bic"])
    shares = window_shares(d, curves, best_h)
    report = dict(tic=tic, period=period, t0=t0, t14_guess_hours=round(24 * dur, 2), star=star,
                  a_rs_from_density=round(ars_star, 2), t14_max_central_hours=round(tmax, 2),
                  windows=[dict(epoch=w.epoch, sector=w.sector, provider=w.provider, kind="primary" if k == 0 else "secondary",
                                points=len(w.t), at_gap=w.at_gap, red_noise_beta=d.beta[i])
                           for i, (w, k) in enumerate(zip(d.wins, d.kinds))],
                  hypotheses=table, parameters=params,
                  note="Statistischer Modellvergleich auf gleicher Datengrundlage; keine Bestätigung. H1f mit Dichteverhältnis "
                       "weit unter 1 spricht für ein verdünntes Signal eines größeren Sterns (Blend), nicht für einen Planeten am Ziel.")
    report["verdict"] = verdict(table, params, shares, d.kinds, star["rstar"])
    os.makedirs(out_dir, exist_ok=True)
    json.dump(report, open(os.path.join(out_dir, "hypotheses.json"), "w"), indent=1, ensure_ascii=False)
    plot(d, curves, report, os.path.join(out_dir, "hypotheses.png"))
    return report


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("tic", type=int); ap.add_argument("period", type=float); ap.add_argument("t0", type=float)
    ap.add_argument("t14", type=float, help="transit duration guess in days")
    ap.add_argument("--out"); ap.add_argument("--half-width", type=float)
    a = ap.parse_args()
    out = a.out or os.path.join(HERE, "results", f"TIC_{a.tic}")
    r = run(a.tic, a.period, a.t0, a.t14, out, a.half_width)
    print(json.dumps({k: r[k] for k in ("hypotheses", "verdict", "parameters", "a_rs_from_density", "t14_max_central_hours")}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
