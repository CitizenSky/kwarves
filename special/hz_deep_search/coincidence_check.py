#!/usr/bin/env python3
"""Coincidence check: do other HZ stars dip at the same time as a single-transit candidate?

A real transit belongs to one star. A dip that many stars show at the same moment comes from the spacecraft
(thermal ramps after data downlinks, pointing changes, scattered light). Two stages:

1. Event catalogue: all stored events of single_transit_review.json, grouped by time across stars (+-0.3 d).
2. Light curves: for every clean event (no flags, SNR >= snr_hint) of SINGLE_TRANSIT_CANDIDATE and
   LONG_PERIOD_HINT stars, all other stars with data at that time are measured with the same window measurement
   (kpcd.LightCurve.measure, same duration). Null: the same statistic at control epochs shifted by 1-12 d in the
   same sector (identical offsets for all stars). Needs the local database and light curves.

  /Users/koni/miniforge3/envs/tess/bin/python special/hz_deep_search/coincidence_check.py [--controls 60]
"""
from __future__ import annotations

# ---- Überblick (deutsch) ------------------------------------------------------------
# Prüfung auf gleichzeitige Einbrüche: Ein echter Transit gehört zu einem Stern. Brechen viele Sterne zur selben
# Zeit ein, ist es eine Systematik des Raumfahrzeugs. Stufe 1 gruppiert die gespeicherten Ereignisse aller Sterne
# nach Zeit; Stufe 2 misst zu jedem sauberen Kandidaten-Ereignis alle anderen Sterne mit Daten zu diesem Zeitpunkt
# und vergleicht mit Kontrollzeitpunkten im selben Sektor. Schreibt nur coincidence_check.json.
# --------------------------------------------------------------------------------------

import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "main"))
import single_transit_review as st  # noqa: E402
from hz_deep_search import MODE, calibration as cal, kpcd  # noqa: E402

DATA = st.SCRIPTS / "dashboard" / "data" / "hz-deep-search"
REVIEW = DATA / "single_transit_review.json"
GAPS = DATA / "tess_gaps.json"
OUT = DATA / "coincidence_check.json"
PARAMS = {
    "catalogue_window_days": 0.3,   # stage 1: events of different stars closer than this form one group
    "dip_snr": 3.0,                 # another star counts as dipped from this SNR on (reported)
    "strong_snr": 5.0,              # another star counts as strongly dipped from this SNR on (verdict)
    "control_offset_days": (1.0, 12.0),
    "controls": 60,
    "p_systematic": 0.05,           # control share with as many strongly dipped stars below this: significant
    "neighbour_arcsec": 120.0,      # a single coincident star this close may be the same source (blend)
    "min_cover": 5,                 # fewer other stars with data at the epoch: NOT_TESTABLE
}


def catalogue_groups(stars: list[dict], window: float) -> list[dict]:
    """Groups of stored events of at least two different stars within `window` days of each other."""
    events = sorted((e["time"], s["tic"], e) for s in stars for e in s.get("events", []))
    groups, current = [], []
    for item in events:
        if current and item[0] - current[-1][0] > window:
            groups.append(current)
            current = []
        current.append(item)
    if current:
        groups.append(current)
    out = []
    for g in groups:
        tics = {tic for _, tic, _ in g}
        if len(tics) >= 2:
            out.append({"time": round(float(np.median([t for t, _, _ in g])), 3), "stars": len(tics),
                        "events": [{"tic": tic, "time": e["time"], "snrRed": e["snrRed"], "flags": e["flags"]}
                                   for _, tic, e in g]})
    return sorted(out, key=lambda g: -g["stars"])


def test_epochs(stars: list[dict], controls: int) -> list[dict]:
    """Clean events of candidate and hint stars, each with shared control epochs."""
    out = []
    for s in stars:
        if s["class"] not in ("SINGLE_TRANSIT_CANDIDATE", "LONG_PERIOD_HINT"):
            continue
        for e in s["events"]:
            if e["flags"] or e["snrRed"] < st.PARAMS["snr_hint"]:
                continue
            rng = np.random.default_rng(int(e["time"] * 1000) % 2**32)
            lo, hi = PARAMS["control_offset_days"]
            offsets = rng.uniform(lo, hi, controls) * rng.choice([-1, 1], controls)
            out.append({"tic": s["tic"], "class": s["class"], "time": e["time"], "durationDays": e["durationDays"],
                        "snrRed": e["snrRed"], "threshold": s["threshold"],
                        "decisive": s["class"] == "SINGLE_TRANSIT_CANDIDATE" and e["snrRed"] >= s["threshold"],
                        "controlTimes": (e["time"] + offsets).round(4).tolist()})
    return out


def measure_star(args: tuple[int, list[dict]]) -> tuple[int, list[list[float | None]]]:
    """SNR of one star at every test epoch and its control epochs (None without data)."""
    tic, epochs = args
    try:
        star = cal.star(tic)
    except Exception:
        return tic, []
    lc = kpcd.LightCurve(star["time"], star["flux"])
    rows = []
    for ep in epochs:
        row = []
        for t in [ep["time"], *ep["controlTimes"]]:
            m = lc.measure(t, ep["durationDays"])
            row.append(round(m[0] / m[1], 2) if m and m[1] > 0 else None)
        rows.append(row)
    return tic, rows


def epoch_stats(snrs: list[float]) -> dict:
    """Statistic of the other stars at one epoch: coverage, median SNR, dipped and strongly dipped counts."""
    a = np.asarray(snrs, float)
    if len(a) == 0:
        return {"n": 0, "medianSnr": None, "dipped": 0, "strong": 0}
    return {"n": int(len(a)), "medianSnr": round(float(np.median(a)), 2),
            "dipped": int(np.sum(a >= PARAMS["dip_snr"])), "strong": int(np.sum(a >= PARAMS["strong_snr"]))}


def p_value(observed: float, controls: list[float]) -> float:
    """One-sided empirical p-value: share of control epochs at least as extreme (with the +1 correction)."""
    c = np.asarray([x for x in controls if x is not None], float)
    return round(float((np.sum(c >= observed) + 1) / (len(c) + 1)), 4)


def gap_context(t: float, sectors: dict) -> dict:
    """Sector and distance to the nearest spacecraft gap (end of a gap before, start of a gap after)."""
    for sector, gaps in sectors.items():
        if gaps and gaps[0][0] - 1 <= t <= gaps[-1][1] + 1:
            after = [t - b for a, b in gaps if b <= t]
            before = [a - t for a, b in gaps if a >= t]
            prev = max(((a, b) for a, b in gaps if b <= t), default=None, key=lambda g: g[1])
            return {"sector": int(sector), "daysSinceGapEnd": round(min(after), 2) if after else None,
                    "previousGapHours": round((prev[1] - prev[0]) * 24, 1) if prev else None,
                    "daysToNextGap": round(min(before), 2) if before else None}
    return {"sector": None}


def verdict(strong: int, p_strong: float, separation: float | None) -> str:
    """COMMON_MODE: two or more other stars dip strongly at the same time, more than at control epochs.
    SHARED_SEVERAL: two or more, but control epochs of the same sector show as many (noisy sector).
    SHARED_NEIGHBOUR / SHARED_ONE: exactly one other star dips strongly (close on the sky or not).
    STAR_ONLY: no other star dips strongly."""
    if strong >= 2:
        return "COMMON_MODE" if p_strong < PARAMS["p_systematic"] else "SHARED_SEVERAL"
    if strong == 1:
        near = separation is not None and separation <= PARAMS["neighbour_arcsec"]
        return "SHARED_NEIGHBOUR" if near else "SHARED_ONE"
    return "STAR_ONLY"


def evaluate(epochs: list[dict], measured: dict[int, list], sectors: dict) -> list[dict]:
    out = []
    for i, ep in enumerate(epochs):
        others = {tic: rows[i] for tic, rows in measured.items() if rows and tic != ep["tic"]}
        obs = epoch_stats([r[0] for r in others.values() if r[0] is not None])
        ctrl = [epoch_stats([r[j] for r in others.values() if r[j] is not None])
                for j in range(1, len(ep["controlTimes"]) + 1)]
        ctrl = [c for c in ctrl if c["n"] >= PARAMS["min_cover"]]
        res = {k: ep[k] for k in ("tic", "class", "time", "durationDays", "snrRed", "threshold", "decisive")}
        res.update(gap_context(ep["time"], sectors))
        res["others"] = obs
        res["dippedStars"] = sorted(([tic, r[0]] for tic, r in others.items() if r[0] is not None
                                     and r[0] >= PARAMS["dip_snr"]), key=lambda x: -x[1])
        if obs["n"] < PARAMS["min_cover"] or len(ctrl) < 10:
            res["verdict"] = "NOT_TESTABLE"
        else:
            res.update({"controlEpochs": len(ctrl),
                        "controlMeanStrong": round(float(np.mean([c["strong"] for c in ctrl])), 3),
                        "controlShareWithStrong": round(float(np.mean([c["strong"] >= 1 for c in ctrl])), 3),
                        "pStrong": p_value(obs["strong"], [c["strong"] for c in ctrl]) if obs["strong"] else 1.0})
        out.append(res)
    return out


def coordinates(tics: set[int]) -> dict[int, tuple[float, float]]:
    """RA/Dec from the public TIC at MAST (only TIC numbers are sent); empty if unreachable."""
    try:
        from astroquery.mast import Catalogs
        table = Catalogs.query_criteria(catalog="Tic", ID=sorted(tics))
        return {int(r["ID"]): (float(r["ra"]), float(r["dec"])) for r in table}
    except Exception as error:  # the verdict then treats single coincidences as SHARED_ONE
        print(f"TIC coordinates unavailable: {error}")
        return {}


def separation_arcsec(a: tuple[float, float], b: tuple[float, float]) -> float:
    ra1, de1, ra2, de2 = map(np.radians, (*a, *b))
    c = np.sin(de1) * np.sin(de2) + np.cos(de1) * np.cos(de2) * np.cos(ra1 - ra2)
    return float(np.degrees(np.arccos(np.clip(c, -1, 1))) * 3600)


def add_verdicts(results: list[dict]) -> None:
    single = [r for r in results if "pStrong" in r and r["others"]["strong"] >= 1]
    tics = {int(r["tic"]) for r in single} | {int(t) for r in single for t, snr in r["dippedStars"]
                                              if snr >= PARAMS["strong_snr"]}
    coords = coordinates(tics) if tics else {}
    for r in results:
        if r.get("verdict") == "NOT_TESTABLE":
            continue
        strong = [t for t, snr in r["dippedStars"] if snr >= PARAMS["strong_snr"]]
        seps = [separation_arcsec(coords[r["tic"]], coords[t]) for t in strong if r["tic"] in coords and t in coords]
        r["nearestStrongArcsec"] = round(min(seps), 1) if seps else None
        r["verdict"] = verdict(r["others"]["strong"], r["pStrong"], r["nearestStrongArcsec"])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--controls", type=int, default=PARAMS["controls"])
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args(argv)
    PARAMS["controls"] = args.controls
    review = json.loads(REVIEW.read_text())
    stars = review["stars"]
    sectors = json.loads(GAPS.read_text())["sectors"]
    groups = catalogue_groups(stars, PARAMS["catalogue_window_days"])
    epochs = test_epochs(stars, args.controls)
    with ProcessPoolExecutor(args.workers) as pool:
        measured = dict(pool.map(measure_star, [(s["tic"], epochs) for s in stars], chunksize=4))
    results = evaluate(epochs, measured, sectors)
    add_verdicts(results)
    verdicts: dict[str, dict[str, int]] = {}
    for r in results:
        key = "decisive" if r["decisive"] else r["class"]
        verdicts.setdefault(key, {}).setdefault(r["verdict"], 0)
        verdicts[key][r["verdict"]] += 1
    payload = {"mode": MODE, "experimental": True, "schema": 1,
               "generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
               "review": review["generatedAt"], "parameters": PARAMS,
               "starsMeasured": sum(1 for rows in measured.values() if rows),
               "catalogueGroups": groups[:40], "catalogueGroupCount": len(groups),
               "verdicts": verdicts, "epochs": results}
    args.out.write_text(json.dumps(payload, indent=1, default=float) + "\n")
    print(f"coincidence check: {len(results)} epochs, verdicts {verdicts} -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
