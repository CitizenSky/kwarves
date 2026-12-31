#!/usr/bin/env python3
"""Features of every labelled TOI signal, computed with the production code (read only, resumable).

  python extract_features.py OUT_DIR [--workers 3] [--limit N]

For each signal of toi_reference.json: the native products (SPOC / TESS-SPOC, one per sector as the matrix uses them),
photometry_v3.assess with the TOI ephemeris, the centroid and activity measurements of survey/search, the full
assessment of validation_checks.assess_with_checks and the morphology check (main/morphology_check.py) with the
stellar radius and mass of the TOI table. One JSON file per TOI in OUT_DIR. The archive lock for known planets is not
applied here (labelled known planets are the point). Database, matrix, scores and dashboard are unchanged.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
LOCAL = "/Users/koni/astro_projects/tess_fits/survey"
CACHE = "/Volumes/Astro/lightkurve/cache/mastDownload"


def native_files(tic: int) -> list[str]:
    import glob
    files = glob.glob(os.path.join(LOCAL, f"TIC_{tic}", "*.fits"))
    files += glob.glob(os.path.join(CACHE, "*", f"*{tic:016d}*", f"*{tic:016d}*.fits"))
    return sorted({f for f in files if "_lc.fits" in f and "_qlp_" not in os.path.basename(f).lower()})


def features(m: dict, a: dict, morph: dict, record: dict, sig: dict) -> dict:
    """Flat numeric/categorical features for the learning step (no label leakage: nothing from the TOI disposition)."""
    sec = max((float(r["snr"]) for r in m.get("secondary_search", []) if r.get("snr") is not None), default=0.0)
    c = record.get("centroid") or {}
    act = record.get("activity") or {}
    comp = m.get("score_components") or {}
    return {
        **{f"comp_{k}": v for k, v in comp.items()},
        "local_signal": m.get("evidence_score"), "full_score": a.get("score"), "signal_points": a.get("signalPoints"),
        "validation_points": a.get("validationPoints"), "snr": m.get("diagnostic_snr"),
        "detected_events": m.get("detected_events"), "covered_events": m.get("covered_events"),
        "depth": m.get("depth"), "secondary_snr": sec, "odd_even": m.get("odd_even_status"),
        "secondary": m.get("secondary_status"), "depth_status": m.get("depth_status"), "sap_pdc": m.get("sap_pdc_status"),
        "n_sectors": len(m.get("products") or []), "review_flags": sorted(set(m.get("review_flags") or [])),
        "val_sector": a["validations"]["sector_repeatability"]["status"],
        "val_source": a["validations"]["source_localization"]["status"],
        "val_activity": a["validations"]["activity_systematics"]["status"],
        "val_morphology": a["validations"]["morphology"]["status"],
        "centroid_p": c.get("permutationP"), "centroid_offset": c.get("offsetArcsec"), "centroid_limit": c.get("limitArcsec"),
        "rotation_days": act.get("rotationDays"), "rotation_power": act.get("power"),
        "morph_status": morph.get("status"), "f_dur": morph.get("f_dur"), "t23_t14": morph.get("t23_t14"), "k": morph.get("k"),
        "period": sig["period"], "duration": sig["duration"], "tmag": sig.get("tmag"), "teff": sig.get("teff"),
        "rstar": sig.get("rstar"), "mstar": sig.get("mstar"),
    }


def one(sig: dict, out_dir: str) -> tuple[str, str]:
    out = os.path.join(out_dir, f"TOI_{sig['toi']}.json")
    if os.path.exists(out):
        return sig["toi"], "cached"
    sys.path[:0] = [str(REPO / "main"), str(REPO / "survey")]
    import reassess_v3 as R
    import search as S
    import validation_checks as V
    import morphology_check as M
    t0 = time.time(); res = dict(sig)
    try:
        files = native_files(sig["tic"])
        chosen = {}
        for f in files:
            try:
                p = R.load_product(f, sig["tic"])
            except Exception:
                continue
            rank = R.product_rank(p)
            if p["sector"] not in chosen or rank < chosen[p["sector"]][0]:
                chosen[p["sector"]] = (rank, p)
        products = [v[1] for _, v in sorted(chosen.items())]
        if not products:
            raise RuntimeError("no SPOC/TESS-SPOC light curve")
        m = R.assess(products, sig["period"], sig["epoch"], sig["duration"])
        sp = []
        for f in files:
            try:
                sp.append(S.load_product(Path(f), sig["tic"]))
            except ValueError:
                pass
        flat = S.flatten(sp) if sp else []
        depth = m.get("depth")
        record = dict(status="COMPLETE", version=V.MEASUREMENT_VERSION, hypothesis=V.hypothesis(m),
                      activity=S.activity(sp) if sp else {},
                      centroid=S.centroid_shift(flat, sig["period"], sig["epoch"], sig["duration"],
                                                depth if depth and depth > 0 else None) if flat else {},
                      tessmag=sig.get("tmag"),
                      morphology={"version": M.MORPHOLOGY_VERSION, "star": {"rstar": sig.get("rstar"), "mstar": sig.get("mstar")},
                                  "shape": M.fit_shape(products, m["search"]["period"], m["search"]["epoch"], m["search"]["duration"])})
        a = V.assess_with_checks(m, record)
        morph = M.classify(record["morphology"]["shape"], m, record["morphology"]["star"])
        res.update(status="OK", features=features(m, a, morph, record, sig),
                   refined={k: m["search"][k] for k in ("period", "epoch", "duration")})
    except Exception as exc:
        res.update(status="ERROR", error=str(exc)[:200])
    res["seconds"] = round(time.time() - t0, 1)
    with open(out, "w") as fh:
        json.dump(res, fh, default=lambda x: x.item() if hasattr(x, "item") else str(x))
    return sig["toi"], res["status"]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("out_dir"); ap.add_argument("--workers", type=int, default=3); ap.add_argument("--limit", type=int)
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    sig = [s for s in json.load(open(HERE / "toi_reference.json"))["signals"] if s["sectorsAvailable"]]
    sig = sig[: a.limit] if a.limit else sig
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        futs = [ex.submit(one, s, a.out_dir) for s in sig]
        for i, f in enumerate(as_completed(futs), 1):
            toi, st = f.result()
            if i % 50 == 0 or st == "ERROR":
                print(f"[{i}/{len(futs)}] TOI {toi}: {st}", flush=True)


if __name__ == "__main__":
    main()
