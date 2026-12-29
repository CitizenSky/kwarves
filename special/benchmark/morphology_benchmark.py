#!/usr/bin/env python3
"""Morphology check on the benchmark signals of the evidence validation (read only; rules fixed in README.md).

  python morphology_benchmark.py OUT_DIR [--workers 3]
  python morphology_benchmark.py OUT_DIR --evaluate

Takes the scored signals of evidence_benchmark.py (results/evidence_2026-12-28 or EVIDENCE_DIR), runs
photometry_v3.assess again on the same native light curves (for the refined ephemeris and the secondary search),
then morphology.check. Evaluation: full score with the morphology points (PASS = +10) against the score without,
FAILED per class, on the development set and on test + confirmation.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
EVIDENCE_DIR = os.environ.get("EVIDENCE_DIR", "/Users/koni/astro_projects/reports/benchmark/evidence_2026-12-28")


def star_params() -> dict[int, dict]:
    import pandas as pd
    t = pd.read_csv(os.path.join(REPO, "survey/data/targets.csv.gz"))
    return {int(r["tic"]): {"rstar": r["rstar"], "mstar": r["mstar"]} for r in t.to_dict("records")}


def one(path: str, out_dir: str, star: dict) -> tuple[int, str]:
    rec = json.load(open(path))
    out = os.path.join(out_dir, os.path.basename(path))
    if os.path.exists(out) or rec.get("status") != "OK":
        return rec["tic"], "skip"
    sys.path[:0] = [HERE, os.path.join(REPO, "main")]
    import reassess_v3 as R
    import evidence_benchmark as E
    import morphology as M
    t0 = time.time()
    try:
        products = []
        for f in E.native_files(rec["tic"]):
            try:
                products.append(R.load_product(f, rec["tic"]))
            except Exception:
                pass
        chosen = {}
        for p in products:
            rank = R.product_rank(p)
            if p["sector"] not in chosen or rank < chosen[p["sector"]][0]:
                chosen[p["sector"]] = (rank, p)
        products = [v[1] for _, v in sorted(chosen.items())]
        m = R.assess(products, rec["period"], rec["epoch"], rec["duration"])
        rec["morphology"] = M.check(products, m, star or {})
    except Exception as exc:
        rec["morphology"] = {"status": "ERROR", "error": str(exc)[:160]}
    rec["morphologySeconds"] = round(time.time() - t0, 1)
    json.dump(rec, open(out, "w"), default=lambda x: x.item() if hasattr(x, "item") else str(x))
    return rec["tic"], rec["morphology"]["status"]


def evaluate(out_dir: str) -> dict:
    sys.path.insert(0, HERE)
    import evidence_benchmark as E
    rows = [json.load(open(f)) for f in glob.glob(os.path.join(out_dir, "TIC_*.json"))]
    for r in rows:
        r["scoreMorph"] = r["score"] + (10 if r["morphology"].get("status") == "PASS" else 0)
    res = {}
    for name, keep in (("dev", ("dev",)), ("testConfirm", ("test", "confirm"))):
        sub = [r for r in rows if r["split"] in keep]
        pos = [r for r in sub if r["real"]]; neg = [r for r in sub if not r["real"]]
        st = Counter((("PLANET" if r["real"] else r["label"]), r["morphology"].get("status")) for r in sub)
        res[name] = dict(planets=len(pos), falseAlarms=len(neg),
                         aucWithout=E.auc([r["score"] for r in pos], [r["score"] for r in neg]),
                         aucWith=E.auc([r["scoreMorph"] for r in pos], [r["scoreMorph"] for r in neg]),
                         status={f"{a}|{b}": n for (a, b), n in sorted(st.items())},
                         reasons=Counter(x for r in sub for x in r["morphology"].get("reasons", [])),
                         failedPlanets=[r["tic"] for r in pos if r["morphology"].get("status") == "FAILED"])
    tc = res["testConfirm"]
    eb_failed = tc["status"].get("EB|FAILED", 0)
    res["criteria"] = dict(aucHigher=tc["aucWith"] > tc["aucWithout"], atMostOnePlanetFailed=len(tc["failedPlanets"]) <= 1,
                           atLeastThreeEbFailed=eb_failed >= 3)
    res["verdict"] = "BESTÄTIGT" if all(res["criteria"].values()) else "NICHT BESTÄTIGT"
    return res


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("out_dir"); ap.add_argument("--workers", type=int, default=3); ap.add_argument("--evaluate", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    if a.evaluate:
        res = evaluate(a.out_dir)
        json.dump(res, open(os.path.join(a.out_dir, "evaluation.json"), "w"), indent=1, ensure_ascii=False, default=str)
        print(json.dumps(res, indent=1, ensure_ascii=False, default=str))
        return
    stars = star_params()
    files = sorted(glob.glob(os.path.join(EVIDENCE_DIR, "TIC_*.json")))
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        futs = [ex.submit(one, f, a.out_dir, stars.get(int(os.path.basename(f)[4:-5]))) for f in files]
        for i, f in enumerate(as_completed(futs), 1):
            tic, st = f.result()
            print(f"[{i}/{len(futs)}] TIC {tic}: {st}", flush=True)


if __name__ == "__main__":
    main()
