#!/usr/bin/env python3
"""Morphology check with Gaia DR3 stellar parameters instead of TIC ones (pre-registered in README.md, read only).

  python gaia_stellar_benchmark.py [--morphology DIR] [--out FILE]

Re-classifies the stored shape fits of morphology_benchmark.py with main/morphology_check.classify, once with the TIC
radius and mass (must reproduce the stored result) and once with Gaia DR3 (main/gaia_stellar.radius_mass). Also reports,
for all survey targets that are matrix candidates, how often the TIC radius differs from Gaia by more than 20 %.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, os.path.join(REPO, "main")]
import evidence_benchmark as E  # noqa: E402
import gaia_stellar as GS  # noqa: E402
from morphology_check import classify  # noqa: E402

MORPH = "/Users/koni/astro_projects/reports/benchmark/morphology_2026-12-29"


def reclassify(rec: dict, star: dict) -> str:
    m = rec["morphology"]
    if m.get("status") == "ERROR" or m.get("t14Days") is None:
        return m.get("status")
    shape = {"depth": m["k"] ** 2, "t14": m["t14Days"], "t23_t14": m["t23_t14"], "dx": 0.0, "bins": 0}
    metrics = {"search": {"period": rec["period"], "epoch": rec["epoch"], "duration": rec["duration"]},
               "diagnostic_snr": m["signalSnr"], "secondary_search": [{"snr": m["secondarySnr"]}]}
    return classify(shape, metrics, star)["status"]


def evaluate(rows: list[dict], key: str) -> dict:
    out = {}
    for name, keep in (("dev", ("dev",)), ("testConfirm", ("test", "confirm"))):
        sub = [r for r in rows if r["split"] in keep]
        score = lambda r: r["score"] + (10 if r[key] == "PASS" else 0)
        pos = [score(r) for r in sub if r["real"]]; neg = [score(r) for r in sub if not r["real"]]
        out[name] = dict(auc=E.auc(pos, neg),
                         status={f"{a}|{b}": n for (a, b), n in sorted(Counter(("PLANET" if r["real"] else r["label"], r[key]) for r in sub).items())},
                         failedPlanets=[r["tic"] for r in sub if r["real"] and r[key] == "FAILED"])
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--morphology", default=MORPH); ap.add_argument("--out")
    a = ap.parse_args()
    import pandas as pd
    t = pd.read_csv(os.path.join(REPO, "survey/data/targets.csv.gz"), usecols=["tic", "rstar", "mstar", "gaiaDr3"], dtype={"gaiaDr3": "string"})  # 19-digit ids: never as float
    stars = {int(r.tic): r for r in t.itertuples()}
    rows = [json.load(open(f)) for f in glob.glob(os.path.join(a.morphology, "TIC_*.json"))]
    rows = [r for r in rows if r.get("morphology", {}).get("status") in ("PASS", "FAILED", "NOT_VALIDATED")]
    gaia = GS.lookup([int(stars[r["tic"]].gaiaDr3) for r in rows if r["tic"] in stars and pd.notna(stars[r["tic"]].gaiaDr3)])
    same, sources = 0, Counter()
    for r in rows:
        s = stars[r["tic"]]
        tic_star = {"rstar": s.rstar, "mstar": s.mstar}
        r["statusTic"] = reclassify(r, tic_star)
        same += r["statusTic"] == r["morphology"]["status"]
        g = GS.radius_mass(gaia.get(int(s.gaiaDr3)) if pd.notna(s.gaiaDr3) else None, s.rstar, s.mstar)
        sources[(g["radiusSource"], g["massSource"])] += 1
        r["statusGaia"] = reclassify(r, g)
        r["radiusTic"], r["radiusGaia"] = s.rstar, g["rstar"]
    tic, gai = evaluate(rows, "statusTic"), evaluate(rows, "statusGaia")
    tc_t, tc_g = tic["testConfirm"], gai["testConfirm"]
    criteria = dict(planetsNotMore=len(tc_g["failedPlanets"]) <= len(tc_t["failedPlanets"]),
                    ebsNotFewer=tc_g["status"].get("EB|FAILED", 0) >= tc_t["status"].get("EB|FAILED", 0),
                    aucAtLeast=tc_g["auc"] is not None and tc_g["auc"] >= 0.898)
    changed = [dict(tic=r["tic"], label="PLANET" if r["real"] else r["label"], tic_=r["statusTic"], gaia=r["statusGaia"],
                    radiusTic=r["radiusTic"], radiusGaia=r["radiusGaia"]) for r in rows if r["statusTic"] != r["statusGaia"]]
    # TIC versus Gaia radius for all matrix candidates (all are survey targets)
    cand = json.load(open(os.path.join(REPO, "dashboard/candidates-summary.json")))["candidates"]
    ctics = [int(c["tic"]) for c in cand if int(c["tic"]) in stars and pd.notna(stars[int(c["tic"])].gaiaDr3)]
    allg = GS.lookup([int(stars[t].gaiaDr3) for t in ctics])
    ratios = []
    for tic_ in ctics:
        s = stars[tic_]; g = allg.get(int(s.gaiaDr3)) or {}
        rg = g.get("radius_flame") or g.get("radius_gspphot")
        if rg and s.rstar and s.rstar > 0:
            ratios.append(s.rstar / rg)
    off = sum(1 for x in ratios if abs(x - 1) > 0.2)
    res = dict(reproducedTic=f"{same}/{len(rows)}", sources={f"{a}|{b}": n for (a, b), n in sources.items()},
               tic=tic, gaia=gai, criteria=criteria, verdict="BESTÄTIGT" if all(criteria.values()) else "NICHT BESTÄTIGT",
               changed=changed, candidatesWithGaiaRadius=len(ratios), candidatesTotal=len(cand),
               radiusOffBy20pct=off, radiusOffShare=round(off / len(ratios), 3) if ratios else None)
    if a.out:
        json.dump(res, open(a.out, "w"), indent=1, ensure_ascii=False, default=str)
    print(json.dumps(res, indent=1, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
