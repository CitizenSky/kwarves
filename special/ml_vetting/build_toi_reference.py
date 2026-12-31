#!/usr/bin/env python3
"""Labelled reference set for machine-learned vetting from the ExoFOP TOI list (experimental, read only).

  python build_toi_reference.py [--download] [--workers 6] [--budget-minutes 120]

Labels come from the TFOPWG disposition of the TESS Follow-up Observing Program Working Group, not from our own
pipeline: CP (confirmed) and KP (known planet) -> PLANET, FP (false positive) and FA (false alarm) -> FALSE_ALARM.
PC and APC stay out (undecided). Each signal keeps the TOI ephemeris (epoch BJD - 2457000, period, duration) and
the stellar radius and mass of the TOI table. Split per star, fixed by sha256("kwarves-ml-v1:<TIC>"): 60 % dev,
20 % test, 20 % confirm; stars of the K-dwarf survey are marked (our own domain). With --download the missing SPOC /
TESS-SPOC light curves are fetched from the AWS copy of MAST (main/tess_sector_lists.py) into the lightkurve cache.
Writes toi_reference.json. Database, matrix, scores and dashboard are unchanged.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "main"))
import tess_sector_lists as L  # noqa: E402

CATALOG = HERE / "catalogs" / "exofop_toi_2026-12-31.csv"
OUT = HERE / "toi_reference.json"
LABELS = {"CP": "PLANET", "KP": "PLANET", "FP": "FALSE_ALARM", "FA": "FALSE_ALARM"}
LC_CACHE = Path("/Volumes/Astro/lightkurve/cache")
LISTS = Path("/Volumes/Astro/tess_sector_lists")


def split_of(tic: int) -> str:
    h = int(hashlib.sha256(f"kwarves-ml-v1:{tic}".encode()).hexdigest(), 16) % 10
    return "dev" if h < 6 else "test" if h < 8 else "confirm"


def number(x):
    try:
        v = float(x)
        return v if math.isfinite(v) else None
    except (TypeError, ValueError):
        return None


def signals() -> list[dict]:
    import pandas as pd
    t = pd.read_csv(CATALOG, comment="#", low_memory=False)
    k = set(pd.read_csv(REPO / "survey/data/targets.csv.gz", usecols=["tic"]).tic.astype(int))
    out = []
    for r in t.to_dict("records"):
        label = LABELS.get(str(r.get("TFOPWG Disposition")))
        p, e, d = number(r.get("Period (days)")), number(r.get("Epoch (BJD)")), number(r.get("Duration (hours)"))
        if not label or not p or p <= 0 or not e or not d or d <= 0:
            continue                              # undecided, single transit or no ephemeris
        tic = int(r["TIC ID"])
        out.append(dict(toi=str(r["TOI"]), tic=tic, label=label, disposition=r["TFOPWG Disposition"], split=split_of(tic),
                        kDwarfSurvey=tic in k, period=p, epoch=e - 2457000.0, duration=d / 24.0,
                        depthPpm=number(r.get("Depth (ppm)")), tmag=number(r.get("TESS Mag")),
                        rstar=number(r.get("Stellar Radius (R_Sun)")), mstar=number(r.get("Stellar Mass (M_Sun)")),
                        teff=number(r.get("Stellar Eff Temp (K)"))))
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--download", action="store_true"); ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--budget-minutes", type=float, default=120.0)
    a = ap.parse_args()
    sig = signals()
    lists = L.load_lists(LISTS, time.time(), log=lambda m: None)            # cache only
    available = L.availability(lists, {s["tic"] for s in sig})
    for s in sig:
        s["sectorsAvailable"] = sorted(available.get(s["tic"], {}))
    local = L.local_sectors([LC_CACHE])
    todo = sorted({(tic, sec, uri) for tic, secs in available.items() for sec, uri in secs.items()
                   if sec not in local.get(tic, set())})
    done, failed = 0, []
    if a.download and todo:
        deadline = time.time() + a.budget_minutes * 60
        with ThreadPoolExecutor(max_workers=a.workers) as ex:
            futs = {}
            for item in todo:
                futs[ex.submit(L.download, item[2], L.target_path(LC_CACHE, item[2]))] = item
            for f in as_completed(futs):
                try:
                    f.result(); done += 1
                except Exception as exc:
                    failed.append([futs[f][0], futs[f][1], str(exc)[:100]])
                if done and done % 1000 == 0:
                    print(f"downloaded {done}/{len(todo)}", flush=True)
                if time.time() > deadline:
                    for g in futs:
                        g.cancel()
                    break
    counts = {}
    for s in sig:
        key = f"{s['label']}|{s['split']}"
        counts[key] = counts.get(key, 0) + 1
    json.dump(dict(version=1, generatedAt=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                   source=f"ExoFOP TOI list {CATALOG.name}; labels = TFOPWG disposition (CP, KP -> PLANET; FP, FA -> FALSE_ALARM)",
                   counts=counts, signals=sig, downloaded=done, failed=failed[:200], missingBefore=len(todo)),
              open(OUT, "w"), indent=1)
    print(f"{len(sig)} signals ({counts}); light curves missing {len(todo)}, downloaded {done}, failed {len(failed)}")


if __name__ == "__main__":
    main()
