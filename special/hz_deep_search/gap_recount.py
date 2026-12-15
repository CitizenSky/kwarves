#!/usr/bin/env python3
"""Approximate recount of the single-transit review with the short-gap filter, from the stored review results.

The exact recount reruns single_transit_review.py (needs the local database and light curves). This script applies
the production gap rule (main/single_transit_search.near_gap, used by single_transit_review.py) to the stored events, with spacecraft-wide data gaps taken from
one SPOC 2-min light curve per sector (cadences without attitude tweak, safe mode, coarse/earth point, momentum dump
or manual exclude flags). Thresholds stay as stored (control light curves are not rerun), and only the five stored
events per star are seen.

  python3 special/hz_deep_search/gap_recount.py [--cache DIR]
"""
from __future__ import annotations

# ---- Überblick (deutsch) ------------------------------------------------------------
# Näherungsweise Neuauszählung mit Lückenfilter: Lücken je Sektor aus SPOC-Daten (gelten für das ganze
# Raumfahrzeug), dieselbe Regel wie im Review-Skript, Schwellen unverändert. Schreibt gap_recount.json und
# tess_gaps.json; die exakte Auszählung erfolgt durch einen neuen Lauf von single_transit_review.py.
# --------------------------------------------------------------------------------------

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "main"))
import single_transit_review as st  # noqa: E402

DATA = Path(__file__).resolve().parents[2] / "dashboard" / "data" / "hz-deep-search"
QUALITY_MASK = 1 | 2 | 4 | 8 | 32 | 128
TABLE_GAP_HOURS = 1.0   # gaps stored in tess_gaps.json; the rule itself uses the production gap_days
BULK = "https://archive.stsci.edu/missions/tess/download_scripts/sector"


def sector_times(sector: int, cache: Path) -> np.ndarray | None:
    """Good cadence times of one SPOC 2-min light curve of this sector."""
    from astroquery.mast import Observations
    from astropy.io import fits
    path = cache / f"sector_{sector:04d}_lc.fits"
    if not path.exists():
        # fast path: the sector's bulk download list names every 2-min light curve; take the first
        import re
        from urllib.request import urlopen
        try:
            with urlopen(f"{BULK}/tesscurl_sector_{sector}_lc.sh", timeout=60) as r:
                head = r.read(4000).decode()
            url = re.search(r"(https://\S+_lc\.fits)", head)
            if url:
                with urlopen(url[1], timeout=120) as r:
                    path.write_bytes(r.read())
        except Exception as exc:
            print(f"sector {sector}: bulk list failed ({exc}), falling back to a MAST query", flush=True)
    if not path.exists():
        obs = Observations.query_criteria(obs_collection="TESS", dataproduct_type="timeseries", provenance_name="SPOC",
                                          sequence_number=sector, t_exptime=120)
        if len(obs) == 0:
            return None
        for row in obs[:5]:
            prods = Observations.filter_products(Observations.get_product_list(row), productSubGroupDescription="LC")
            prods = prods[[("fast" not in str(n)) for n in prods["productFilename"]]]
            if len(prods):
                got = Observations.download_products(prods[:1], download_dir=str(cache / "dl"))
                Path(got["Local Path"][0]).rename(path)
                break
        else:
            return None
    with fits.open(path) as h:
        t = np.asarray(h[1].data["TIME"], float)
        q = np.asarray(h[1].data["QUALITY"], int)
    return t[np.isfinite(t) & ((q & QUALITY_MASK) == 0)]


def gap_table(sectors: list[int], cache: Path) -> dict[int, list[list[float]]]:
    from concurrent.futures import ThreadPoolExecutor

    def safe(s):
        try:
            return s, sector_times(s, cache)
        except Exception as exc:  # one archive failure must not stop the table
            print(f"sector {s}: {exc}", flush=True)
            return s, None
    out = {}
    with ThreadPoolExecutor(8) as pool:
        fetched = list(pool.map(safe, sectors))
    for s, t in fetched:
        if t is None or len(t) < 100:
            continue
        t = np.sort(t)
        i = np.where(np.diff(t) > TABLE_GAP_HOURS / 24)[0]
        # sector start and end count as gap edges as well
        out[s] = [[float(t[0]) - 1.0, float(t[0])]] + [[float(t[k]), float(t[k + 1])] for k in i] + \
                 [[float(t[-1]), float(t[-1]) + 1.0]]
        print(f"sector {s}: {len(i)} gaps", flush=True)
    return out


def touches_gap(gaps: list[list[float]], mid: float, duration: float) -> bool:
    """single_transit_search.near_gap on a gap table: an uncovered stretch longer than gap_days inside
    mid +- (2 duration + gap_days); sector start and end are in the table as gaps."""
    from single_transit_search import CONFIG
    reach = 2 * duration + CONFIG["gap_days"]
    lo, hi = mid - reach, mid + reach
    return any(min(b, hi) - max(a, lo) > CONFIG["gap_days"] for a, b in gaps)


def reclassify(star: dict, flagged: set[float]) -> str:
    if star["class"] == "PERIODIC_CANDIDATE" or "error" in star:
        return star["class"]
    events = star.get("events", [])
    clean = [e for e in events if not e["flags"] and e["time"] not in flagged]
    thr = star["threshold"]
    strong = [e for e in clean if e["snrRed"] >= thr]
    near = [e for e in clean if max(st.PARAMS["snr_hint"], st.PARAMS["hint_fraction"] * thr) <= e["snrRed"] < thr]
    duo = st.consistent_pair([e for e in clean if e["snrRed"] >= st.PARAMS["snr_hint"]])
    if strong:
        return "SINGLE_TRANSIT_CANDIDATE"
    if near or duo:
        return "LONG_PERIOD_HINT"
    rp = star.get("rpMinEarth")
    return "INSUFFICIENT_DATA" if rp is None or rp > st.PARAMS["rp_insufficient"] else "NO_SIGNAL"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", type=Path, default=Path("/tmp/kwarves-gaps"))
    args = ap.parse_args(argv)
    args.cache.mkdir(parents=True, exist_ok=True)
    review = json.loads((DATA / "single_transit_review.json").read_text())
    stars = review["stars"]
    times = [e["time"] for s in stars for e in s.get("events", [])]
    guess = {int(round((t - 1325.3) / 27.4 + 0.5)) for t in times}
    sectors = sorted({s + d for s in guess for d in (-1, 0, 1) if s + d >= 1})
    gaps_file = DATA / "tess_gaps.json"
    known = {int(k): v for k, v in json.loads(gaps_file.read_text())["sectors"].items()} if gaps_file.exists() else {}
    known.update(gap_table([s for s in sectors if s not in known], args.cache))
    gaps_file.write_text(json.dumps({"source": "SPOC 2-min light curve per sector, quality mask 175, gaps >= 1 h, "
                                               "sector start/end as edges", "sectors": {str(k): known[k] for k in sorted(known)}},
                                    indent=0) + "\n")
    spans = sorted((v[0][1], v[-1][0], k) for k, v in known.items())
    all_gaps = [g for k in sorted(known) for g in known[k]]

    def covered(t):
        return any(a - 0.5 <= t <= b + 0.5 for a, b, _ in spans)
    before, after, rows, missing = {}, {}, [], 0
    for s in stars:
        flagged = set()
        for e in s.get("events", []):
            if not covered(e["time"]):
                missing += 1
            elif touches_gap(all_gaps, e["time"], e["durationDays"]):
                flagged.add(e["time"])
        new = reclassify(s, flagged)
        before[s["class"]] = before.get(s["class"], 0) + 1
        after[new] = after.get(new, 0) + 1
        rows.append({"tic": s["tic"], "before": s["class"], "after": new, "gapEvents": sorted(flagged)})
    changed = [r for r in rows if r["before"] != r["after"]]
    remaining = [r["tic"] for r in rows if r["after"] == "SINGLE_TRANSIT_CANDIDATE"]
    # enrichment: how often would a random time inside the data touch a gap, compared with events by SNR?
    rng = np.random.default_rng(1)
    events = [e for s in stars for e in s.get("events", [])]
    base = []
    while len(base) < 5000:
        a, b, _ = spans[rng.integers(len(spans))]
        t = rng.uniform(a, b)
        if not any(g0 < t < g1 for g0, g1 in all_gaps):
            base.append(touches_gap(all_gaps, t, events[rng.integers(len(events))]["durationDays"]))
    enrichment = {"randomTimesNearGap": round(float(np.mean(base)), 3), "bySnr": []}
    for lo, hi in ((0, 5), (5, 7), (7, 10), (10, None)):
        sel = [e for e in events if e["snrRed"] >= lo and (hi is None or e["snrRed"] < hi)]
        enrichment["bySnr"].append({"snrFrom": lo, "snrTo": hi, "events": len(sel), "nearGap": round(float(np.mean(
            [touches_gap(all_gaps, e["time"], e["durationDays"]) for e in sel])), 3) if sel else None})
    payload = {"mode": "HZ_DEEP_SEARCH", "experimental": True, "approximate": True, "enrichment": enrichment,
               "generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
               "rule": "single_transit_search.near_gap: gap > 0.1 d within 2 x duration + 0.1 d",
               "eventsTotal": len(times), "eventsNearGap": sum(len(r["gapEvents"]) for r in rows),
               "eventsWithoutGapTable": missing, "countsBefore": before, "countsAfter": after,
               "singleTransitRemaining": remaining, "changed": changed}
    (DATA / "gap_recount.json").write_text(json.dumps(payload, indent=1) + "\n")
    print(json.dumps({k: v for k, v in payload.items() if k != "changed"}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
