#!/usr/bin/env python3
"""Gap check of the K-dwarf survey single-transit candidates (dashboard/survey-detections.json).

Applies the production gap rule (main/single_transit_search.near_gap: gap > 0.1 d within 2 x duration + 0.1 d
of the event centre) to the lead event of every SINGLE_TRANSIT_CANDIDATE, and to both events of duo transits. Gaps come from
tess_gaps.json (spacecraft-wide, from SPOC 2-min data per sector; build with gap_recount.py).

Chance level per candidate: random times inside the same sector, same duration. The expected number of
candidates near a gap by chance is compared with the observed number, overall and by SNR.

Experimental: the survey results are not changed; output goes to dashboard/data/hz-deep-search/survey_gap_check.json.

  python3 special/hz_deep_search/survey_gap_check.py [--detections PATH]
"""
from __future__ import annotations

# ---- Überblick (deutsch) ------------------------------------------------------------
# Lückenprüfung der 2996 Einzeltransit-Kandidaten des K-Zwerg-Survey: die produktive Regel near_gap,
# Lücken aus tess_gaps.json, Zufallsbasis je Kandidat im selben Sektor mit gleicher Dauer. Survey unverändert.
# --------------------------------------------------------------------------------------

import argparse
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gap_recount import DATA, touches_gap  # noqa: E402

SCRIPTS = Path(__file__).resolve().parents[2]
DETECTIONS = SCRIPTS / "dashboard" / "survey-detections.json"
HZ_CLASSES = ("KONSERVATIVE_HZ", "OPT_HZ_INNEN", "OPT_HZ_AUSSEN")
SNR_BINS = ((0, 7), (7, 10), (10, 20), (20, None))


def chance(gaps: list[list[float]], duration: float, rng: np.random.Generator, n: int = 200) -> float:
    """Fraction of random times inside this sector's data whose window touches a gap."""
    lo, hi = gaps[0][1], gaps[-1][0]
    inner = gaps[1:-1]
    hits = total = 0
    for t in rng.uniform(lo, hi, n):
        if any(a < t < b for a, b in inner):
            continue
        total += 1
        hits += touches_gap(gaps, t, duration)
    return hits / total if total else float("nan")


def sector_of(t: float, gaps: dict[int, list[list[float]]]) -> int | None:
    for s, g in gaps.items():
        if g[0][1] - 0.5 <= t <= g[-1][0] + 0.5:
            return s
    return None


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--detections", type=Path, default=DETECTIONS)
    ap.add_argument("--out", type=Path, default=DATA / "survey_gap_check.json")
    args = ap.parse_args(argv)
    gaps = {int(k): v for k, v in json.loads((DATA / "tess_gaps.json").read_text())["sectors"].items()}
    all_gaps = [g for s in sorted(gaps) for g in gaps[s]]
    survey = json.loads(args.detections.read_text())
    cands = [d for d in survey["detections"] if d["status"] == "SINGLE_TRANSIT_CANDIDATE"]
    rng = np.random.default_rng(7)
    cache: dict[tuple[int, float], float] = {}
    rows, missing = [], 0
    for d in cands:
        st = d["singleTransit"]
        lead = st["leadEvent"]
        sector = sector_of(lead["time"], gaps)
        if sector is None:
            missing += 1
            continue
        times = st.get("period", {}).get("eventTimes") or [lead["time"]]
        near = [touches_gap(all_gaps, t, lead["durationDays"]) for t in times]
        key = (sector, round(lead["durationDays"], 2))
        if key not in cache:
            cache[key] = chance(gaps[sector], lead["durationDays"], rng)
        hz = d.get("hz")
        rows.append({"tic": d["tic"], "type": st["status"], "sector": sector, "time": lead["time"],
                     "durationHours": round(lead["durationDays"] * 24, 2), "snr": round(lead["snr"], 2),
                     "radiusEarth": lead.get("planetRadiusEarth"), "hz": hz if isinstance(hz, str) else None,
                     "flags": st.get("flags", []), "nearGap": bool(near[times.index(lead["time"])] if lead["time"] in times else near[0]),
                     "anyEventNearGap": any(near), "chance": round(cache[key], 3)})

    def summary(sel):
        n = len(sel)
        if not n:
            return {"n": 0}
        obs = sum(r["nearGap"] for r in sel)
        exp = float(sum(r["chance"] for r in sel))
        return {"n": n, "nearGap": obs, "nearGapFraction": round(obs / n, 3), "expectedByChance": round(exp, 1),
                "expectedFraction": round(exp / n, 3), "excess": round(obs - exp, 1),
                "remaining": n - sum(r["anyEventNearGap"] for r in sel)}
    by_snr = []
    for lo, hi in SNR_BINS:
        sel = [r for r in rows if r["snr"] >= lo and (hi is None or r["snr"] < hi)]
        by_snr.append({"snrFrom": lo, "snrTo": hi, **summary(sel)})
    by_type = {t: summary([r for r in rows if r["type"] == t]) for t in sorted({r["type"] for r in rows})}
    by_hz = {h: summary([r for r in rows if r["hz"] == h]) for h in sorted({r["hz"] or "UNKNOWN" for r in rows})
             if h != "UNKNOWN"}
    by_hz["UNKNOWN"] = summary([r for r in rows if not r["hz"] or r["hz"] == "UNKNOWN"])
    hz_left = sorted((r for r in rows if r["hz"] in HZ_CLASSES and not r["anyEventNearGap"]),
                     key=lambda r: -r["snr"])
    payload = {"mode": "HZ_DEEP_SEARCH", "experimental": True,
               "generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
               "source": {"file": "dashboard/survey-detections.json", "publishedAtUtc": survey.get("publishedAtUtc"),
                          "surveyVersion": survey.get("surveyVersion")},
               "rule": "single_transit_search.near_gap: gap > 0.1 d within 2 x duration + 0.1 d (lead event; duo: either event)",
               "candidates": len(cands), "withoutGapTable": missing, "overall": summary(rows),
               "bySnr": by_snr, "byType": by_type, "byHz": by_hz,
               "hzRemaining": hz_left, "flagCounts": dict(Counter(f for r in rows for f in r["flags"])),
               "rows": rows}
    args.out.write_text(json.dumps(payload, indent=1) + "\n")
    print(json.dumps({k: payload[k] for k in ("candidates", "withoutGapTable", "overall", "bySnr", "byType", "byHz")},
                     indent=1))
    print("HZ candidates without gap:", len(hz_left))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
