#!/usr/bin/env python3
"""Run the unchanged survey search (survey/search.py) on the benchmark stars (read only, experimental).

  python run_benchmark.py RUN_DIR [--set pilot|sample|confirm] [--workers 3]
  python run_benchmark.py RUN_DIR --inject N [--set pilot|sample] [--workers 3]

With --inject N: N synthetic transits, each into a CONTROL star of the set (round robin, dev and test alike),
drawn and injected with survey/injection_recovery.draw / inject (box transit, radius 0.7-4 R_earth log-uniform,
period 0.5-200 d log-uniform, impact 0-0.8) and scored with its recovered(); results in RUN_DIR/inject/.

Per star: the local light curves (one product per sector, SPOC before TESS-SPOC before QLP, the next one if a
product cannot be read), the star parameters from survey/data/targets.csv.gz, then search.search_products – the
same function the survey runs on GitHub Actions. The full record is written to RUN_DIR/TIC_<tic>.json with the
search version, the git commit, the runtime and the sectors that could not be read; a star with a file is
skipped, so a run can resume. RUN_DIR/run.json describes the run. Database, matrix and dashboard are unchanged.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import subprocess
import sys
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
SURVEY = os.path.join(REPO, "survey")
LOCAL = "/Users/koni/astro_projects/tess_fits/survey"
CACHE = "/Volumes/Astro/lightkurve/cache/mastDownload"   # lightkurve downloads (download_lightcurves.py)
PREFERENCE = {"SPOC": 0, "TESS-SPOC": 1, "QLP": 2}


def provider_of(name: str) -> str:
    name = name.lower()
    return "QLP" if "_qlp_" in name else "TESS-SPOC" if "tess-spoc" in name else "SPOC"


def sector_of(path: str) -> int | None:
    from astropy.io import fits
    try:
        return int(fits.getheader(path, 0).get("SECTOR"))
    except Exception:
        return None


def load_star(tic: int, star: dict, provider: str | None = None):
    sys.path.insert(0, SURVEY)
    import search as S
    by_sector = defaultdict(list)
    files = glob.glob(os.path.join(LOCAL, f"TIC_{tic}", "*.fits"))
    files += [f for f in glob.glob(os.path.join(CACHE, "*", f"*{tic:016d}*", f"*{tic:016d}*.fits"))
              if "_lc.fits" in f or "_llc.fits" in f]
    for f in sorted(files):
        if "_tp" in os.path.basename(f):
            continue
        if provider and provider_of(os.path.basename(f)) != provider:   # e.g. QLP only (qlp_download.py)
            continue
        by_sector[sector_of(f)].append(f)
    products, skipped = [], []
    for sector, files in sorted((k, v) for k, v in by_sector.items() if k is not None):
        for f in sorted(files, key=lambda f: PREFERENCE.get(provider_of(os.path.basename(f)), 9)):
            try:
                products.append(S.load_product(Path(f), tic, star.get("contratio")))
                break
            except Exception as exc:
                skipped.append(dict(sector=sector, product=os.path.basename(f), error=str(exc)[:120]))
    return products, skipped


def relax(on: bool) -> None:
    """Diagnostic mode: keep signals below the SDE threshold (SDE >= 0) so metrics.py can test any SDE threshold
    afterwards. The signal decision of vet() is unchanged; only the BLS stop rule on SDE is relaxed."""
    if on:
        sys.path.insert(0, SURVEY)
        import config as C
        C.DETECTION_SDE = 0.0


def run_star(tic: int, star: dict, out_dir: str, relaxed: bool = False, provider: str | None = None) -> tuple[int, str]:
    sys.path.insert(0, SURVEY)
    relax(relaxed)
    import search as S
    out = os.path.join(out_dir, f"TIC_{tic}.json")
    if os.path.exists(out):
        return tic, "cached"
    t0 = time.time()
    products, skipped = load_star(tic, star, provider)
    try:
        record = S.search_products(products, star)
        status = "ok"
    except Exception as exc:
        record, status = {"tic": tic, "status": "ERROR", "error": str(exc)[:300]}, "error"
    record["benchmark"] = dict(runtimeSeconds=round(time.time() - t0, 1), skippedProducts=skipped,
                               sectorsUsed=sorted(p["sector"] for p in products))
    with open(out, "w") as fh:
        json.dump(_clean(record), fh, ensure_ascii=False)
    return tic, status


def run_injection(k: int, tic: int, star: dict, out_dir: str) -> tuple[int, str]:
    """Trial k: one synthetic transit into star tic, the unchanged search, the survey's recovery rule."""
    import random
    sys.path.insert(0, SURVEY)
    import search as S
    import injection_recovery as IR
    out = os.path.join(out_dir, f"trial_{k:04d}.json")
    if os.path.exists(out):
        return k, "cached"
    t0 = time.time()
    rng = random.Random(f"kwarves-benchmark-inject-v1:{k}")
    trial = IR.draw(rng, star)
    products, skipped = load_star(tic, star)
    if not products:
        rec = dict(trial=k, tic=tic, status="NO_DATA")
    else:
        injected, times = IR.inject(products, trial)
        record = S.search_products(injected, star)
        label = IR.recovered(record, trial, times)
        cand = any(s["status"] == "CANDIDATE" and abs(s["period"] / trial["periodDays"] - 1) < 0.01 for s in record["signals"])
        rec = dict(trial=k, tic=tic, transitsInData=len(times), recovered=label, candidateAtPeriod=cand,
                   status=record["status"], signals=[{x: s.get(x) for x in ("period", "status", "snr", "sde", "detectedEvents", "flags")}
                                                       for s in record["signals"]],
                   runtimeSeconds=round(time.time() - t0, 1), **{x: trial[x] for x in trial})
    with open(out, "w") as fh:
        json.dump(_clean(rec), fh, ensure_ascii=False)
    return k, rec.get("recovered", rec["status"])


def _clean(v):
    if isinstance(v, dict): return {k: _clean(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)): return [_clean(x) for x in v]
    if hasattr(v, "item"): return v.item()
    if isinstance(v, float) and v != v: return None
    return v


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("run_dir"); ap.add_argument("--set", default="pilot", choices=("pilot", "sample", "confirm"))
    ap.add_argument("--workers", type=int, default=3); ap.add_argument("--inject", type=int, default=0)
    ap.add_argument("--relaxed", action="store_true", help="keep signals below the SDE threshold (diagnostic)")
    ap.add_argument("--provider", choices=("SPOC", "TESS-SPOC", "QLP"), help="use only this product (e.g. QLP)")
    a = ap.parse_args()
    os.makedirs(a.run_dir, exist_ok=True)
    import pandas as pd
    ref = json.load(open(os.path.join(HERE, "reference_set.json")))
    # confirm: independent stars of build_confirmation.py (in no earlier run), for the one-off confirmation run
    tics = json.load(open(os.path.join(HERE, "confirmation_set.json")))["confirm"] if a.set == "confirm" else ref[a.set]
    targets = pd.read_csv(os.path.join(SURVEY, "data/targets.csv.gz"))
    stars = {int(r["tic"]): r for r in targets[targets.tic.isin(tics)].to_dict("records")}
    sys.path.insert(0, SURVEY)
    import config as C
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True, text=True).stdout.strip()
    meta = dict(set=a.set, stars=len(tics), searchVersion=C.VERSION, commit=commit, referenceVersion=ref["version"],
                referenceGeneratedAt=ref["generatedAt"], startedAt=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                workers=a.workers, relaxedSde=a.relaxed, provider=a.provider)
    json.dump(meta, open(os.path.join(a.run_dir, "run.json"), "w"), indent=1)
    done = 0
    if a.inject:
        by_tic = {r["tic"]: r for r in ref["stars"]}
        controls = [t for t in tics if by_tic[t]["label"] == "CONTROL" and t in stars]
        inj_dir = os.path.join(a.run_dir, "inject"); os.makedirs(inj_dir, exist_ok=True)
        meta.update(inject=a.inject, injectStars=controls)
        json.dump(meta, open(os.path.join(a.run_dir, "run.json"), "w"), indent=1)
        jobs = [(k, controls[k % len(controls)]) for k in range(a.inject)]
        with ProcessPoolExecutor(max_workers=a.workers) as ex:
            futs = [ex.submit(run_injection, k, t, stars[t], inj_dir) for k, t in jobs]
            for f in as_completed(futs):
                k, st = f.result(); done += 1
                print(f"[{done}/{len(futs)}] trial {k}: {st}", flush=True)
        return
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        futs = [ex.submit(run_star, t, stars[t], a.run_dir, a.relaxed, a.provider) for t in tics if t in stars]
        for f in as_completed(futs):
            tic, st = f.result(); done += 1
            print(f"[{done}/{len(futs)}] TIC {tic}: {st}", flush=True)
    meta["finishedAt"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    json.dump(meta, open(os.path.join(a.run_dir, "run.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
