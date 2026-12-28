#!/usr/bin/env python3
"""Independent confirmation set for threshold changes (experimental, writes only the lightkurve cache).

  python build_confirmation.py [--per-class 50] [--download] [--workers 6] [--budget-minutes 60]

Takes survey targets with a benchmark label (reference_set.json) that were in no earlier run: not in the pilot and
not in the 364-star sample, so neither the development nor the test half has seen them. Per class up to
`per_class` stars in hash order (EB: all 25 that exist). Light curves (SPOC 2-min and TESS-SPOC) are located in the
cached per-sector lists of main/tess_sector_lists.py and, with --download, fetched from the AWS copy of MAST (MAST
only if a file is missing there) into the lightkurve cache that run_benchmark.py reads. Stars without any light
curve in the lists stay out. Writes confirmation_set.json. Database, matrix and dashboard are unchanged.

The rules to be confirmed are fixed in README.md before the run ("Bestätigungslauf"); nothing is tuned here.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "main"))
import tess_sector_lists as L  # noqa: E402

CLASSES = ("PLANET", "EB", "ACTIVE", "CONTROL")
OUT = os.path.join(HERE, "confirmation_set.json")
LISTS = Path("/Volumes/Astro/tess_sector_lists")
LC_CACHE = Path("/Volumes/Astro/lightkurve/cache")


def independent_stars(ref: dict, targets: set[int]) -> dict[str, list[dict]]:
    """Labelled survey targets that no earlier benchmark run used, per class, in the reference hash order."""
    used = set(ref["sample"]) | set(ref["pilot"])
    out = {c: [] for c in CLASSES}
    for row in ref["stars"]:              # already sorted by the star hash in reference_set.json
        if row["label"] in out and row["tic"] in targets and row["tic"] not in used:
            out[row["label"]].append(row)
    return out


def choose(pool: dict[str, list[dict]], available: dict[int, dict[int, str]], per_class: int) -> dict[str, list[dict]]:
    return {c: [r for r in rows if available.get(r["tic"])][:per_class] for c, rows in pool.items()}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--per-class", type=int, default=50)
    ap.add_argument("--download", action="store_true")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--budget-minutes", type=float, default=60.0)
    a = ap.parse_args()
    import pandas as pd
    ref = json.load(open(os.path.join(HERE, "reference_set.json")))
    targets = set(pd.read_csv(os.path.join(REPO, "survey/data/targets.csv.gz")).tic.astype(int))
    pool = independent_stars(ref, targets)
    lists = L.load_lists(LISTS, time.time(), log=lambda m: None)      # cache only, no network
    tics = {r["tic"] for rows in pool.values() for r in rows}
    available = L.availability(lists, tics)
    chosen = choose(pool, available, a.per_class)
    local = L.local_sectors([LC_CACHE])
    todo = [(r["tic"], s, available[r["tic"]][s]) for rows in chosen.values() for r in rows
            for s in sorted(set(available[r["tic"]]) - local.get(r["tic"], set()))]
    print({c: len(v) for c, v in chosen.items()}, "| light curves missing locally:", len(todo), flush=True)
    done, failed = 0, []
    if a.download and todo:
        deadline = time.time() + a.budget_minutes * 60
        with ThreadPoolExecutor(max_workers=a.workers) as pool_ex:
            futures = {pool_ex.submit(L.download, uri, L.target_path(LC_CACHE, uri)): (tic, s) for tic, s, uri in todo}
            for fut in as_completed(futures):
                try:
                    fut.result(); done += 1
                except Exception as exc:
                    failed.append([*futures[fut], str(exc)[:120]])
                if done % 100 == 0:
                    print(f"downloaded {done}/{len(todo)}", flush=True)
                if time.time() > deadline:
                    for f in futures:
                        f.cancel()
                    break
    rows = [dict(r, sectorsAvailable=sorted(available[r["tic"]])) for c in CLASSES for r in chosen[c]]
    json.dump(dict(version=1, generatedAt=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                   source="reference_set.json labels; stars outside pilot and sample; SPOC/TESS-SPOC from the AWS copy",
                   counts={c: len(chosen[c]) for c in CLASSES}, confirm=[r["tic"] for r in rows], stars=rows,
                   downloaded=done, failed=failed), open(OUT, "w"), indent=1)
    print(f"written {OUT}: {len(rows)} stars, downloaded {done}, failed {len(failed)}", flush=True)


if __name__ == "__main__":
    main()
