#!/usr/bin/env python3
"""Add the public DACE RV inventory (HARPS-N, HARPS, ESPRESSO) to the dashboard data.

Reads special/harpsn/dace_rv_inventory.json (special/harpsn/dace_rv_crossmatch.py) and writes
``daceRv`` to candidates-summary.json and the candidate-details files, then refreshes
``rvMeasurement`` (RV measurements available, no orbit fit). Evidence scores, matrix colours and
statuses stay untouched: archive RVs earn evidence only with an orbit fit matching the transit.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from publish_rv_feasibility import UNCHANGED_FIELDS
from rv_feasibility import rv_measurement_record, summary_view

ROOT = Path(__file__).resolve().parents[1]
DASHBOARD = ROOT / "dashboard"
INVENTORY = ROOT / "special" / "harpsn" / "dace_rv_inventory.json"


def dace_entry(record: dict[str, Any] | None) -> dict[str, Any]:
    """Per-candidate entry without a run time, so an unchanged archive leaves the files unchanged."""
    if not record:
        return {"status": "NO_PUBLIC_DACE_DATA", "evidencePoints": 0}
    return {
        "status": "IDENTITY_REVIEW" if record["identity"] != "MATCHED" else "RV_AVAILABLE" if record["rv"] else "SPECTRA_ONLY",
        "target": record["daceTarget"],
        "separationArcsec": record["separationArcsec"],
        "identity": record["identity"],
        "rv": record["rv"],
        "harpsnRvCount": record["harpsnRvCount"],
        "flags": record["flags"],
        "evidencePoints": 0,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dashboard", type=Path, default=DASHBOARD)
    parser.add_argument("--inventory", type=Path, default=INVENTORY)
    args = parser.parse_args(argv)
    if not args.inventory.is_file():
        print(f"no DACE inventory at {args.inventory} - nothing to publish")
        return 0
    inventory = json.loads(args.inventory.read_text(encoding="utf-8"))
    stars, generated = inventory.get("stars", {}), inventory.get("generated")
    summary_path = args.dashboard / "candidates-summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    candidates = summary["candidates"]
    before = [{field: c.get(field) for field in UNCHANGED_FIELDS} for c in candidates]
    counts: dict[str, int] = {}
    for candidate in candidates:
        path = args.dashboard / str(candidate.get("detailsPath") or f"candidate-details/TIC_{candidate['tic']}.json")
        detail = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
        entry = dace_entry(stars.get(str(candidate["tic"])))
        counts[entry["status"]] = counts.get(entry["status"], 0) + 1
        changed = detail.get("daceRv") != entry
        for target in (candidate, detail):
            target["daceRv"] = entry
            target["daceRvStatus"] = entry["status"]
        measurement = rv_measurement_record(candidate, detail)
        changed = changed or detail.get("rvMeasurement") != measurement
        detail["rvMeasurement"] = measurement
        candidate["rvMeasurement"] = summary_view("rvMeasurement", measurement)
        for target in (candidate, detail):
            target["rvMeasurementStatus"] = measurement["status"]
        if path.is_file() and changed:
            path.write_text(json.dumps(detail, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    after = [{field: c.get(field) for field in UNCHANGED_FIELDS} for c in candidates]
    if before != after:
        raise SystemExit("DACE RV fields must not change evidence scores or matrix fields.")
    summary.setdefault("summary", {})["daceRv"] = counts
    summary["summary"]["daceRvChecked"] = generated
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print("DACE RV:", ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
