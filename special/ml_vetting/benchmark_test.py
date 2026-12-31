#!/usr/bin/env python3
"""Independent test of the learned model on our own benchmark signals (pre-registered in README.md, read only).

  python benchmark_test.py FEATURE_DIR [--out results/benchmark_test_2026-12-31]

Model: HistGradientBoosting without the TOI-table stellar parameters (rstar, mstar, teff, tmag), hyperparameters as
chosen by train_evaluate.py, trained on all development TOI signals, isotonically calibrated on their out-of-fold
predictions. Test data: the signals of special/benchmark/results/evidence_2026-12-28 (labels from NASA ps, Prša 2022,
Fetherolf 2023 and control stars), features computed with extract_features.one; stars that are in the ML development
set are left out.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import extract_features as X  # noqa: E402
import train_evaluate as T  # noqa: E402

EVIDENCE = "/Users/koni/astro_projects/reports/benchmark/evidence_2026-12-28"
DROP = ("rstar", "mstar", "teff", "tmag")


def benchmark_signals(dev_tics: set[int]) -> list[dict]:
    import pandas as pd
    t = pd.read_csv(os.path.join(REPO, "survey/data/targets.csv.gz"), usecols=["tic", "rstar", "mstar", "teff", "tmag"])
    star = {int(r.tic): r for r in t.itertuples()}
    out = []
    for f in glob.glob(os.path.join(EVIDENCE, "TIC_*.json")):
        r = json.load(open(f))
        if r.get("status") != "OK" or r["tic"] in dev_tics:
            continue
        s = star.get(r["tic"])
        out.append(dict(toi=f"bench_{r['tic']}", tic=r["tic"], label="PLANET" if r["real"] else "FALSE_ALARM",
                        benchLabel=r["label"], split="benchmark", kDwarfSurvey=True, period=r["period"], epoch=r["epoch"],
                        duration=r["duration"], tmag=None if s is None else s.tmag, teff=None if s is None else s.teff,
                        rstar=None if s is None else s.rstar, mstar=None if s is None else s.mstar,
                        fullScoreBenchmark=r["score"]))
    return out


def main() -> None:
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.isotonic import IsotonicRegression
    from sklearn.metrics import roc_auc_score
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("feature_dir"); ap.add_argument("--out", default=os.path.join(HERE, "results/benchmark_test_2026-12-31"))
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    rows = T.load(a.feature_dir)
    dev = [r for r in rows if r["split"] == "dev"]
    sig = benchmark_signals({r["tic"] for r in dev})
    work = os.path.join(a.out, "features"); os.makedirs(work, exist_ok=True)
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        list(as_completed([ex.submit(X.one, s, work) for s in sig]))
    bench = [json.load(open(f)) for f in glob.glob(os.path.join(work, "*.json"))]
    bench = [b for b in bench if b.get("status") == "OK"]
    params = json.load(open(os.path.join(HERE, "results/ml_2026-12-31/evaluation.json")))["models"]["boosting"]["params"]
    T.NUMERIC = tuple(c for c in T.NUMERIC if c not in DROP)
    Xd, yd, gd, names, vocab = T.design(dev)
    Xb, yb, _, _, _ = T.design(bench, vocab)
    make = lambda: HistGradientBoostingClassifier(learning_rate=params[0], max_leaf_nodes=params[1], min_samples_leaf=params[2],
                                                  l2_regularization=params[3], max_iter=400, early_stopping=False, random_state=T.SEED)
    iso = IsotonicRegression(out_of_bounds="clip").fit(T.oof(make, Xd, yd, gd), yd)
    model = make().fit(Xd, yd)
    p = iso.predict(model.predict_proba(Xb)[:, 1])
    base = np.array([b["fullScoreBenchmark"] for b in bench])
    res = dict(signals=len(bench), planets=int(yb.sum()), classes={c: sum(1 for b in bench if b["benchLabel"] == c) for c in ("PLANET", "EB", "ACTIVE", "CONTROL")},
               aucModel=round(float(roc_auc_score(yb, p)), 4), aucToday=round(float(roc_auc_score(yb, base)), 4),
               planetsBelow05=int(((p < 0.5) & (yb == 1)).sum()), planetsBelow60Today=int(((base < 60) & (yb == 1)).sum()),
               perClass={c: dict(n=int(sum(1 for b in bench if b["benchLabel"] == c)),
                                 meanModel=round(float(np.mean([pi for pi, b in zip(p, bench) if b["benchLabel"] == c] or [np.nan])), 3),
                                 meanToday=round(float(np.mean([bi for bi, b in zip(base, bench) if b["benchLabel"] == c] or [np.nan])), 1))
                         for c in ("PLANET", "EB", "ACTIVE", "CONTROL")})
    res["criteria"] = dict(aucHigher=res["aucModel"] > res["aucToday"], planetsNotMoreLost=res["planetsBelow05"] <= res["planetsBelow60Today"])
    res["verdict"] = "BESTÄTIGT" if all(res["criteria"].values()) else "NICHT BESTÄTIGT"
    json.dump(res, open(os.path.join(a.out, "evaluation.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
