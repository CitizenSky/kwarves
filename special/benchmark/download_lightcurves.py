#!/usr/bin/env python3
"""Download TESS light curves of benchmark stars without local data (network, writes only the lightkurve cache).

  python download_lightcurves.py [--label PLANET] [--count 100] [--workers 3]

Takes the stars of one class in the order of reference_set.json (hash order, dev and test alike) and, for every star
without local light curves, downloads all SPOC, TESS-SPOC and QLP light curves from MAST with lightkurve into the
cache on the external disk "Astro" (/Volumes/Astro/lightkurve/cache), the same place deep_check.py and
run_benchmark.py read. Stops when `count` stars of the class have data. Afterwards run build_reference.py again.
"""
from __future__ import annotations

import argparse
import json
import os
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = "/Volumes/Astro/lightkurve/cache"
AUTHORS = ("SPOC", "TESS-SPOC", "QLP")


def download(tic: int) -> tuple[int, int, str]:
    import lightkurve as lk
    try:
        result = lk.search_lightcurve(f"TIC {tic}", mission="TESS")
        if len(result) == 0:
            return tic, 0, "no TESS light curves at MAST"
        keep = [i for i, a in enumerate(result.table["author"]) if str(a) in AUTHORS]
        result = result[keep]
        if len(result) == 0:
            return tic, 0, "no SPOC / TESS-SPOC / QLP light curves"
        files = result.download_all(download_dir=CACHE, quality_bitmask="none")
        return tic, len(files) if files is not None else 0, "ok"
    except Exception as exc:
        return tic, 0, str(exc)[:160]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--label", default="PLANET"); ap.add_argument("--count", type=int, default=100)
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    if not os.path.isdir(CACHE):
        raise SystemExit(f"{CACHE} not available (external disk 'Astro' not mounted?)")
    ref = json.load(open(os.path.join(HERE, "reference_set.json")))
    stars = [s for s in ref["stars"] if s["label"] == a.label]
    have = sum(s["local"] for s in stars)
    todo = [s["tic"] for s in stars if not s["local"]][: max(0, a.count - have)]
    print(f"{a.label}: {have} with local data, downloading {len(todo)}", flush=True)
    ok = 0
    with ThreadPoolExecutor(a.workers) as ex:
        for tic, n, status in ex.map(download, todo):
            ok += n > 0
            print(f"TIC {tic}: {n} files ({status})", flush=True)
    print(f"done: {ok} of {len(todo)} stars with new data", flush=True)


if __name__ == "__main__":
    main()
