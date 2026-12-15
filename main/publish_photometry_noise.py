#!/usr/bin/env python3
"""Tmag and CDPP of every candidate star from the headers of its original TESS light curves.

- Tmag (TESSMAG, primary header): apparent brightness of the star in the TESS band.
- CDPP (Combined Differential Photometric Precision, LIGHTCURVE header): the effective noise of the light
  curve in ppm over 0.5, 1 and 2 hours, measured by SPOC per sector. TESS-SPOC full-frame products often give
  only the 2-hour value; the 1-hour value is then derived as CDPP_2h * sqrt(2) (white noise) and marked.
- Per star: median CDPP over all sectors (typical noise) and the best sector, median CROWDSAP.

Writes special/catalogue/tic_photometry.json, read by dashboard/build_dashboard_data.py.

  python3 main/publish_photometry_noise.py [--inventory RUN/original_inventory.json] [--workers 8]
"""
from __future__ import annotations

# ---- Überblick (deutsch) ------------------------------------------------------------
# Liest für jeden Kandidaten aus den Köpfen seiner Original-Lichtkurven die TESS-Helligkeit (Tmag) und das
# tatsächliche Messrauschen (CDPP, in ppm über 0,5/1/2 Stunden, je Sektor von SPOC gemessen). Fehlt der
# 1-h-Wert (häufig bei TESS-SPOC-Vollbilddaten), wird er aus dem 2-h-Wert abgeleitet (× √2) und gekennzeichnet.
# Ergebnis: special/catalogue/tic_photometry.json, das Dashboard zeigt daraus Tmag, CDPP und das erwartete SNR.
# --------------------------------------------------------------------------------------

import argparse
import json
import math
import statistics
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from astropy.io import fits

SCRIPTS = Path(__file__).resolve().parents[1]
ROOT = SCRIPTS.parent
OUT = SCRIPTS / "special" / "catalogue" / "tic_photometry.json"


# [de] Neueste Inventur (Liste der Original-Lichtkurven je Stern) aus den Neubewertungsläufen.
def latest_inventory() -> Path:
    runs = sorted((ROOT / "reports" / "reassessment_v3").glob("*/original_inventory.json"), key=lambda p: p.stat().st_mtime)
    if not runs:
        raise SystemExit("no original_inventory.json found; run the reassessment first")
    return runs[-1]


def _number(value) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) and number > 0 else None


# [de] Liest Tmag, Sektor, CDPP (0,5/1/2 h) und CROWDSAP aus einer Lichtkurven-Datei.
def read_product(path: str) -> dict | None:
    try:
        with fits.open(path, memmap=False, lazy_load_hdus=True) as hdul:
            h0, h1 = hdul[0].header, hdul[1].header
    except (OSError, IndexError):
        return None
    cdpp = {key: _number(h1.get(f"CDPP{key}")) for key in ("0_5", "1_0", "2_0")}
    one = cdpp["1_0"]
    source = "SPOC_1H"
    if one is None and cdpp["2_0"]:
        one, source = cdpp["2_0"] * math.sqrt(2), "FROM_2H"
    elif one is None and cdpp["0_5"]:
        one, source = cdpp["0_5"] / math.sqrt(2), "FROM_0_5H"
    return {"sector": h0.get("SECTOR"), "tmag": _number(h0.get("TESSMAG")), "cdpp1h": one, "cdppSource": source,
            "cdpp0_5h": cdpp["0_5"], "cdpp2h": cdpp["2_0"], "crowdsap": _number(h1.get("CROWDSAP")),
            "product": "QLP" if "hlsp_qlp" in path else "TESS-SPOC" if "hlsp_tess-spoc" in path else "SPOC"}


# [de] Fasst alle Sektoren eines Sterns zusammen: Tmag, typisches (Median) und bestes CDPP, Quelle.
def star_record(paths: list[str]) -> dict:
    rows = [r for r in (read_product(p) for p in paths) if r]
    with_cdpp = [r for r in rows if r["cdpp1h"]]
    tmag = next((r["tmag"] for r in rows if r["tmag"]), None)
    return {"tmag": round(tmag, 3) if tmag else None,
            "cdpp1hMedianPpm": round(statistics.median(r["cdpp1h"] for r in with_cdpp), 1) if with_cdpp else None,
            "cdpp1hBestPpm": round(min(r["cdpp1h"] for r in with_cdpp), 1) if with_cdpp else None,
            "cdppDerived": any(r["cdppSource"] != "SPOC_1H" for r in with_cdpp),
            "crowdsapMedian": round(statistics.median(r["crowdsap"] for r in rows if r["crowdsap"]), 3) if any(r["crowdsap"] for r in rows) else None,
            "sectors": sorted(({k: (round(v, 1) if isinstance(v, float) else v) for k, v in r.items() if k != "tmag"} for r in rows),
                              key=lambda r: r["sector"] or 0)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--inventory", type=Path, default=None)
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args(argv)
    inventory = json.loads((args.inventory or latest_inventory()).read_text())
    with ThreadPoolExecutor(args.workers) as pool:
        records = dict(zip(inventory, pool.map(star_record, inventory.values())))
    stars = {tic: rec for tic, rec in sorted(records.items(), key=lambda x: int(x[0]))}
    payload = {"schema": 1, "generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
               "source": "TESS SPOC / TESS-SPOC light-curve headers (TESSMAG, CDPP0_5, CDPP1_0, CDPP2_0, CROWDSAP)",
               "stars": stars}
    OUT.write_text(json.dumps(payload, separators=(",", ":")) + "\n")
    missing_tmag = sum(1 for r in stars.values() if not r["tmag"])
    missing_cdpp = sum(1 for r in stars.values() if not r["cdpp1hMedianPpm"])
    print(f"photometry noise: {len(stars)} stars, without Tmag {missing_tmag}, without CDPP {missing_cdpp} -> {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
