#!/usr/bin/env python3
"""Add the single-transit search results to the published dashboard data.

Writes ``singleTransitSearch`` / ``singleTransitSearchStatus`` to candidates-summary.json (compact) and the
candidate-details files (full record). Evidence scores, matrix fields and the hz label stay unchanged:
a lone transit is a follow-up target, not evidence. Without a results file nothing is changed.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from publish_earth_similarity import PROTECTED_FIELDS
from publish_rv_feasibility import DASHBOARD
from single_transit_search import DEFAULT_OUTPUT

DETECTIONS = {"SINGLE_TRANSIT", "DUO_TRANSIT", "MULTI_TRANSIT"}


def compact(record: dict[str, Any]) -> dict[str, Any]:
    lead = record.get("leadEvent") or {}
    period = record.get("period") or {}
    hz = record.get("hz") or {}
    events = record.get("events") or []
    return {
        "status": record["status"],
        "version": record.get("version"),
        "eventCount": len(events),
        "cleanEventCount": sum(1 for e in events if not e.get("flags")),
        "eventTimes": period.get("eventTimes") or ([lead["time"]] if lead else []),
        "depthPpm": round(lead["depth"] * 1e6) if lead.get("depth") is not None else None,
        "durationHours": round(lead["durationDays"] * 24, 1) if lead.get("durationDays") else None,
        "snr": round(lead["snr"], 1) if lead.get("snr") is not None else None,
        "planetRadiusEarth": round(lead["planetRadiusEarth"], 2) if lead.get("planetRadiusEarth") else None,
        "periodLowDays": period.get("lowDays"),
        "periodHighDays": period.get("highDays"),
        "periodFromDurationDays": period.get("fromDurationDays"),
        "aliases": [{k: a.get(k) for k in ("periodDays", "insolationEarth", "hzZone")} for a in (period.get("aliases") or [])[:6]],
        "hzProbabilityOptimistic": hz.get("optimistic"),
        "hzProbabilityConservative": hz.get("conservative"),
        "flags": record.get("flags") or [],
        "sectors": record.get("sectors") or [],
        # events of the periodic signal near a data gap (near_gap); review only, no evidence points
        "periodicEventGaps": ({k: (record.get("periodicEventGaps") or {}).get(k) for k in ("coveredEvents", "nearGapEvents")}
                              if record.get("periodicEventGaps") else None),
        "evidencePoints": 0,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dashboard", type=Path, default=DASHBOARD)
    parser.add_argument("--results", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args(argv)
    if not args.results.is_file():
        print(f"Single-transit search: no results at {args.results}, nothing published")
        return 0

    stars = json.loads(args.results.read_text(encoding="utf-8")).get("stars", {})
    summary_path = args.dashboard / "candidates-summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    candidates = summary["candidates"]
    before = [{field: c.get(field) for field in PROTECTED_FIELDS} for c in candidates]
    counts: dict[str, int] = {}
    for candidate in candidates:
        record = stars.get(str(candidate["tic"]))
        if not record:
            continue
        candidate["singleTransitSearch"] = compact(record)
        candidate["singleTransitSearchStatus"] = record["status"]
        counts[record["status"]] = counts.get(record["status"], 0) + 1
        detail_path = args.dashboard / str(candidate.get("detailsPath") or f"candidate-details/TIC_{candidate['tic']}.json")
        if detail_path.is_file():
            detail = json.loads(detail_path.read_text(encoding="utf-8"))
            detail["singleTransitSearch"] = {**compact(record), "record": record}
            detail["singleTransitSearchStatus"] = record["status"]
            detail_path.write_text(json.dumps(detail, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    after = [{field: c.get(field) for field in PROTECTED_FIELDS} for c in candidates]
    if before != after:
        raise SystemExit("Single-transit results must not change evidence scores, matrix fields or the hz label.")
    summary.setdefault("summary", {})["singleTransitSearch"] = counts
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print("Single-transit search published:", ", ".join(f"{k} {v}" for k, v in sorted(counts.items())) or "none")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
