#!/usr/bin/env python3
"""Validate compare.py on benchmark stars with known class (read only).

  python validate.py BENCHMARK_RUN_DIR OUT_DIR [--per-class 5] [--workers 3]

For PLANET, EB, ACTIVE and CONTROL stars of special/benchmark (development set by default; --split test once, with the method frozen)
the strongest signal the survey search stored (relaxed run: period, epoch, duration) is compared with compare.py. A
planet star uses its signal at the known planet period if the search found one. Writes OUT_DIR/summary.json with the
best hypothesis, strength and caveats per star and a confusion table class x best hypothesis.
"""
from __future__ import annotations

import argparse, glob, json, os, sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.join(os.path.dirname(HERE), "benchmark")


def pick_signal(rec: dict, ref: dict):
    sigs = [s for s in rec.get("signals", []) if s.get("period") and s.get("epoch") and s.get("duration")]
    if not sigs:
        return None
    if ref["label"] == "PLANET":
        truth = [p["period"] for p in ref["truth"].get("PLANET", []) if p.get("period")]
        hit = [s for s in sigs if any(abs(s["period"] / tp - 1) < 0.01 for tp in truth)]
        if hit:
            return max(hit, key=lambda s: s.get("snr") or 0)
    return max(sigs, key=lambda s: s.get("snr") or 0)


def one(tic, sig, out_root):
    sys.path.insert(0, HERE)
    import compare as C
    out = os.path.join(out_root, f"TIC_{tic}")
    if os.path.exists(os.path.join(out, "hypotheses.json")):
        return tic, json.load(open(os.path.join(out, "hypotheses.json")))
    try:
        return tic, C.run(tic, sig["period"], sig["epoch"], sig["duration"], out, None)
    except BaseException as exc:
        return tic, {"error": str(exc)[:200]}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("run_dir"); ap.add_argument("out_dir"); ap.add_argument("--per-class", type=int, default=5)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--split", choices=("dev", "test"), default="dev",
                    help="test only once, with the method frozen after development")
    a = ap.parse_args(); os.makedirs(a.out_dir, exist_ok=True)
    ref = {s["tic"]: s for s in json.load(open(os.path.join(BENCH, "reference_set.json")))["stars"]}
    picks = defaultdict(list)
    for f in sorted(glob.glob(os.path.join(a.run_dir, "TIC_*.json"))):
        rec = json.load(open(f)); r = ref.get(int(rec["tic"]))
        if not r or r["split"] != a.split or len(picks[r["label"]]) >= a.per_class:
            continue
        sig = pick_signal(rec, r)
        if sig:
            picks[r["label"]].append((int(rec["tic"]), sig))
    jobs = [(t, s, c) for c, lst in picks.items() for t, s in lst]
    rows = []
    with ProcessPoolExecutor(a.workers) as ex:
        futs = {ex.submit(one, t, s, a.out_dir): (t, s, c) for t, s, c in jobs}
        for fu in as_completed(futs):
            t, s, c = futs[fu]; tic, rep = fu.result()
            v = rep.get("verdict", {})
            rows.append(dict(tic=tic, label=c, period=s["period"], best=v.get("best"), strength=v.get("strength"),
                             caveats=v.get("caveats"), delta_bic=v.get("delta_bic"), error=rep.get("error")))
            print(tic, c, v.get("best"), v.get("strength"), v.get("caveats"), rep.get("error", ""), flush=True)
    conf = Counter((r["label"], r["best"] if r["strength"] in ("stark", "positiv") else "unentschieden") for r in rows if not r["error"])
    json.dump(dict(rows=rows, confusion={f"{k[0]}|{k[1]}": v for k, v in conf.items()}), open(os.path.join(a.out_dir, "summary.json"), "w"), indent=1)
    print("Konfusion:", dict(conf))


if __name__ == "__main__":
    main()
