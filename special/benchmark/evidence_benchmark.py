#!/usr/bin/env python3
"""Full evidence score (60 signal + 40 validation points) for benchmark signals, with the matrix code (read only).

  python evidence_benchmark.py OUT_DIR [--workers 3]            # measure, resumable (one file per star)
  python evidence_benchmark.py OUT_DIR --evaluate                # pre-registered evaluation (README.md)

For every benchmark star (sample 2026-12-26 and the confirmation set) the strongest signal that is a periodic
candidate under rule C (SDE >= 5, >= 4 transits) is scored exactly like a matrix candidate:
reassess_v3.load_product + photometry_v3.assess on the local SPOC/TESS-SPOC light curves with the signal's period,
epoch and duration (one product per sector, the matrix ranking), then the centroid and activity measurements of
survey/search (as validation_checks.measure does) and validation_checks.assess_with_checks for the full score.
Only here the archive lock for known planets (candidate_lifecycle.should_investigate) is skipped, because the
benchmark needs known planets. Database, matrix, dashboard and production scores are unchanged.
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
RUNS = {"sample": "/Users/koni/astro_projects/reports/benchmark/sample_2026-12-26",
        "confirm": "/Users/koni/astro_projects/reports/benchmark/confirm_2026-12-28"}
LOCAL = "/Users/koni/astro_projects/tess_fits/survey"
CACHE = "/Volumes/Astro/lightkurve/cache/mastDownload"
BANDS = ((0, 50), (50, 60), (60, 70), (70, 80), (80, 101))


def rule_c():
    import metrics as M
    return M, dict(M.BASE, sde=5.0, events=4)


def selections() -> list[dict]:
    """Primary rule-C candidate signal per star, with label, split and truth match."""
    M, rule = rule_c()
    ref = {r["tic"]: r for r in json.load(open(os.path.join(HERE, "reference_set.json")))["stars"]}
    conf = {r["tic"]: dict(r, split="confirm") for r in json.load(open(os.path.join(HERE, "confirmation_set.json")))["stars"]}
    out = []
    for name, refs in (("sample", ref), ("confirm", conf)):
        for f in sorted(glob.glob(os.path.join(RUNS[name], "TIC_*.json"))):
            rec = json.load(open(f)); tic = int(rec["tic"]); r = refs.get(tic)
            if not r or r["label"] not in ("PLANET", "EB", "ACTIVE", "CONTROL") or rec.get("status") in ("NO_DATA", "ERROR"):
                continue
            cands = [s for s in rec.get("signals", []) if M.signal_status(s, rule) == "CANDIDATE"]
            if not cands:
                continue
            s = max(cands, key=lambda x: x.get("snr") or 0)
            match = M.period_match(s["period"], r["truth"].get("PLANET", [])) if r["label"] == "PLANET" else None
            if r["label"] == "PLANET" and match != "MATCH":
                continue                      # candidate at another period of a planet star: truth unknown
            out.append(dict(tic=tic, label=r["label"], split=r["split"], set=name, real=r["label"] == "PLANET",
                            period=s["period"], epoch=s["epoch"], duration=s["duration"],
                            surveySignalScore=s.get("evidenceScore")))
    return out


def native_files(tic: int) -> list[str]:
    files = glob.glob(os.path.join(LOCAL, f"TIC_{tic}", "*.fits"))
    files += glob.glob(os.path.join(CACHE, "*", f"*{tic:016d}*", f"*{tic:016d}*.fits"))
    keep = [f for f in files if ("_lc.fits" in f) and "_qlp_" not in os.path.basename(f).lower()]
    return sorted(set(keep))


def score_one(sel: dict, out_dir: str) -> tuple[int, str]:
    out = os.path.join(out_dir, f"TIC_{sel['tic']}.json")
    if os.path.exists(out):
        return sel["tic"], "cached"
    sys.path[:0] = [os.path.join(REPO, "main"), os.path.join(REPO, "survey")]
    import reassess_v3 as R
    import search as S
    import validation_checks as V
    t0 = time.time()
    result = dict(sel)
    try:
        products, skipped = [], []
        for f in native_files(sel["tic"]):
            try:
                products.append(R.load_product(f, sel["tic"]))
            except Exception as exc:
                skipped.append([os.path.basename(f), str(exc)[:80]])
        chosen = {}
        for p in products:                    # one product per sector, as reassess_v3.worker
            rank = R.product_rank(p)
            if p["sector"] not in chosen or rank < chosen[p["sector"]][0]:
                chosen[p["sector"]] = (rank, p)
        products = [v[1] for _, v in sorted(chosen.items())]
        if not products:
            raise RuntimeError("no SPOC/TESS-SPOC light curve")
        m = R.assess(products, sel["period"], sel["epoch"], sel["duration"])
        # validation measurements as validation_checks.measure, on the same native files
        sp = []
        for f in native_files(sel["tic"]):
            try:
                sp.append(S.load_product(Path(f), sel["tic"]))
            except ValueError:
                continue
        flat = S.flatten(sp)
        depth = m.get("depth")
        record = dict(status="COMPLETE", hypothesis=V.hypothesis(m), activity=S.activity(sp),
                      centroid=S.centroid_shift(flat, sel["period"], sel["epoch"], sel["duration"],
                                                depth if depth and depth > 0 else None),
                      tessmag=next((p["tessmag"] for p in sp if p.get("tessmag") is not None), None),
                      sectors=sorted(p["sector"] for p in products))
        a = V.assess_with_checks(m, record)
        result.update(status="OK", score=a["score"], signalPoints=a["signalPoints"], validationPoints=a["validationPoints"],
                      validations={k: v["status"] for k, v in a["validations"].items()},
                      localSignalScore=a["localSignalScore"], reviewFlags=a["reviewFlags"],
                      policySha256=a["policySha256"], sectors=record["sectors"], skipped=skipped)
    except Exception as exc:
        result.update(status="ERROR", error=str(exc)[:200])
    result["runtimeSeconds"] = round(time.time() - t0, 1)
    with open(out, "w") as fh:
        json.dump(result, fh, default=lambda x: x.item() if hasattr(x, "item") else str(x))
    return sel["tic"], result["status"]


def auc(pos: list[float], neg: list[float]) -> float | None:
    if not pos or not neg:
        return None
    return round(sum((p > n) + 0.5 * (p == n) for p in pos for n in neg) / (len(pos) * len(neg)), 3)


def wilson(k: int, n: int, z: float = 1.96) -> list[float] | None:
    if n == 0:
        return None
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(max(0, c - h), 2), round(min(1, c + h), 2)]


def evaluate(out_dir: str) -> dict:
    rows = [json.load(open(f)) for f in glob.glob(os.path.join(out_dir, "TIC_*.json"))]
    ok = [r for r in rows if r.get("status") == "OK"]
    res = dict(signals=len(rows), scored=len(ok), errors=Counter(r.get("error", "")[:60] for r in rows if r.get("status") != "OK"))
    for name, sub in (("dev", [r for r in ok if r["split"] == "dev"]),
                      ("testConfirm", [r for r in ok if r["split"] in ("test", "confirm")])):
        pos = [r for r in sub if r["real"]]; neg = [r for r in sub if not r["real"]]
        bands = []
        for lo, hi in BANDS:
            b = [r for r in sub if lo <= r["score"] < hi]
            k = sum(r["real"] for r in b)
            bands.append(dict(band=f"{lo}-{min(hi, 100)}", n=len(b), real=k, share=round(k / len(b), 2) if b else None,
                              ci95=wilson(k, len(b)), falseAlarms={c: sum(1 for r in b if not r["real"] and r["label"] == c)
                                                                    for c in ("EB", "ACTIVE", "CONTROL")}))
        vals = defaultdict(Counter)
        for r in sub:
            for k, v in r["validations"].items():
                vals[k][("PLANET" if r["real"] else r["label"], v)] += 1
        res[name] = dict(planets=len(pos), falseAlarms=len(neg),
                         aucFull=auc([r["score"] for r in pos], [r["score"] for r in neg]),
                         aucSignal=auc([r["signalPoints"] for r in pos], [r["signalPoints"] for r in neg]),
                         bands=bands, validations={k: {f"{a}|{b}": n for (a, b), n in c.items()} for k, c in vals.items()})
    tc = res["testConfirm"]
    res["verdict"] = ("BESSER BEGRÜNDET" if tc["aucFull"] is not None and tc["aucSignal"] is not None
                      and tc["aucFull"] > tc["aucSignal"] else "NICHT BESSER")
    return res


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("out_dir"); ap.add_argument("--workers", type=int, default=3); ap.add_argument("--evaluate", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    if a.evaluate:
        res = evaluate(a.out_dir)
        json.dump(res, open(os.path.join(a.out_dir, "evaluation.json"), "w"), indent=1, ensure_ascii=False, default=str)
        print(json.dumps({k: res[k] for k in ("signals", "scored", "verdict")}, ensure_ascii=False))
        for name in ("dev", "testConfirm"):
            r = res[name]
            print(f"{name}: Planeten {r['planets']}, Fehlalarme {r['falseAlarms']}, AUC voll {r['aucFull']}, AUC Signal {r['aucSignal']}")
            for b in r["bands"]:
                print(f"  {b['band']:>7}: {b['real']}/{b['n']} echt {b['ci95']} Fehlalarme {b['falseAlarms']}")
        return
    sels = selections()
    print(f"{len(sels)} Signale: {Counter(s['label'] for s in sels)}", flush=True)
    done = 0
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        futs = [ex.submit(score_one, s, a.out_dir) for s in sels]
        for f in as_completed(futs):
            tic, st = f.result(); done += 1
            print(f"[{done}/{len(futs)}] TIC {tic}: {st}", flush=True)


if __name__ == "__main__":
    main()
