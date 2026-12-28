#!/usr/bin/env python3
"""QLP light curves of the benchmark sample from the AWS copy of MAST (experimental, writes only the lightkurve cache).

  python qlp_download.py [--set sample] [--sectors 1-98] [--workers 16]

QLP files sit at a fixed path per star and sector in the AWS bucket (mast/hlsp/qlp/sNNNN/<TIC as 4x4 digits>/
hlsp_qlp_tess_ffi_sNNNN-<TIC 16 digits>_tess_v01_llc.fits), so no MAST query is needed: every star-sector pair is
probed and existing files are downloaded into the lightkurve cache layout that run_benchmark.py reads
(mastDownload/HLSP/<stem>/<file>). Files already present are skipped. Database, matrix and dashboard are unchanged.
Purpose: measure how reliable the unchanged survey search is on QLP data alone (run_benchmark.py --provider QLP).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "main"))
import tess_sector_lists as L  # noqa: E402

LC_CACHE = Path("/Volumes/Astro/lightkurve/cache")


def qlp_name(tic: int, sector: int) -> str:
    return f"hlsp_qlp_tess_ffi_s{sector:04d}-{tic:016d}_tess_v01_llc.fits"


def qlp_key(tic: int, sector: int) -> str:
    d = f"{tic:016d}"
    return f"mast/hlsp/qlp/s{sector:04d}/{d[0:4]}/{d[4:8]}/{d[8:12]}/{d[12:16]}/{qlp_name(tic, sector)}"


def qlp_path(tic: int, sector: int) -> Path:
    name = qlp_name(tic, sector)
    return LC_CACHE / "mastDownload" / "HLSP" / name[: -len(".fits")] / name


def fetch_one(tic: int, sector: int) -> str:
    path = qlp_path(tic, sector)
    if path.exists():
        return "present"
    try:
        data = L.fetch(L.AWS + qlp_key(tic, sector), timeout=60)
    except urllib.error.HTTPError as exc:
        return "absent" if exc.code in (403, 404) else f"error {exc.code}"
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return f"error {exc}"
    if not data.startswith(b"SIMPLE"):
        return "error not FITS"
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".part")
    tmp.write_bytes(data)
    tmp.replace(path)
    return "downloaded"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--set", default="sample")
    ap.add_argument("--sectors", default="1-98")
    ap.add_argument("--workers", type=int, default=16)
    a = ap.parse_args()
    ref = json.load(open(os.path.join(HERE, "reference_set.json")))
    first, last = (int(x) for x in a.sectors.split("-"))
    jobs = [(t, s) for t in ref[a.set] for s in range(first, last + 1)]
    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        results = list(ex.map(lambda j: fetch_one(*j), jobs))
    counts: dict[str, int] = {}
    for r in results:
        key = r if not r.startswith("error") else "error"
        counts[key] = counts.get(key, 0) + 1
    stars = {t for (t, _), r in zip(jobs, results) if r in ("present", "downloaded")}
    print(json.dumps(dict(pairs=len(jobs), stars=len(ref[a.set]), starsWithQlp=len(stars), **counts)), flush=True)


if __name__ == "__main__":
    main()
