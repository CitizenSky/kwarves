#!/usr/bin/env python3
"""KPCD stage 1 (Kwarves Physical Coherence Detection): joint test of weak single events of one star.

Instead of lifting every transit over a threshold on its own (single-transit search) or folding the whole
light curve on a fixed grid (BLS), KPCD asks whether several weak dips fit ONE planet:

1. Seeds: local minima of a box filter at a low threshold (many weak dips, most of them noise).
2. Period hypotheses: every pair of seeds with compatible durations gives P = dt / n, restricted to the
   period range searched (by default the HZ of the star, Kopparapu 2014 with its TIC mass).
3. Physical coherence: for each hypothesis the transit duration is not free but follows from Kepler III and
   the stellar density, D(P, b) for impact parameters b = 0..b_max; only those durations are tried.
4. Every predicted transit time inside the data is measured, including those where nothing is seen (gap
   likelihood): a transit predicted in good data that is absent pulls the joint depth down; predicted
   transits in data gaps contribute nothing. Per-transit noise includes the red-noise factor of its segment.
5. Statistic S = joint SNR of the common depth minus the excess scatter of the single depths
   (sqrt(max(0, chi2 - dof))): a dip pattern with very different depths (eclipsing binary, systematics) is
   penalised. Statistically dependent quantities (depth, SNR, shape) enter only through this one likelihood.
Stage 1b: seeds per segment; flank test (joint SNR of the windows one duration before and after every
transit is subtracted when positive: broad dips from systematics); two-transit hypotheses get a fixed
look-elsewhere penalty TWO_TRANSIT_PENALTY.

Stage 1 does not yet compare astrophysical hypotheses (binary, neighbour, activity): stage 2.
The threshold on S is calibrated per star from control light curves (compare.py), never fixed.
"""

# ---- Überblick (deutsch) ------------------------------------------------------------
# KPCD (Kwarves Physical Coherence Detection), unser eigenes experimentelles Suchverfahren.
# Frage: Passen mehrere schwache Helligkeitseinbrüche eines Sterns zu EINEM Planeten?
# Ablauf: (1) viele schwache Einbrüche sammeln (Seeds), (2) aus je zwei Einbrüchen mögliche Umlaufperioden
# bilden, (3) für jede Periode die Transitdauer aus der Sterndichte vorgeben, (4) an jeder vorhergesagten
# Transitzeit messen, auch dort, wo nichts zu sehen ist, (5) eine gemeinsame Signifikanz S bilden, mit Abzügen
# für unterschiedliche Tiefen, für breite Senken (Flankentest) und für Hypothesen aus nur zwei Transits.
# Wichtig: S ist erst mit den Kontroll-Lichtkurven des jeweiligen Sterns bewertbar (compare.py).
# --------------------------------------------------------------------------------------
from __future__ import annotations

import math
from itertools import combinations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "main"))
from single_transit_search import box_scan  # noqa: E402

AU_RSUN = 215.032
DAY_GRID = (0.06, 0.09, 0.13, 0.18, 0.25, 0.35, 0.5, 0.7)  # seed box durations in days
SEED_SNR = 3.0          # low on purpose: the joint test does the work
MAX_SEEDS = 90           # overall cap (pairs grow quadratically)
SEEDS_PER_SEGMENT = 3    # stage 1b: strongest dips of every segment, not only of the whole light curve
B_MAX = 0.9             # impact parameters tried: 0 .. B_MAX
B_STEPS = 6
MIN_COVERED = 2         # a hypothesis needs at least two predicted transits with data
MIN_FILL = 0.6          # in-transit points relative to the expected cadence count
SEGMENT_GAP_DAYS = 2.0
SEED_DURATION_RATIO = 2.0  # two seeds of one planet have durations within this factor
TWO_TRANSIT_PENALTY = 2.0  # stage 1b: two dips match by chance far more often than three (look-elsewhere)
FLANK_OFFSET = 1.0         # flank windows centred one duration before and after the transit


# ---------------------------------------------------------------- noise per segment

# [de] Teilt die Lichtkurve an Lücken von mehr als 2 Tagen in Abschnitte (meist ein TESS-Sektor oder Orbit).
def segments(t: np.ndarray) -> list[slice]:
    cuts = np.where(np.diff(t) > SEGMENT_GAP_DAYS)[0] + 1
    bounds = [0, *cuts.tolist(), len(t)]
    return [slice(a, b) for a, b in zip(bounds[:-1], bounds[1:])]


# [de] Robuste Streuung (aus dem Median der Abweichungen): unempfindlich gegen einzelne Ausreißer.
def robust_sigma(x: np.ndarray) -> float:
    return float(1.4826 * np.median(np.abs(x - np.median(x)))) if len(x) else float("nan")


# [de] Rotrauschen-Faktor β: Wie stark streuen Mittelwerte über Fenster von Transitlänge im Vergleich zu
# reinem Zufallsrauschen? β > 1 heißt, das Rauschen ist korreliert (Sternaktivität, Instrument), und Fehler
# werden entsprechend größer angesetzt.
def red_noise_factor(t: np.ndarray, f: np.ndarray, duration: float) -> float:
    """beta: scatter of means over windows of the transit duration relative to white noise (>= 1)."""
    if len(t) < 50:
        return 1.0
    edges = np.arange(t[0], t[-1] + duration, duration)
    idx = np.digitize(t, edges)
    counts = np.bincount(idx)
    sums = np.bincount(idx, f)
    ok = counts >= 5
    if ok.sum() < 5:
        return 1.0
    means = sums[ok] / counts[ok]
    white = robust_sigma(f) / math.sqrt(np.median(counts[ok]))
    return max(1.0, robust_sigma(means) / white) if white > 0 else 1.0


# [de] Sortierte, normierte Lichtkurve mit Rauschen und Taktung je Abschnitt, damit Messungen an beliebigen
# Zeitpunkten schnell gehen.
class LightCurve:
    """Sorted, normalised light curve with per-segment noise and cadence for fast window measurements."""

    def __init__(self, t: np.ndarray, f: np.ndarray):
        order = np.argsort(t)
        self.t, self.f = np.asarray(t, float)[order], np.asarray(f, float)[order] / np.nanmedian(f)
        self.segs = segments(self.t)
        self.seg_of = np.zeros(len(self.t), int)
        self.sigma, self.cadence, self.beta = [], [], {}
        for i, seg in enumerate(self.segs):
            self.seg_of[seg] = i
            self.sigma.append(robust_sigma(self.f[seg]))
            self.cadence.append(float(np.median(np.diff(self.t[seg]))) if seg.stop - seg.start > 1 else 1 / 48)

    def beta_for(self, seg: int, duration: float) -> float:
        key = (seg, round(duration, 3))
        if key not in self.beta:
            s = self.segs[seg]
            self.beta[key] = red_noise_factor(self.t[s], self.f[s], duration)
        return self.beta[key]

    # [de] Misst an einem Zeitpunkt die Tiefe eines Einbruchs: Mittel im Transitfenster gegen den Median der
    # Umgebung (±2 Transitlängen), mit Fehler inkl. Rotrauschen. None, wenn dort zu wenige Daten liegen
    # (Lücke).
    def measure(self, mid: float, duration: float) -> tuple[float, float] | None:
        """Depth (1 - in/out) and its error at one transit time, or None without enough data."""
        t = self.t
        lo, hi = np.searchsorted(t, [mid - duration / 2, mid + duration / 2])
        n_in = hi - lo
        if n_in < 3:
            return None
        seg = self.seg_of[lo]
        if n_in < MIN_FILL * duration / self.cadence[seg]:
            return None
        olo, ohi = np.searchsorted(t, [mid - 2.0 * duration, mid + 2.0 * duration])
        out = np.r_[self.f[olo:lo], self.f[hi:ohi]]
        if len(out) < n_in:
            return None
        depth = float(np.median(out) - np.mean(self.f[lo:hi]))
        error = self.sigma[seg] * self.beta_for(seg, duration) * math.sqrt(1 / n_in + 1 / len(out))
        return depth, error


# ---------------------------------------------------------------- physics

# [de] Welche Transitdauern sind bei dieser Periode physikalisch möglich? Aus Kepler III und der Sterndichte
# (Radius, Masse) für Stoßparameter b = 0 (zentral, längste Dauer) bis 0,9 (streifend, kürzer).
def durations_for(period: float, rstar: float, mstar: float) -> np.ndarray:
    """Transit durations allowed by Kepler III and the stellar density for b = 0..B_MAX (circular orbit)."""
    a_r = (mstar * (period / 365.25) ** 2) ** (1 / 3) * AU_RSUN / rstar
    b = np.linspace(0, B_MAX, B_STEPS)
    return period / math.pi * np.arcsin(np.minimum(1.0, np.sqrt(1 - b ** 2) / a_r))


# ---------------------------------------------------------------- seeds

# [de] Sucht die stärksten schwachen Einbrüche (ab SNR 3) mit dem schnellen Box-Filter der produktiven
# Einzeltransit-Suche, höchstens 3 je Abschnitt und 90 insgesamt, ohne Überlappung.
def seeds(lc: LightCurve) -> list[dict]:
    """Strongest weak dips: vectorised box filter of the production single-transit search (read-only use,
    SNR calibrated per segment from its own depth series), every duration, non-overlapping."""
    found = []
    for duration in DAY_GRID:
        for seg in lc.segs:
            if seg.stop - seg.start < 50:
                continue
            scan = box_scan(lc.t[seg], lc.f[seg], duration)
            hits = np.where(scan["snr"] >= SEED_SNR)[0]
            found.extend({"time": float(scan["center"][i]), "duration": duration, "depth": float(scan["depth"][i]),
                          "snr": float(scan["snr"][i])} for i in hits)
    found.sort(key=lambda s: -s["snr"])
    chosen: list[dict] = []
    per_segment: dict[int, int] = {}
    for s in found:
        seg = int(lc.seg_of[np.searchsorted(lc.t, s["time"]).clip(0, len(lc.t) - 1)])
        if per_segment.get(seg, 0) >= SEEDS_PER_SEGMENT:
            continue
        if all(abs(s["time"] - c["time"]) > max(s["duration"], c["duration"]) for c in chosen):
            chosen.append(s)
            per_segment[seg] = per_segment.get(seg, 0) + 1
        if len(chosen) >= MAX_SEEDS:
            break
    return chosen


# ---------------------------------------------------------------- joint test

# [de] Kern des Verfahrens für EINE Hypothese (Periode, Epoche, Dauer): misst alle vorhergesagten Transits,
# bildet die gemeinsame Tiefe (gewichtetes Mittel), deren SNR und das χ² der Einzeltiefen. Flankentest:
# Fenster direkt vor und nach jedem Transit dürfen nicht ebenfalls tiefer sein. Ergebnis S = SNR − Überschuss-
# Streuung − Flankensignal − Abschlag bei nur zwei Transits.
def joint(lc: LightCurve, period: float, epoch: float, duration: float) -> dict | None:
    t0, t1 = lc.t[0], lc.t[-1]
    n = np.arange(math.ceil((t0 - epoch) / period), math.floor((t1 - epoch) / period) + 1)
    depths, errors, mids = [], [], []
    for k in n:
        mid = epoch + k * period
        m = lc.measure(mid, duration)
        if m is not None:
            depths.append(m[0]); errors.append(m[1]); mids.append(float(mid))
    if len(depths) < MIN_COVERED:
        return None
    # flank test: a transit is confined in time (duration fixed by the stellar density); a broad dip from
    # systematics or activity also lowers the flux in the windows next to it
    flanks, flank_errors = [], []
    for mid in mids:
        for side in (-1, 1):
            m = lc.measure(mid + side * FLANK_OFFSET * duration, duration)
            if m is not None:
                flanks.append(m[0]); flank_errors.append(m[1])
    d, e = np.array(depths), np.array(errors)
    w = 1 / e ** 2
    depth = float((d * w).sum() / w.sum())
    error = float(1 / math.sqrt(w.sum()))
    chi2 = float((((d - depth) / e) ** 2).sum())
    dof = len(d) - 1
    snr = depth / error
    flank_snr = 0.0
    if flanks:
        fw = 1 / np.array(flank_errors) ** 2
        flank_snr = float((np.array(flanks) * fw).sum() / math.sqrt(fw.sum()))
    statistic = snr - math.sqrt(max(0.0, chi2 - dof)) - max(0.0, flank_snr) - (TWO_TRANSIT_PENALTY if len(d) == 2 else 0.0)
    return {"period": period, "epoch": epoch, "duration": duration, "depth": depth, "depthError": error, "snr": snr,
            "chi2": chi2, "dof": dof, "flankSnr": flank_snr, "statistic": statistic, "covered": len(d),
            "transits": [{"time": m, "depth": float(x), "error": float(y)} for m, x, y in zip(mids, d, e)]}


# [de] Komplette KPCD-Suche eines Sterns im Periodenbereich (Standard: seine HZ): bildet aus allen Seed-Paaren
# Perioden P = Abstand / n, prüft jede mit allen erlaubten Dauern und gibt die besten Hypothesen nach S
# sortiert zurück.
def search(t: np.ndarray, f: np.ndarray, rstar: float, mstar: float, period_range: tuple[float, float],
           top: int = 5) -> dict:
    """Best KPCD hypotheses in the period range: list sorted by statistic S (highest first)."""
    lc = LightCurve(t, f)
    lo, hi = period_range
    hypotheses: dict[tuple, dict] = {}
    found_seeds = seeds(lc)
    for a, b in combinations(found_seeds, 2):
        if max(a["duration"], b["duration"]) / min(a["duration"], b["duration"]) > SEED_DURATION_RATIO:
            continue
        dt = abs(a["time"] - b["time"])
        for n in range(1, int(dt / lo) + 1):
            period = dt / n
            if not lo <= period <= hi:
                continue
            epoch = min(a["time"], b["time"])
            for duration in durations_for(period, rstar, mstar):
                result = joint(lc, period, epoch, float(duration))
                if result is None:
                    continue
                key = (round(period, 1), round(epoch % period, 1))
                if key not in hypotheses or result["statistic"] > hypotheses[key]["statistic"]:
                    hypotheses[key] = result
    ranked = sorted(hypotheses.values(), key=lambda h: -h["statistic"])
    return {"seeds": len(found_seeds), "hypotheses": len(hypotheses), "best": ranked[:top],
            "statistic": ranked[0]["statistic"] if ranked else 0.0}


# ---------------------------------------------------------------- research object report

# [de] Prüft eine bekannte Periode und ihre Aliase (1/3, 1/2, 1, 2-fach) mit KPCD: Wie viele vorhergesagte
# Transits liegen in Daten, wie passen die Tiefen zusammen? So lässt sich klären, ob eine Periode stimmt.
def alias_table(lc: LightCurve, period: float, epoch: float, rstar: float, mstar: float, duration: float | None = None) -> list[dict]:
    """KPCD joint test at a known period and its aliases (1/3, 1/2, 1, 2 with both epochs)."""
    rows = []
    for factor, epochs in ((1 / 3, (epoch,)), (1 / 2, (epoch,)), (1.0, (epoch,)), (2.0, (epoch, epoch + period))):
        p = period * factor
        for e in epochs:
            options = [float(d) for d in durations_for(p, rstar, mstar)] + ([duration] if duration else [])
            results = [r for r in (joint(lc, p, e, d) for d in options) if r]
            best = max(results, key=lambda r: r["statistic"]) if results else None
            rows.append({"factor": factor, "period": p, "epoch": e, "covered": best["covered"] if best else 0,
                         "statistic": best["statistic"] if best else None, "snr": best["snr"] if best else None,
                         "depthPpm": best["depth"] * 1e6 if best else None, "chi2": best["chi2"] if best else None,
                         "dof": best["dof"] if best else None, "durationHours": best["duration"] * 24 if best else None,
                         "transits": best["transits"] if best else []})
    return rows


# [de] Kommandozeile für ein Forschungsobjekt: freie KPCD-Suche plus Alias-Tabelle der produktiven Periode,
# gespeichert als dashboard/data/hz-deep-search/kpcd_TIC_<nummer>.json für die Unterseite.
def main(argv: list[str] | None = None) -> int:
    import argparse
    import json
    import sqlite3
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from hz_deep_search import calibration as cal
    parser = argparse.ArgumentParser(description="KPCD stage 1 for one research object")
    parser.add_argument("--tic", type=int, required=True)
    parser.add_argument("--pmin", type=float, default=50.0)
    parser.add_argument("--pmax", type=float, default=700.0)
    args = parser.parse_args(argv)
    s = cal.star(args.tic)
    with sqlite3.connect(f"file:{cal.DB}?mode=ro", uri=True) as db:
        period, epoch, duration = db.execute("SELECT best_period, transit_time, duration FROM candidates_v2 WHERE TIC=?", (args.tic,)).fetchone()
    lc = LightCurve(s["time"], s["flux"])
    result = search(s["time"], s["flux"], s["rstar"], s["mstar"], (args.pmin, args.pmax), top=8)
    payload = {"tic": args.tic, "stage": 1, "periodRange": [args.pmin, args.pmax], "seeds": result["seeds"],
               "hypotheses": result["hypotheses"], "best": result["best"],
               "productionPeriod": period, "aliases": alias_table(lc, period, epoch, s["rstar"], s["mstar"], duration),
               "note": "S is not yet calibrated for this star; significance needs its control distribution (compare.py)."}
    out = Path(__file__).resolve().parents[2] / "dashboard" / "data" / "hz-deep-search" / f"kpcd_TIC_{args.tic}.json"
    out.write_text(json.dumps(payload, indent=1, default=float) + "\n")
    print(f"KPCD TIC {args.tic}: best S {result['statistic']:.2f}; production period S "
          f"{next(r['statistic'] for r in payload['aliases'] if r['factor'] == 1.0):.2f} -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
