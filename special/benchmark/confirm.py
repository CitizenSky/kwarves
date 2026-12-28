#!/usr/bin/env python3
"""Evaluate the pre-registered threshold rules once on the independent confirmation set (read only).

  python confirm.py RUN_DIR [--out RUN_DIR/confirmation.json]

RUN_DIR is a run of run_benchmark.py --set confirm --relaxed (signals below the SDE threshold kept). The rules and
the success criterion are fixed in README.md ("Bestätigungslauf") before the run and are not changed afterwards:

  BASE  survey 1.2.0 today: SNR >= 7, SDE >= 7, >= 3 transits
  A     SDE >= 5
  B     >= 4 transits
  C     SDE >= 5 and >= 4 transits
  D     as C, but periods >= 25 d need only >= 3 transits (at most one transit per sector)

A rule is confirmed when, compared with BASE on this set, it finds at least as many known planets at their period
and raises no more false alarms (EB, ACTIVE, CONTROL), and is better in at least one of the two.
"""
from __future__ import annotations

import argparse
import glob
import json
import os

import metrics as M

HERE = os.path.dirname(os.path.abspath(__file__))
LONG_PERIOD_DAYS = 25.0
RULES = {
    "BASE": dict(M.BASE),
    "A": dict(M.BASE, sde=5.0),
    "B": dict(M.BASE, events=4),
    "C": dict(M.BASE, sde=5.0, events=4),
    "D": dict(M.BASE, sde=5.0, events=4, longPeriod=LONG_PERIOD_DAYS, longEvents=3),
}


ORIGINAL_STATUS = M.signal_status       # unpatched survey decision (evaluate() swaps the module function)


def status_with_long_periods(s: dict, rule: dict) -> str:
    if rule.get("longPeriod") and (s.get("period") or 0) >= rule["longPeriod"]:
        return ORIGINAL_STATUS(s, dict(rule, events=rule["longEvents"]))
    return ORIGINAL_STATUS(s, rule)


def evaluate(records: dict, refs: dict, rule: dict) -> dict:
    M.signal_status = lambda s, r: status_with_long_periods(s, r) if r is rule else ORIGINAL_STATUS(s, r)
    try:
        result, _ = M.evaluate(records, refs, rule, None)
    finally:
        M.signal_status = ORIGINAL_STATUS
    return result


def verdict(base: dict, other: dict) -> str:
    not_worse = other["tp"] >= base["tp"] and other["fp"] <= base["fp"]
    better = other["tp"] > base["tp"] or other["fp"] < base["fp"]
    return "BESTÄTIGT" if not_worse and better else "GLEICH" if not_worse else "NICHT BESTÄTIGT"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("run_dir"); ap.add_argument("--out")
    a = ap.parse_args()
    conf = json.load(open(os.path.join(HERE, "confirmation_set.json")))
    refs = {r["tic"]: dict(r, split="confirm") for r in conf["stars"]}
    records = {}
    for f in glob.glob(os.path.join(a.run_dir, "TIC_*.json")):
        r = json.load(open(f)); records[int(r["tic"])] = r
    results = {name: evaluate(records, refs, rule) for name, rule in RULES.items()}
    out = dict(stars=len(records), counts=conf["counts"], longPeriodDays=LONG_PERIOD_DAYS,
               rules={k: {x: (list(v) if isinstance(v, tuple) else v) for x, v in r.items()} for k, r in RULES.items()},
               results=results, verdicts={k: verdict(results["BASE"], results[k]) for k in RULES if k != "BASE"})
    json.dump(out, open(a.out or os.path.join(a.run_dir, "confirmation.json"), "w"), indent=1, ensure_ascii=False)
    for k, r in results.items():
        print(f"{k:5} tp {r['tp']:3} fp {r['fp']:3} recall {r['recall']} precision {r['precision']} FAR {r['falseAlarmRate']}"
              + (f"  -> {out['verdicts'][k]}" if k != "BASE" else ""))


if __name__ == "__main__":
    main()
