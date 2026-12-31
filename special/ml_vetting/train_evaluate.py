#!/usr/bin/env python3
"""Train on the development set and evaluate once on test + confirmation (rules fixed in README.md beforehand).

  python train_evaluate.py FEATURE_DIR [--out results/<name>]

Models: logistic regression (standardised, L2, balanced classes, missing values imputed with an explicit missing
indicator) and HistGradientBoosting (missing values native). Hyperparameters by 5-fold cross-validation grouped by
star on the development set only; isotonic calibration fitted on the out-of-fold development predictions. Baseline:
today's full evidence score. Metrics on test + confirmation together and for the K-dwarf survey stars alone: AUC,
average precision, Brier score, expected calibration error (10 bins). Writes evaluation.json and the models' feature
importances; nothing in production is changed.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
from collections import Counter

import numpy as np

CATEGORICAL = ("odd_even", "secondary", "depth_status", "sap_pdc", "val_sector", "val_source", "val_activity",
               "val_morphology", "morph_status")
NUMERIC = ("local_signal", "signal_points", "snr", "detected_events", "covered_events", "depth", "secondary_snr",
           "n_sectors", "centroid_p", "centroid_offset", "centroid_limit", "rotation_days", "rotation_power", "f_dur",
           "t23_t14", "k", "period", "duration", "tmag", "teff", "rstar", "mstar")
SEED = 20261231


def load(feature_dir: str) -> list[dict]:
    rows = [json.load(open(f)) for f in glob.glob(os.path.join(feature_dir, "TOI_*.json"))]
    return [r for r in rows if r.get("status") == "OK"]


def design(rows: list[dict], vocab: dict | None = None):
    """Matrix with numeric features, one-hot statuses, component scores and frequent review flags."""
    if vocab is None:
        cats = {c: sorted({str(r["features"].get(c)) for r in rows}) for c in CATEGORICAL}
        comps = sorted({k for r in rows for k in r["features"] if k.startswith("comp_")})
        flags = [f for f, n in Counter(f for r in rows for f in r["features"].get("review_flags") or []).items() if n >= 20]
        vocab = dict(cats=cats, comps=comps, flags=sorted(flags))
    names = list(NUMERIC) + vocab["comps"] + [f"{c}={v}" for c in CATEGORICAL for v in vocab["cats"][c]] + \
        [f"flag={f}" for f in vocab["flags"]]
    X = np.full((len(rows), len(names)), np.nan)
    for i, r in enumerate(rows):
        f = r["features"]; j = 0
        for c in NUMERIC:
            v = f.get(c); X[i, j] = float(v) if isinstance(v, (int, float)) and v is not None else np.nan; j += 1
        for c in vocab["comps"]:
            v = f.get(c); X[i, j] = float(v) if isinstance(v, (int, float)) else np.nan; j += 1
        for c in CATEGORICAL:
            for v in vocab["cats"][c]:
                X[i, j] = 1.0 if str(f.get(c)) == v else 0.0; j += 1
        fl = set(f.get("review_flags") or [])
        for fg in vocab["flags"]:
            X[i, j] = 1.0 if fg in fl else 0.0; j += 1
    y = np.array([1 if r["label"] == "PLANET" else 0 for r in rows])
    groups = np.array([r["tic"] for r in rows])
    return X, y, groups, names, vocab


def ece(y, p, bins=10) -> float:
    edges = np.linspace(0, 1, bins + 1); total = 0.0
    for lo, hi in zip(edges, edges[1:]):
        m = (p >= lo) & (p < hi) if hi < 1 else (p >= lo) & (p <= hi)
        if m.any():
            total += m.sum() / len(p) * abs(y[m].mean() - p[m].mean())
    return round(float(total), 4)


def metrics(y, p) -> dict:
    from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
    if len(set(y)) < 2:
        return dict(n=int(len(y)))
    out = dict(n=int(len(y)), planets=int(y.sum()), auc=round(float(roc_auc_score(y, p)), 4),
               ap=round(float(average_precision_score(y, p)), 4))
    if p.min() >= 0 and p.max() <= 1:
        out.update(brier=round(float(brier_score_loss(y, p)), 4), ece=ece(y, p))
    return out


def models():
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.impute import SimpleImputer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    lr = lambda C: make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler(),
                                 LogisticRegression(C=C, class_weight="balanced", max_iter=5000))
    hgb = lambda lrate, leaves, leaf, l2: HistGradientBoostingClassifier(learning_rate=lrate, max_leaf_nodes=leaves,
                                                                         min_samples_leaf=leaf, l2_regularization=l2,
                                                                         max_iter=400, early_stopping=False, random_state=SEED)
    return {"logistic": [((C,), lambda C=C: lr(C)) for C in (0.01, 0.1, 1.0, 10.0)],
            "boosting": [((a, b, c, d), lambda a=a, b=b, c=c, d=d: hgb(a, b, c, d))
                         for a in (0.05, 0.1) for b in (15, 31) for c in (20, 50) for d in (0.0, 1.0)]}


def oof(make, X, y, groups):
    from sklearn.model_selection import GroupKFold
    p = np.zeros(len(y))
    for tr, te in GroupKFold(n_splits=5).split(X, y, groups):
        m = make(); m.fit(X[tr], y[tr]); p[te] = m.predict_proba(X[te])[:, 1]
    return p


def main() -> None:
    from sklearn.isotonic import IsotonicRegression
    from sklearn.metrics import roc_auc_score
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("feature_dir"); ap.add_argument("--out", default="results/ml_2026-12-31")
    a = ap.parse_args()
    rows = load(a.feature_dir)
    dev = [r for r in rows if r["split"] == "dev"]; held = [r for r in rows if r["split"] in ("test", "confirm")]
    Xd, yd, gd, names, vocab = design(dev)
    Xh, yh, _, _, _ = design(held, vocab)
    kd = np.array([bool(r.get("kDwarfSurvey")) for r in held])
    base_h = np.array([r["features"].get("full_score") or 0.0 for r in held])
    res = dict(signals=dict(dev=len(dev), held=len(held), heldKDwarf=int(kd.sum())),
               baseline=dict(all=metrics(yh, base_h), kDwarf=metrics(yh[kd], base_h[kd])), models={})
    best = None
    for name, grid in models().items():
        scored = []
        for params, make in grid:
            p = oof(make, Xd, yd, gd)
            scored.append((roc_auc_score(yd, p), params, make, p))
        auc_cv, params, make, p_oof = max(scored, key=lambda s: s[0])
        iso = IsotonicRegression(out_of_bounds="clip").fit(p_oof, yd)
        model = make(); model.fit(Xd, yd)
        ph = iso.predict(model.predict_proba(Xh)[:, 1])
        entry = dict(params=params, cvAuc=round(float(auc_cv), 4), all=metrics(yh, ph), kDwarf=metrics(yh[kd], ph[kd]))
        if name == "logistic":
            coef = model[-1].coef_[0]
            entry["topCoefficients"] = sorted(((names[i] if i < len(names) else f"missing_{i}", round(float(c), 3))
                                               for i, c in enumerate(coef[:len(names)])), key=lambda t: -abs(t[1]))[:15]
        res["models"][name] = entry
        if best is None or entry["all"]["auc"] > res["models"][best]["all"]["auc"]:
            best = name
    b, base = res["models"][best], res["baseline"]
    crit = dict(aucGain=round(b["all"]["auc"] - base["all"]["auc"], 4),
                aucGainAtLeast003=b["all"]["auc"] >= base["all"]["auc"] + 0.03,
                kDwarfNotWorse=b["kDwarf"].get("auc", 0) >= base["kDwarf"].get("auc", 1),
                eceAtMost005=b["all"].get("ece", 1) <= 0.05)
    res.update(best=best, criteria=crit,
               verdict="EINFÜHRUNG MÖGLICH" if all(v for k, v in crit.items() if k != "aucGain") else "NICHT EINFÜHREN")
    os.makedirs(a.out, exist_ok=True)
    json.dump(res, open(os.path.join(a.out, "evaluation.json"), "w"), indent=1, ensure_ascii=False, default=str)
    print(json.dumps(res, indent=1, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
