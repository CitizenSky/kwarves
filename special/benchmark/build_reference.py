#!/usr/bin/env python3
"""Reference data set for the benchmark (read only, experimental).

  python build_reference.py [--pilot-per-class 10] [--per-class 100]

Classes come only from external catalogues (catalogs/SOURCES.md), never from our own pipeline:

  PLANET   host of a confirmed transiting planet (NASA Exoplanet Archive)
  EB       eclipsing binary (Prša et al. 2022)
  ACTIVE   periodic variable / spotted star (Fetherolf et al. 2023) with amplitude >= 1 ppt and 0.5 <= P <= 30 d
  CONTROL  target without a known planet, TOI, eclipsing binary or catalogued variability

A star in more than one class is AMBIGUOUS and left out. The split into development and test set is per star
(sha256 of "kwarves-benchmark-v1:<TIC>"), so injections into a star and all its signals stay in one set and the
thresholds are tuned on the development set only. Stars are ordered by the same hash, so the pilot and larger
samples are reproducible and nested (the pilot is part of every larger sample).
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
from datetime import datetime, timezone

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
CAT = os.path.join(HERE, "catalogs")
TARGETS = os.path.join(REPO, "survey/data/targets.csv.gz")
LOCAL = "/Users/koni/astro_projects/tess_fits/survey"
OUT = os.path.join(HERE, "reference_set.json")
SALT = "kwarves-benchmark-v1"
ACTIVE_MIN_AMP_PPM = 1000.0
ACTIVE_PERIOD = (0.5, 30.0)
CLASSES = ("PLANET", "EB", "ACTIVE", "CONTROL")


def star_hash(tic: int) -> int:
    return int(hashlib.sha256(f"{SALT}:{int(tic)}".encode()).hexdigest()[:12], 16)


def split_of(tic: int) -> str:
    """Development or test set, fixed per star."""
    return "dev" if star_hash(tic) % 2 == 0 else "test"


CACHE = "/Volumes/Astro/lightkurve/cache/mastDownload"


def local_stars() -> set[int]:
    """Stars with light curves in tess_fits/survey or in the lightkurve cache on the disk "Astro"."""
    out = set()
    for d in glob.glob(os.path.join(LOCAL, "TIC_*")):
        tail = d.rsplit("_", 1)[-1]
        if tail.isdigit() and glob.glob(os.path.join(d, "*.fits")):
            out.add(int(tail))
    for f in glob.glob(os.path.join(CACHE, "*", "*", "*.fits")):
        name = os.path.basename(f)
        if not ("_lc.fits" in name or "_llc.fits" in name):
            continue
        for part in name.replace("_", "-").split("-"):
            if len(part) == 16 and part.isdigit():
                out.add(int(part)); break
    return out


def build(pilot_per_class: int, per_class: int) -> dict:
    targets = pd.read_csv(TARGETS)
    tics = set(targets.tic.astype(int))
    planets = pd.read_csv(os.path.join(CAT, "nasa_ps_transiting_targets.csv"))
    ebs = pd.read_csv(os.path.join(CAT, "prsa2022_eb_targets.csv"))
    var = pd.read_csv(os.path.join(CAT, "fetherolf2023_var_targets.csv"))
    tois = pd.read_csv(os.path.join(CAT, "exofop_toi_targets.csv"))

    truth: dict[int, dict] = {}
    for tic, g in planets.groupby("tic"):
        truth.setdefault(int(tic), {})["PLANET"] = sorted(
            (dict(name=r.pl_name, period=float(r.pl_orbper), radiusEarth=None if pd.isna(r.pl_rade) else float(r.pl_rade))
             for r in g.itertuples() if pd.notna(r.pl_orbper)), key=lambda x: x["period"])
    for r in ebs.itertuples():
        truth.setdefault(int(r.TIC), {})["EB"] = [dict(period=None if pd.isna(r.Per) else float(r.Per), morph=None if pd.isna(r.Morph) else float(r.Morph))]
    active = var[(var.Amp >= ACTIVE_MIN_AMP_PPM) & var.Pvar.between(*ACTIVE_PERIOD)]
    for r in active.itertuples():
        truth.setdefault(int(r.TIC), {})["ACTIVE"] = [dict(period=float(r.Pvar), ampPpm=float(r.Amp))]
    variable_any = set(var.TIC.astype(int))     # also weak variables are excluded from the controls
    toi_any = set(tois["TIC ID"].astype(int))

    local = local_stars()
    rows = []
    for tic, classes in truth.items():
        label = next(iter(classes)) if len(classes) == 1 else "AMBIGUOUS"
        rows.append(dict(tic=tic, label=label, classes=sorted(classes), truth=classes, split=split_of(tic), local=tic in local))
    known = set(truth) | variable_any | toi_any
    for tic in sorted((tics & local) - known):      # controls: only stars with local light curves are needed
        rows.append(dict(tic=tic, label="CONTROL", classes=["CONTROL"], truth={}, split=split_of(tic), local=True))
    rows.sort(key=lambda r: star_hash(r["tic"]))

    def sample(n: int) -> list[int]:
        """n stars per class with local light curves, half dev and half test, in hash order."""
        out = []
        for c in CLASSES:
            for s in ("dev", "test"):
                out += [r["tic"] for r in rows if r["label"] == c and r["local"] and r["split"] == s][: n // 2]
        return out

    counts = {c: {"all": sum(r["label"] == c for r in rows), "local": sum(r["label"] == c and r["local"] for r in rows)}
              for c in CLASSES + ("AMBIGUOUS",)}
    # the pilot of version 1 (2026-12-25, results/pilot_2026-12-25_*) stays fixed; the larger sample contains it
    pilot = sample(pilot_per_class)
    if os.path.exists(OUT):
        old = json.load(open(OUT))
        if old.get("pilot"):
            pilot = old["pilot"]
    by_tic = {r["tic"]: r for r in rows}
    larger = sample(per_class)
    larger = pilot + [t for t in larger if t not in set(pilot)]
    missing = [t for t in pilot if t not in by_tic]
    if missing:
        raise SystemExit(f"pilot stars missing from the reference set: {missing}")
    return dict(version=2, salt=SALT, generatedAt=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                rules=dict(active=f"Fetherolf 2023 Amp >= {ACTIVE_MIN_AMP_PPM:.0f} ppm, {ACTIVE_PERIOD[0]} <= Pvar <= {ACTIVE_PERIOD[1]} d",
                           control="target with local light curves, not in NASA ps (transiting), Prša 2022, Fetherolf 2023 or the TOI list",
                           split="sha256(salt:TIC) even -> dev, odd -> test (per star)",
                           ambiguous="in more than one class; left out"),
                counts=counts, pilot=pilot, sample=larger, stars=rows)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--pilot-per-class", type=int, default=10)
    ap.add_argument("--per-class", type=int, default=100)
    a = ap.parse_args()
    ref = build(a.pilot_per_class, a.per_class)
    with open(OUT, "w") as f:
        json.dump(ref, f, indent=1, ensure_ascii=False)
    print("counts", json.dumps(ref["counts"]), "| pilot", len(ref["pilot"]), "| sample", len(ref["sample"]))


if __name__ == "__main__":
    main()
