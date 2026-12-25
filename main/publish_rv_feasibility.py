#!/usr/bin/env python3
"""Add RV feasibility and RV measurement status to the published dashboard data.

Writes ``rvFeasibility`` / ``rvFeasibilityStatus`` and ``rvMeasurement`` /
``rvMeasurementStatus`` to candidates-summary.json and every candidate-details file.
Evidence scores, matrix colours and method flags are left untouched: the predicted
wobble only guides follow-up, and measured RV earns evidence only once an orbit fit
matches the transit (see rv_feasibility.py).

Stellar mass and V magnitude come from special/catalogue/tic_stellar_parameters.json.
``--refresh-tic`` queries MAST for stars that are missing there.
"""

from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path
from typing import Any

from rv_feasibility import (STELLAR_CATALOGUE, is_false_positive, load_stellar_catalogue, number,
                            rv_feasibility_record, rv_measurement_record, summary_view)

ROOT = Path(__file__).resolve().parents[1]
DASHBOARD = ROOT / "dashboard"
UNCHANGED_FIELDS = ("evidenceScore", "localSignalScore", "multiMethodScore", "matrixColor", "matrixStatus",
                    "methodEvidenceFlags", "candidateAssessment", "vvtScore", "vvtStatus")


def refresh_catalogue(tics: list[int], path: Path = STELLAR_CATALOGUE) -> int:
    """Query MAST for stars missing in the catalogue file (or lacking TIC errors); returns their number."""
    from rv_feasibility_report import tic_stellar_values
    payload = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {"schema": 1, "stars": {}}
    # stars without the TIC errors (used for the HZ uncertainty, main/habitable_zone.py) are refetched once
    missing = [tic for tic in tics if "teff_err" not in payload["stars"].get(str(tic), {})]
    if not missing:
        return 0
    for tic, values in tic_stellar_values(missing, None).items():
        payload["stars"][str(tic)] = {key: values.get(key) for key in
                                      ("mstar", "vmag", "teff_err", "rad_err", "mass_err", "lumclass")}
    payload["stars"] = dict(sorted(payload["stars"].items(), key=lambda item: int(item[0])))
    payload["retrieved"] = date.today().isoformat()
    path.write_text(json.dumps(payload, indent=1) + "\n", encoding="utf-8")
    return len(missing)


def enrich(candidate: dict[str, Any], detail: dict[str, Any], stellar: dict[str, float | None]) -> None:
    feasibility = rv_feasibility_record(
        period=number(candidate.get("period")),
        rp=number(detail.get("radius", candidate.get("radius"))),
        mstar=stellar.get("mstar"),
        vmag=stellar.get("vmag"),
        false_positive=is_false_positive(candidate),
        dec=number(detail.get("decDeg", candidate.get("decDeg"))),
    )
    measurement = rv_measurement_record(candidate, detail)
    detail["rvFeasibility"] = feasibility
    detail["rvMeasurement"] = measurement
    candidate["rvFeasibility"] = summary_view("rvFeasibility", feasibility)
    candidate["rvMeasurement"] = summary_view("rvMeasurement", measurement)
    for target in (candidate, detail):
        target["rvFeasibilityStatus"] = feasibility["status"]
        target["rvMeasurementStatus"] = measurement["status"]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dashboard", type=Path, default=DASHBOARD)
    parser.add_argument("--refresh-tic", action="store_true", help="Missing stars from MAST nachladen.")
    args = parser.parse_args(argv)

    summary_path = args.dashboard / "candidates-summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    candidates = summary["candidates"]
    if args.refresh_tic:
        print(f"TIC catalogue: {refresh_catalogue([int(c['tic']) for c in candidates])} stars added")
    catalogue = load_stellar_catalogue()

    before = [{field: c.get(field) for field in UNCHANGED_FIELDS} for c in candidates]
    counts: dict[str, int] = {}
    for candidate in candidates:
        detail_path = args.dashboard / str(candidate.get("detailsPath") or f"candidate-details/TIC_{candidate['tic']}.json")
        detail = json.loads(detail_path.read_text(encoding="utf-8")) if detail_path.is_file() else {}
        enrich(candidate, detail, catalogue.get(int(candidate["tic"]), {}))
        counts[candidate["rvFeasibilityStatus"]] = counts.get(candidate["rvFeasibilityStatus"], 0) + 1
        if detail_path.is_file():
            detail_path.write_text(json.dumps(detail, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    after = [{field: c.get(field) for field in UNCHANGED_FIELDS} for c in candidates]
    if before != after:
        raise SystemExit("RV fields must not change evidence scores or matrix fields.")

    summary.setdefault("summary", {})["rvFeasibility"] = counts
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print("RV feasibility:", ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
