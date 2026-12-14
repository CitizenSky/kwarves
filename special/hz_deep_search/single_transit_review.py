#!/usr/bin/env python3
"""Single-transit review of all active HZ candidates (after Venner et al. 2026, ApJL, arXiv:2601.19870).

Independent, experimental analysis layer: production scores, classes and searches stay unchanged; results go to
dashboard/data/hz-deep-search/single_transit_review.json only.

Per star:
1. Noise: TIC CDPP (1 h, median over sectors, main/publish_photometry_noise.py) and the red-noise factor beta of
   every segment at the transit duration (kpcd.LightCurve).
2. Physical durations: transit durations a planet on an HZ orbit of this star can have (Kepler III, stellar
   density, impact parameter 0..0.9, periods from the optimistic inner to the conservative outer HZ edge).
3. Matched filter over time with those durations (box filter of the production search, used read-only), then an
   independent local measurement of each event with beta (red-noise SNR) and a flank test.
4. Star-specific false-alarm level: the highest red-noise SNR of the same search on control light curves without
   transits (time-shifted segments, junction cut out as a data gap).
5. Period of a single event as a distribution, never a value: Monte Carlo over b (uniform 0..0.9), stellar mass
   and radius (TIC 1-sigma), e = 0 as in Venner et al.; samples that would put another transit into covered data
   are rejected (window constraint). Reported: 16/50/84 % and the surviving fraction.
6. Detection limit: smallest planet radius whose single HZ transit would reach SNR 7 with this star's noise.

Classes: PERIODIC_CANDIDATE, SINGLE_TRANSIT_CANDIDATE, LONG_PERIOD_HINT, INSUFFICIENT_DATA, NO_SIGNAL.
No confirmation and no point period from a single event (Venner et al.: validation "not possible").

  python3 special/hz_deep_search/single_transit_review.py [--tic N ...] [--controls 3] [--workers 6]
"""
from __future__ import annotations

# ---- Überblick (deutsch) ------------------------------------------------------------
# Unabhängige Einzeltransit-Neubewertung aller aktiven HZ-Kandidaten nach dem Vorbild von Venner et al. 2026.
# Je Stern: Rauschen (CDPP, roter Rauschfaktor), physikalisch mögliche Transitdauern für HZ-Bahnen, Suche nach
# einzelnen Einbrüchen, Schwelle aus Kontroll-Lichtkurven des Sterns, Periodenverteilung statt Punktwert,
# Nachweisgrenze. Schreibt nur dashboard/data/hz-deep-search/single_transit_review.json; Produktion unverändert.
# --------------------------------------------------------------------------------------

import argparse
import json
import math
import sqlite3
import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "main"))
from hz_deep_search import MODE, calibration as cal, kpcd  # noqa: E402
from habitable_zone import hz_periods  # noqa: E402
from single_transit_search import box_scan  # noqa: E402
from stellar_mass import tic_uncertainties  # noqa: E402

SCRIPTS = Path(__file__).resolve().parents[2]
ROOT = SCRIPTS.parent
DB = ROOT / "database" / "planet_hunter.db"
OUT = SCRIPTS / "dashboard" / "data" / "hz-deep-search" / "single_transit_review.json"
PHOTOMETRY = SCRIPTS / "special" / "catalogue" / "tic_photometry.json"
SUMMARY = SCRIPTS / "dashboard" / "candidates-summary.json"
R_EARTH_RSUN = 0.0091577
AU_RSUN = 215.032
PARAMS = {  # all documented in SINGLE_TRANSIT_REVIEW.md; not taken over from the paper unchecked
    "snr_min": 7.0,              # absolute floor for a single-transit candidate (red-noise SNR)
    "snr_hint": 5.0,             # weaker events: long-period hint only
    "seed_snr": 4.0,             # box-filter threshold for events to measure
    "max_events": 8,
    "b_max": 0.9,
    "duration_grid": 6,          # durations between the shortest (b_max, inner edge) and longest (b=0, outer edge)
    "flank_max_snr": 2.0,        # windows next to the event must not be dipped as well
    "monte_carlo": 4000,
    "period_max_days": 2000.0,   # as in Venner et al.
    "rp_insufficient": 2.5,      # Earth radii: worse single-transit limit counts as insufficient data
    "controls": 3,
    "cluster_days": 10.0,        # strong dips closer than this cannot be transits of one long-period planet
    "hint_fraction": 0.85,       # a single event counts as a hint from 85 % of the star's threshold on
    "gap_min_hours": 1.0,        # data gaps from this length on (momentum dumps, downlinks) count as gaps
    "gap_margin_days": 0.3,      # an event whose window (duration/2 + margin) touches such a gap is flagged
}


def near_short_gap(t: np.ndarray, mid: float, duration: float) -> bool:
    """True if a data gap >= gap_min_hours lies within duration/2 + gap_margin_days of the event centre.

    Segments split only at gaps > 2 d, so the segment-edge test misses momentum-dump gaps of a few hours; the pixel
    review (PIXEL_CENTROID_REVIEW.md) found all five single-transit candidates 1.8-6 h next to such gaps."""
    reach = duration / 2 + PARAMS["gap_margin_days"]
    lo, hi = np.searchsorted(t, [mid - reach, mid + reach])
    local = t[max(lo - 1, 0):min(hi + 1, len(t))]
    if len(local) < 2:
        return True
    gaps = np.diff(local) > PARAMS["gap_min_hours"] / 24
    starts, stops = local[:-1][gaps], local[1:][gaps]
    return bool(np.any((stops >= mid - reach) & (starts <= mid + reach)))


def hz_durations(rstar: float, mstar: float, p_lo: float, p_hi: float) -> np.ndarray:
    """Durations (days) of HZ transits: shortest at the inner edge with b_max, longest at the outer edge, b = 0."""
    short = float(kpcd.durations_for(p_lo, rstar, mstar)[-1])
    long = float(kpcd.durations_for(p_hi, rstar, mstar)[0])
    return np.geomspace(max(short, 0.08), max(long, short * 1.1), PARAMS["duration_grid"])


def find_events(lc: kpcd.LightCurve, durations: np.ndarray) -> list[dict]:
    """Single events: box filter seeds, then an independent local measurement with beta and a flank test."""
    seeds = []
    for duration in durations:
        for seg in lc.segs:
            if seg.stop - seg.start < 50:
                continue
            scan = box_scan(lc.t[seg], lc.f[seg], float(duration))
            for i in np.where(scan["snr"] >= PARAMS["seed_snr"])[0]:
                seeds.append((float(scan["snr"][i]), float(scan["center"][i]), float(duration)))
    seeds.sort(reverse=True)
    events: list[dict] = []
    for _, mid, duration in seeds:
        if len(events) >= PARAMS["max_events"]:
            break
        if any(abs(mid - e["time"]) < max(duration, e["durationDays"]) for e in events):
            continue
        m = lc.measure(mid, duration)
        if not m or m[1] <= 0:
            continue
        flanks = [lc.measure(mid + side * duration, duration) for side in (-1, 1)]
        flank_snr = max((f[0] / f[1] for f in flanks if f and f[1] > 0), default=0.0)
        seg = int(lc.seg_of[np.searchsorted(lc.t, mid).clip(0, len(lc.t) - 1)])
        segment = lc.segs[seg]
        near_gap = min(abs(mid - lc.t[segment.start]), abs(lc.t[segment.stop - 1] - mid)) < 1.5 * duration
        events.append({"time": round(mid, 4), "durationDays": round(duration, 4), "depthPpm": round(m[0] * 1e6, 1),
                       "depthErrorPpm": round(m[1] * 1e6, 1), "snrRed": round(m[0] / m[1], 2),
                       "beta": round(lc.beta_for(seg, duration), 2), "flankSnr": round(flank_snr, 2),
                       "flags": [f for f, bad in (("FLANK_DIP", flank_snr > PARAMS["flank_max_snr"]),
                                                  ("NEAR_DATA_GAP", near_gap),
                                                  ("NEAR_SHORT_GAP", near_short_gap(lc.t, mid, duration))) if bad]})
    # several strong dips within a few days cannot be one long-period planet: systematics or activity
    for e in events:
        if any(o is not e and abs(o["time"] - e["time"]) < PARAMS["cluster_days"] and o["snrRed"] >= PARAMS["snr_hint"]
               for o in events):
            e["flags"].append("CLUSTERED")
    return sorted(events, key=lambda e: -e["snrRed"])


def consistent_pair(events: list[dict]) -> bool:
    """Two clean events of one planet: same duration step and depths within 2 sigma (duo-transit hint)."""
    for i, a in enumerate(events):
        for b in events[i + 1:]:
            if a["durationDays"] == b["durationDays"] and abs(a["depthPpm"] - b["depthPpm"]) < 2 * math.hypot(a["depthErrorPpm"], b["depthErrorPpm"]):
                return True
    return False


def control_level(star: dict, durations: np.ndarray, n: int) -> float:
    """Highest red-noise SNR of a clean event in control light curves of this star (no transits)."""
    best = 0.0
    for i in range(n):
        control = cal.shifted_star(star, np.random.default_rng(1000 + i))
        lc = kpcd.LightCurve(control["time"], control["flux"])
        best = max([best] + [e["snrRed"] for e in find_events(lc, durations) if not e["flags"]])
    return round(best, 2)


def period_distribution(event: dict, lc: kpcd.LightCurve, rstar: float, mstar: float, errors: dict | None,
                        rng: np.random.Generator) -> dict:
    """Period from one transit: duration + stellar density + b prior (e = 0), window-constrained."""
    n = PARAMS["monte_carlo"]
    sr = (errors or {}).get("rad_err") or 0.1 * rstar
    sm = (errors or {}).get("mass_err") or 0.15 * mstar
    r = np.clip(rng.normal(rstar, sr, n), 0.3 * rstar, None)
    m = np.clip(rng.normal(mstar, sm, n), 0.3 * mstar, None)
    b = rng.uniform(0, PARAMS["b_max"], n)
    k = math.sqrt(max(event["depthPpm"], 1) * 1e-6)
    chord = np.sqrt(np.clip((1 + k) ** 2 - b ** 2, 1e-6, None))
    # T = P / pi * chord / a_R,  a_R = 215.032 (m P_yr^2)^(1/3) / r  ->  P = (pi T a_R1 / chord)^3 / 365.25^2
    a_r1 = AU_RSUN * m ** (1 / 3) / r
    period = (math.pi * event["durationDays"] * a_r1 / chord) ** 3 / 365.25 ** 2
    ok = period < PARAMS["period_max_days"]
    # window: another transit at epoch +- j*P inside covered data excludes that period
    for j in (1, 2, 3):
        for sign in (-1, 1):
            t = event["time"] + sign * j * period
            idx = np.searchsorted(lc.t, t)
            near = np.abs(lc.t[np.clip(idx, 0, len(lc.t) - 1)] - t) < event["durationDays"] / 2
            ok &= ~near
    kept = period[ok]
    if len(kept) < 50:
        return {"status": "PERIOD_UNCONSTRAINED", "keptFraction": round(len(kept) / n, 3)}
    q = np.percentile(kept, [16, 50, 84])
    return {"status": "DISTRIBUTION", "p16": round(float(q[0]), 1), "p50": round(float(q[1]), 1),
            "p84": round(float(q[2]), 1), "keptFraction": round(len(kept) / n, 3),
            "assumptions": "e = 0, b uniform 0-0.9, TIC radius/mass 1-sigma, P < 2000 d, window-constrained"}


def review(row: dict) -> dict:
    tic = row["tic"]
    star = cal.star(tic)
    edges = hz_periods(row["teff"], row["rstar"], tic=tic)
    durations = hz_durations(row["rstar"], edges["mass"], edges["opt_inner_d"], edges["cons_outer_d"])
    lc = kpcd.LightCurve(star["time"], star["flux"])
    events = find_events(lc, durations)
    level = control_level(star, durations, row.get("controls", PARAMS["controls"]))
    threshold = max(PARAMS["snr_min"], level)
    cdpp = row.get("cdpp1h")
    beta = float(np.median([e["beta"] for e in events])) if events else 1.0
    t_hz = float(durations[len(durations) // 2]) * 24
    rp_min = (math.sqrt(PARAMS["snr_min"] * cdpp * beta / math.sqrt(t_hz) * 1e-6) * row["rstar"] / R_EARTH_RSUN
              if cdpp else None)
    rng = np.random.default_rng(tic % 2**32)
    clean = [e for e in events if not e["flags"]]
    for e in clean[:3]:
        e["radiusEarth"] = round(math.sqrt(max(e["depthPpm"], 0) * 1e-6) * row["rstar"] / R_EARTH_RSUN, 2)
        e["radiusErrorEarth"] = round(e["radiusEarth"] * 0.5 * e["depthErrorPpm"] / max(e["depthPpm"], 1), 2)
        e["period"] = period_distribution(e, lc, row["rstar"], edges["mass"], tic_uncertainties(tic), rng)
    strong = [e for e in clean if e["snrRed"] >= threshold]
    near = [e for e in clean if max(PARAMS["snr_hint"], PARAMS["hint_fraction"] * threshold) <= e["snrRed"] < threshold]
    duo = consistent_pair([e for e in clean if e["snrRed"] >= PARAMS["snr_hint"]])
    # the production periodic signal counts only above this star's own control level
    if (row.get("productionTransits") or 0) >= 3 and (row.get("productionSnr") or 0) >= threshold:
        cls = "PERIODIC_CANDIDATE"
    elif strong:
        cls = "SINGLE_TRANSIT_CANDIDATE"
    elif near or duo:
        cls = "LONG_PERIOD_HINT"
    elif rp_min is None or rp_min > PARAMS["rp_insufficient"]:
        cls = "INSUFFICIENT_DATA"
    else:
        cls = "NO_SIGNAL"
    return {"tic": tic, "class": cls, "threshold": round(threshold, 2), "controlMaxSnr": level,
            "cdpp1hPpm": cdpp, "betaMedian": round(beta, 2), "hzDurationHours": [round(float(d) * 24, 1) for d in durations],
            "rpMinEarth": round(rp_min, 2) if rp_min else None, "events": events[:5],
            "production": {k: row.get(k) for k in ("hz", "evidence", "productionTransits", "productionSnr",
                                                   "productionPeriod", "singleTransitStatus", "matrixStatus")}}


def targets(only: list[int] | None) -> list[dict]:
    summary = {c["tic"]: c for c in json.loads(SUMMARY.read_text())["candidates"]}
    photometry = json.loads(PHOTOMETRY.read_text())["stars"] if PHOTOMETRY.is_file() else {}
    with sqlite3.connect(f"file:{DB}?mode=ro", uri=True) as db:
        db.row_factory = sqlite3.Row
        rows = db.execute("SELECT TIC, teff, stellar_radius, best_period, transit_count, transit_snr FROM candidates_v2 "
                          "WHERE hz_status IN ('KONSERVATIVE_HZ','OPT_HZ_INNEN')").fetchall()
    out = []
    for r in rows:
        c = summary.get(r["TIC"])
        if not c or c.get("investigationStatus") != "ACTIVE" or (only and r["TIC"] not in only):
            continue
        out.append({"tic": r["TIC"], "teff": r["teff"], "rstar": r["stellar_radius"],
                    "cdpp1h": (photometry.get(str(r["TIC"])) or {}).get("cdpp1hMedianPpm"), "hz": c.get("hz"),
                    "evidence": c.get("evidenceScore"), "productionTransits": c.get("visibleTransits") or r["transit_count"],
                    "productionSnr": r["transit_snr"], "productionPeriod": r["best_period"],
                    "singleTransitStatus": c.get("singleTransitSearchStatus"), "matrixStatus": c.get("matrixStatus")})
    return out


def safe_review(row: dict) -> dict:
    try:
        return review(row)
    except Exception as error:  # one bad light curve must not stop the review of the others
        return {"tic": row["tic"], "class": "INSUFFICIENT_DATA", "error": f"{type(error).__name__}: {error}"}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--tic", type=int, action="append")
    parser.add_argument("--controls", type=int, default=PARAMS["controls"])
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args(argv)
    PARAMS["controls"] = args.controls
    # passed with every star: worker processes import this module afresh and would not see PARAMS changes
    rows = [{**r, "controls": args.controls} for r in targets(args.tic)]
    with ProcessPoolExecutor(args.workers) as pool:
        results = list(pool.map(safe_review, rows, chunksize=4))
    counts: dict[str, int] = {}
    for r in results:
        counts[r["class"]] = counts.get(r["class"], 0) + 1
    payload = {"mode": MODE, "experimental": True, "schema": 1,
               "generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
               "reference": "Venner et al. 2026, ApJL, arXiv:2601.19870", "parameters": PARAMS,
               "counts": counts, "stars": results}
    args.out.write_text(json.dumps(payload, indent=1, default=float) + "\n")
    print(f"single-transit review: {len(results)} HZ candidates {counts} -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
