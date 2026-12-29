#!/usr/bin/env python3
"""Eclipsing-binary morphology check (validation slot "morphology", 10 points of the assessment).

Confirmed on the benchmark before use (special/benchmark/README.md, "Morphologie-Prüfung", 2026-12-29): with it the
full evidence score separates planets from false alarms better (AUC 0.84 -> 0.90 on test + confirmation), 1 of 49
planets and 7 of 14 eclipsing binaries fail. Thresholds are physical and were fixed before that run.

Features on the phase-folded light curve of the native products (reassess_v3.load_product, one per sector):
  f_dur     measured transit duration (trapezoid fit) / longest central duration of a planet around this star
  t23_t14   flat-bottom duration / total duration; near 0 = V-shaped (grazing eclipse)
  k         sqrt(depth), about the radius ratio
  secondary largest diagnostic SNR of the secondary search of photometry_v3

  FAILED  f_dur > 1.5, or k > 0.3, or secondary SNR >= 7, or (t23_t14 < 0.2 and k > 0.1 and signal SNR >= 10)
  PASS    f_dur <= 1.2 and k <= 0.2 and secondary SNR < 3 and (signal SNR < 10 or t23_t14 >= 0.3)
  else NOT_VALIDATED (no points, no evidence against a planet)

The shape fit is measured once per transit hypothesis (validation_checks.measure, stored with MORPHOLOGY_VERSION);
the rule is applied when the assessment is built, with the current secondary search and signal SNR.
"""
from __future__ import annotations

import math

import numpy as np

MORPHOLOGY_VERSION = 1

G = 6.674e-11
RSUN = 6.957e8
MSUN = 1.989e30
DAY = 86400.0


def t14_max_central(period: float, rstar: float, mstar: float, k: float = 0.0) -> float | None:
    """Longest transit duration (days) of a planet on a circular orbit at inclination 90 deg."""
    if not (period and rstar and mstar) or period <= 0 or rstar <= 0 or mstar <= 0:
        return None
    a_rs = (G * mstar * MSUN * (period * DAY) ** 2 / (4 * math.pi ** 2)) ** (1 / 3) / (rstar * RSUN)
    if a_rs <= 1 + k:
        return None
    return period / math.pi * math.asin(min(1.0, (1 + k) / a_rs))


def trapezoid(x: np.ndarray, depth: float, t14: float, ratio: float, dx: float) -> np.ndarray:
    """Flux of a symmetric trapezoid: total duration t14, flat bottom ratio * t14, centred at dx."""
    t23 = ratio * t14
    y = np.ones_like(x)
    ax = np.abs(x - dx)
    bottom = ax <= t23 / 2
    slope = (ax > t23 / 2) & (ax < t14 / 2)
    y[bottom] = 1 - depth
    edge = max((t14 - t23) / 2, 1e-9)
    y[slope] = 1 - depth * (t14 / 2 - ax[slope]) / edge
    return y


def fit_shape(products: list[dict], period: float, epoch: float, duration: float) -> dict | None:
    from scipy.optimize import least_squares
    t = np.concatenate([p["time"] for p in products]); f = np.concatenate([p["flux"] for p in products])
    x = ((t - epoch + period / 2) % period) - period / 2
    window = min(max(3 * duration, 0.25), period / 4)
    m = np.abs(x) < window
    if m.sum() < 50:
        return None
    x, f = x[m], f[m]
    out = np.abs(x) > 0.75 * duration
    if out.sum() > 20:
        f = f / np.median(f[out])
    nbin = 120
    edges = np.linspace(-window, window, nbin + 1)
    idx = np.digitize(x, edges) - 1
    xb, fb, eb = [], [], []
    for i in range(nbin):
        s = f[idx == i]
        if len(s) >= 3:
            xb.append((edges[i] + edges[i + 1]) / 2); fb.append(np.median(s))
            eb.append(1.4826 * np.median(np.abs(s - np.median(s))) / math.sqrt(len(s)) + 1e-6)
    xb, fb, eb = map(np.array, (xb, fb, eb))
    if len(xb) < 20:
        return None
    depth0 = max(1e-5, 1 - np.min(fb))
    best = None
    for ratio0 in (0.1, 0.5, 0.85):
        r = least_squares(lambda q: (trapezoid(xb, *q) - fb) / eb, [depth0, duration, ratio0, 0.0],
                          bounds=([0, 0.2 * duration, 0, -duration / 2], [0.9, min(4 * duration, 2 * window), 1, duration / 2]))
        if best is None or r.cost < best.cost:
            best = r
    depth, t14, ratio, dx = best.x
    return dict(depth=float(depth), t14=float(t14), t23_t14=float(ratio), dx=float(dx), bins=int(len(xb)))


def check(products: list[dict], metrics: dict, star: dict) -> dict:
    """Benchmark form: fit and classify in one step."""
    search = metrics["search"]
    return classify(fit_shape(products, search["period"], search["epoch"], search["duration"]), metrics, star)


def classify(shape: dict | None, metrics: dict, star: dict) -> dict:
    search = metrics["search"]
    secondary = max((float(r["snr"]) for r in metrics.get("secondary_search", []) if r.get("snr") is not None), default=0.0)
    snr = float(metrics.get("diagnostic_snr") or 0)
    if shape is None:
        return dict(status="NOT_VALIDATED", reason="no shape fit", secondarySnr=secondary)
    k = math.sqrt(max(shape["depth"], 0))
    tmax = t14_max_central(search["period"], star.get("rstar"), star.get("mstar"), k)
    f_dur = shape["t14"] / tmax if tmax else None
    feats = dict(f_dur=None if f_dur is None else round(f_dur, 3), t23_t14=round(shape["t23_t14"], 3), k=round(k, 4),
                 secondarySnr=round(secondary, 2), signalSnr=round(snr, 1), t14Days=round(shape["t14"], 4),
                 t14MaxDays=None if tmax is None else round(tmax, 4))
    failed = []
    if f_dur is not None and f_dur > 1.5: failed.append("DURATION_TOO_LONG_FOR_STAR")
    if k > 0.3: failed.append("TOO_DEEP_FOR_PLANET")
    if secondary >= 7: failed.append("SECONDARY_ECLIPSE")
    if shape["t23_t14"] < 0.2 and k > 0.1 and snr >= 10: failed.append("V_SHAPED")
    if failed:
        return dict(status="FAILED", reasons=failed, **feats)
    passed = (f_dur is not None and f_dur <= 1.2 and k <= 0.2 and secondary < 3
              and (snr < 10 or shape["t23_t14"] >= 0.3))
    return dict(status="PASS" if passed else "NOT_VALIDATED", **feats)
