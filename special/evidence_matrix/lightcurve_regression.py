#!/usr/bin/env python3
"""Step 4 of the evidence matrix: three-class light-curve regression (planet / eclipsing binary / noise-systematics).

Rules fixed in special/evidence_matrix/README.md ("Schritt 4") before the run. Read only; writes results/ and a model
file. Labels from the TFOPWG disposition (CP/KP planet, FP eclipsing binary, FA noise), features from the production
code (special/ml_vetting/extract_features.py). Period, duration, depth, k, stellar parameters, centroid and all points
are left out: they belong to the prior or to separate evidence.

  python3 special/evidence_matrix/lightcurve_regression.py /Volumes/Astro/reports/ml_vetting/features_2026-12-31
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import pickle
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CLASSES = ('PLANET', 'EB', 'NOISE')
LABEL = {'CP': 'PLANET', 'KP': 'PLANET', 'FP': 'EB', 'FA': 'NOISE'}
NUMERIC = ('snr', 'detected_events', 'event_fraction', 'secondary_snr', 'f_dur', 't23_t14', 'rotation_power', 'n_sectors')
CATEGORICAL = ('odd_even', 'secondary', 'depth_status', 'sap_pdc', 'morph_status', 'val_activity', 'val_sector')
SEED = 20270102


def load(feature_dir: str) -> list[dict]:
    ref = {s['toi']: s for s in json.load(open(HERE.parents[0] / 'ml_vetting' / 'toi_reference.json'))['signals']}
    rows = []
    for f in glob.glob(os.path.join(feature_dir, 'TOI_*.json')):
        r = json.load(open(f))
        if r.get('status') != 'OK' or r['toi'] not in ref:
            continue
        d = ref[r['toi']]['disposition']
        if d in LABEL:
            rows.append({**r, 'cls': LABEL[d]})
    return rows


def features(r: dict) -> dict:
    f = dict(r['features'])
    cov, det = f.get('covered_events'), f.get('detected_events')
    f['event_fraction'] = det / cov if isinstance(cov, (int, float)) and cov else None
    return f


def design(rows: list[dict], vocab: dict | None = None):
    if vocab is None:
        vocab = {c: sorted({str(features(r).get(c)) for r in rows}) for c in CATEGORICAL}
    names = list(NUMERIC) + [f'{c}={v}' for c in CATEGORICAL for v in vocab[c]]
    X = np.full((len(rows), len(names)), np.nan)
    for i, r in enumerate(rows):
        f, j = features(r), 0
        for c in NUMERIC:
            v = f.get(c)
            X[i, j] = float(v) if isinstance(v, (int, float)) and v is not None and np.isfinite(v) else np.nan
            j += 1
        for c in CATEGORICAL:
            for v in vocab[c]:
                X[i, j] = 1.0 if str(f.get(c)) == v else 0.0
                j += 1
    y = np.array([CLASSES.index(r['cls']) for r in rows])
    g = np.array([r['tic'] for r in rows])
    return X, y, g, names, vocab


def model(C: float):
    from sklearn.impute import SimpleImputer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    return make_pipeline(SimpleImputer(strategy='median', add_indicator=True), StandardScaler(),
                         LogisticRegression(C=C, max_iter=5000))


def oof(C, X, y, g):
    from sklearn.model_selection import GroupKFold
    p = np.zeros((len(y), len(CLASSES)))
    for tr, te in GroupKFold(n_splits=5).split(X, y, g):
        m = model(C).fit(X[tr], y[tr])
        p[te] = m.predict_proba(X[te])
    return p


def ece(y, p, bins=10) -> float:
    edges = np.linspace(0, 1, bins + 1)
    total = 0.0
    for lo, hi in zip(edges, edges[1:]):
        m = (p >= lo) & ((p < hi) if hi < 1 else (p <= hi))
        if m.any():
            total += m.sum() / len(p) * abs(y[m].mean() - p[m].mean())
    return round(float(total), 4)


def evaluate(y, p, base_score, prior) -> dict:
    from sklearn.metrics import log_loss, roc_auc_score
    planet = (y == 0).astype(int)
    out = {'n': int(len(y)), 'perClass': {c: int((y == i).sum()) for i, c in enumerate(CLASSES)}}
    if len(set(planet)) == 2:
        out.update(aucPlanet=round(float(roc_auc_score(planet, p[:, 0])), 4),
                   aucPlanetToday=round(float(roc_auc_score(planet, base_score)), 4), ecePlanet=ece(planet, p[:, 0]))
    eb = (y == 1).astype(int)
    if len(set(eb)) == 2:
        out['aucEb'] = round(float(roc_auc_score(eb, p[:, 1])), 4)
    labels = list(range(len(CLASSES)))
    out['logLoss'] = round(float(log_loss(y, np.clip(p, 1e-9, 1), labels=labels)), 4)
    out['logLossClassShare'] = round(float(log_loss(y, np.tile(prior, (len(y), 1)), labels=labels)), 4)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('feature_dir')
    ap.add_argument('--out', default=str(HERE / 'results' / 'lightcurve_regression_2027-01-02'))
    a = ap.parse_args()
    from sklearn.metrics import log_loss
    rows = load(a.feature_dir)
    dev = [r for r in rows if r['split'] == 'dev']
    held = [r for r in rows if r['split'] in ('test', 'confirm')]
    Xd, yd, gd, names, vocab = design(dev)
    Xh, yh, _, _, _ = design(held, vocab)
    prior = np.bincount(yd, minlength=len(CLASSES)) / len(yd)
    scores = {C: log_loss(yd, oof(C, Xd, yd, gd), labels=list(range(len(CLASSES)))) for C in (0.01, 0.03, 0.1, 0.3, 1.0, 3.0)}
    best = min(scores, key=scores.get)
    m = model(best).fit(Xd, yd)
    ph = m.predict_proba(Xh)
    base = np.array([features(r).get('full_score') or 0.0 for r in held])
    kd = np.array([bool(r.get('kDwarfSurvey')) for r in held])
    res = {'signals': {'dev': len(dev), 'held': len(held), 'heldKDwarf': int(kd.sum())}, 'C': best,
           'cvLogLoss': {str(k): round(v, 4) for k, v in scores.items()}, 'trainingClassShare': prior.round(4).tolist(),
           'all': evaluate(yh, ph, base, prior), 'kDwarf': evaluate(yh[kd], ph[kd], base[kd], prior)}
    coef = m[-1].coef_
    res['coefficients'] = {c: sorted(((names[i] if i < len(names) else f'missing_{i - len(names)}', round(float(v), 3))
                                      for i, v in enumerate(coef[k])), key=lambda t: -abs(t[1]))[:12]
                           for k, c in enumerate(CLASSES)}
    al, kdw = res['all'], res['kDwarf']
    crit = {'aucGainAtLeast003': al['aucPlanet'] >= al['aucPlanetToday'] + 0.03,
            'kDwarfNotWorse': kdw.get('aucPlanet', 0) >= kdw.get('aucPlanetToday', 1),
            'eceAtMost005': al['ecePlanet'] <= 0.05,
            'logLossBetterThanClassShare': al['logLoss'] < al['logLossClassShare']}
    res.update(criteria=crit, verdict='ALS BELEG NUTZBAR (Schatten)' if all(crit.values()) else 'NICHT NUTZEN')
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'evaluation.json').write_text(json.dumps(res, indent=1, ensure_ascii=False) + '\n')
    with open(out / 'model.pkl', 'wb') as f:      # trained on the development set only
        pickle.dump({'model': m, 'vocab': vocab, 'names': names, 'classes': CLASSES, 'trainingClassShare': prior}, f)
    print(json.dumps({k: v for k, v in res.items() if k != 'coefficients'}, indent=1, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
