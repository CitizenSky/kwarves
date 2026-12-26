#!/usr/bin/env python3
"""Benchmark metrics, ablation and threshold tuning for the survey search (read only, experimental).

  python metrics.py RUN_DIR [--out RUN_DIR/metrics.json]

A star counts as "positive" when the search calls it a planet candidate: a periodic CANDIDATE signal or a
SINGLE_TRANSIT_CANDIDATE. For a PLANET star the positive is a true detection only when a CANDIDATE period matches a
known planet (ratio within 1 %; twice or half the period is counted separately as ALIAS). Every positive of an EB,
ACTIVE or CONTROL star is a false alarm. Recall, precision and F1 depend on the mix of classes in the sample
(here equal numbers), so the false alarm rate per class is reported as well.

Ablation: the signal decision of survey/search.vet is recomputed from the stored fields with one check switched
off (severe flags) or switched on as a veto (review flags that do not veto today), so the search does not run
again. Threshold tuning uses the development set only; the chosen rule is then applied once to the test set.
Signals below the detection thresholds are not stored, so thresholds can only be raised, not lowered.
"""
from __future__ import annotations

import argparse
import glob
import itertools
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SEVERE = ("ODD_EVEN_REVIEW", "SECONDARY_REVIEW", "TOO_LARGE_FOR_PLANET", "SATURATED_STAR", "CENTROID_SHIFT_REVIEW")
EXTRA = ("DEPTH_VARIATION_REVIEW", "ONLY_TWO_TRANSITS", "SAP_PDCSAP_NOT_AVAILABLE", "PERIOD_SEARCH_BOUNDARY")
BASE = dict(snr=7.0, events=3, radius=22.0, sde=7.0, severe=SEVERE, extra=(), singles=False)


def period_match(p: float, truths: list[dict]) -> str | None:
    for t in truths:
        tp = t.get("period")
        if not tp: continue
        if abs(p / tp - 1) < 0.01: return "MATCH"
        if any(abs(p / (tp * k) - 1) < 0.01 for k in (0.5, 2.0, 1 / 3, 3.0)): return "ALIAS"
    return None


def signal_status(s: dict, rule: dict) -> str:
    """survey/search.vet decision with the rule's thresholds and vetoes."""
    flags = set(s.get("flags") or [])
    if s.get("planetRadiusEarth") and s["planetRadiusEarth"] > rule["radius"]:
        flags.add("TOO_LARGE_FOR_PLANET")
    elif rule["radius"] != BASE["radius"]:
        flags.discard("TOO_LARGE_FOR_PLANET")
    established = (s.get("snr") or 0) >= rule["snr"] and (s.get("detectedEvents") or 0) >= rule["events"] \
        and (s.get("sde") or 0) >= rule["sde"]
    veto = flags & (set(rule["severe"]) | set(rule["extra"]))
    return "CANDIDATE" if established and not veto else "REVIEW" if established else "WEAK"


def star_outcome(rec: dict, ref: dict, rule: dict) -> dict:
    label, truth = ref["label"], ref["truth"].get("PLANET", [])
    sigs = [dict(period=s["period"], status=signal_status(s, rule)) for s in rec.get("signals", [])]
    single = (rec.get("singleTransit") or {}).get("status") in ("SINGLE_TRANSIT", "DUO_TRANSIT", "MULTI_TRANSIT") \
        and "TOO_LARGE_FOR_PLANET" not in ((rec.get("singleTransit") or {}).get("flags") or []) \
        and "SATURATED_STAR" not in (rec.get("flags") or [])
    cands = [s for s in sigs if s["status"] == "CANDIDATE"]
    # the pipeline imports periodic candidates; pure single-transit events go to a separate review, so they count
    # as positive only with rule["singles"]
    positive = bool(cands) or (single and rule["singles"])
    match = None
    if label == "PLANET":
        kinds = [period_match(s["period"], truth) for s in cands]
        match = "MATCH" if "MATCH" in kinds else "ALIAS" if "ALIAS" in kinds else None
        # any signal of the search (also REVIEW) at the planet period: found, but vetoed
        found_any = [period_match(s["period"], truth) for s in sigs]
        vetoed = match is None and ("MATCH" in found_any or "ALIAS" in found_any)
    else:
        vetoed = False
    return dict(tic=rec["tic"], label=label, split=ref["split"], positive=positive, single=single, match=match, vetoed=vetoed,
                status=rec.get("status"), noData=rec.get("status") in ("NO_DATA", "ERROR"))


def scores(outcomes: list[dict]) -> dict:
    rows = [o for o in outcomes if not o["noData"]]
    planets = [o for o in rows if o["label"] == "PLANET"]
    tp = sum(o["match"] == "MATCH" for o in planets)
    alias = sum(o["match"] == "ALIAS" for o in planets)
    wrong = sum(o["positive"] and o["match"] is None for o in planets)      # candidate at another period
    fp = sum(o["positive"] for o in rows if o["label"] != "PLANET")
    fn = len(planets) - tp
    precision = tp / (tp + fp) if tp + fp else None
    recall = tp / len(planets) if planets else None
    f1 = 2 * precision * recall / (precision + recall) if precision and recall else 0.0
    far = {c: (round(sum(o["positive"] for o in rows if o["label"] == c) / n, 3) if (n := sum(o["label"] == c for o in rows)) else None)
           for c in ("EB", "ACTIVE", "CONTROL")}
    return dict(stars=len(rows), planets=len(planets), tp=tp, alias=alias, planetWrongPeriod=wrong, fn=fn, fp=fp,
                vetoedPlanets=sum(o["vetoed"] for o in planets),
                precision=None if precision is None else round(precision, 3), recall=None if recall is None else round(recall, 3),
                f1=round(f1, 3), falseAlarmRate=far, noData=sum(o["noData"] for o in outcomes),
                singleTransitRate={c: (round(sum(o["single"] for o in rows if o["label"] == c) / n, 3) if (n := sum(o["label"] == c for o in rows)) else None)
                                   for c in ("PLANET", "EB", "ACTIVE", "CONTROL")})


def evaluate(records: dict, refs: dict, rule: dict, split: str | None) -> dict:
    out = [star_outcome(records[t], refs[t], rule) for t in records if t in refs and (split is None or refs[t]["split"] == split)]
    return scores(out), out


def ablation(records, refs, split):
    base, _ = evaluate(records, refs, BASE, split)
    rows = [dict(check="Basis (survey 1.2.0)", change="–", **_pick(base))]
    for f in SEVERE:
        r, _ = evaluate(records, refs, dict(BASE, severe=tuple(x for x in SEVERE if x != f)), split)
        rows.append(dict(check=f, change="Veto aus", **_pick(r)))
    for f in EXTRA:
        r, _ = evaluate(records, refs, dict(BASE, extra=(f,)), split)
        rows.append(dict(check=f, change="als Veto", **_pick(r)))
    for k, v in (("snr", 10.0), ("snr", 15.0), ("events", 4), ("sde", 5.0), ("sde", 3.0), ("sde", 0.0), ("singles", True)):
        r, _ = evaluate(records, refs, dict(BASE, **{k: v}), split)
        rows.append(dict(check=f"{k} ≥ {v}", change="strenger", **_pick(r)))
    return rows


def _pick(s):
    return {k: s[k] for k in ("tp", "fp", "fn", "precision", "recall", "f1", "falseAlarmRate")}


def tune(records, refs, relaxed=False):
    """Grid on the development set only; best F1, ties broken by fewer false alarms, then the base rule."""
    grid = []
    sdes = (7.0, 6.0, 5.0, 4.0, 3.0, 2.0, 0.0) if relaxed else (7.0,)
    for snr, ev, rad, sde, extra in itertools.product((7.0, 8.0, 10.0, 12.0, 15.0), (3, 4), (22.0, 15.0, 10.0), sdes,
                                                      ((), ("DEPTH_VARIATION_REVIEW",), ("ONLY_TWO_TRANSITS",))):
        rule = dict(BASE, snr=snr, events=ev, radius=rad, sde=sde, extra=extra)
        s, _ = evaluate(records, refs, rule, "dev")
        distance = (snr != 7.0) + (ev != 3) + (rad != 22.0) + (sde != 7.0) + bool(extra)
        grid.append((s["f1"], -s["fp"], -distance, rule, s))
    grid.sort(key=lambda g: (g[0], g[1], g[2]), reverse=True)
    best_rule, best_dev = grid[0][3], grid[0][4]
    test, _ = evaluate(records, refs, best_rule, "test")
    base_test, _ = evaluate(records, refs, BASE, "test")
    return dict(rule={k: (list(v) if isinstance(v, tuple) else v) for k, v in best_rule.items()},
                dev=best_dev, test=test, baseTest=base_test, gridSize=len(grid))


RADIUS_BINS = (0.7, 1.5, 2.5, 4.0)
PERIOD_BINS = (0.5, 10.0, 50.0, 200.0)


def injections(run_dir: str, refs: dict) -> dict | None:
    """Completeness of synthetic transits: found by the survey rule (CANDIDATE or REVIEW at the period, alias or
    single event) and kept as CANDIDATE at the period, per set and per radius / period bin."""
    files = glob.glob(os.path.join(run_dir, "inject", "trial_*.json"))
    if not files:
        return None
    trials = [json.load(open(f)) for f in files]
    trials = [t for t in trials if t.get("status") != "NO_DATA" and t.get("transitsInData", 0) > 0]

    def frac(rows):
        n = len(rows)
        return dict(trials=n, found=round(sum(r["recovered"] != "NONE" for r in rows) / n, 3) if n else None,
                    candidate=round(sum(bool(r.get("candidateAtPeriod")) for r in rows) / n, 3) if n else None)
    out = dict(all=frac(trials))
    for s in ("dev", "test"):
        out[s] = frac([t for t in trials if refs.get(t["tic"], {}).get("split") == s])
    cells = []
    for (r0, r1), (p0, p1) in itertools.product(zip(RADIUS_BINS, RADIUS_BINS[1:]), zip(PERIOD_BINS, PERIOD_BINS[1:])):
        rows = [t for t in trials if r0 <= t["radiusEarth"] < r1 and p0 <= t["periodDays"] < p1]
        cells.append(dict(radius=[r0, r1], period=[p0, p1], **frac(rows)))
    out["cells"] = cells
    out["withoutTransitInData"] = len(files) - len(trials)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("run_dir"); ap.add_argument("--out")
    a = ap.parse_args()
    ref = json.load(open(os.path.join(HERE, "reference_set.json")))
    refs = {r["tic"]: r for r in ref["stars"]}
    records = {}
    for f in glob.glob(os.path.join(a.run_dir, "TIC_*.json")):
        r = json.load(open(f)); records[int(r["tic"])] = r
    run = json.load(open(os.path.join(a.run_dir, "run.json")))
    result = dict(run=run, reference=dict(version=ref["version"], generatedAt=ref["generatedAt"], rules=ref["rules"]),
                  stars=len(records))
    for split in ("dev", "test", None):
        s, out = evaluate(records, refs, BASE, split)
        result[split or "all"] = s
        if split is None:
            result["perStar"] = out
    result["ablationDev"] = ablation(records, refs, "dev")
    result["tuning"] = tune(records, refs, bool(run.get("relaxedSde")))
    result["injections"] = injections(a.run_dir, refs)
    rt = [r.get("benchmark", {}).get("runtimeSeconds") for r in records.values()]
    rt = sorted(x for x in rt if x is not None)
    result["runtimeSeconds"] = dict(median=rt[len(rt) // 2] if rt else None, max=rt[-1] if rt else None, total=round(sum(rt), 1))
    out = a.out or os.path.join(a.run_dir, "metrics.json")
    json.dump(result, open(out, "w"), indent=1, ensure_ascii=False)
    print(json.dumps({k: result[k] for k in ("dev", "test", "all")}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
