#!/usr/bin/env python3
"""Publish the K-dwarf survey detections to the dashboard (dashboard/survey-detections.json).

Input is the survey export (survey/run_survey.py export -> survey/data/detections.json). Each
detection becomes one entry with the star, the strongest signal, HZ class (TIC mass, shared
definition in habitable_zone.py), Earth similarity and the single-transit result.

Survey detections are new and not yet vetted by the native reassessment chain, so they are kept
out of candidates-summary.json: the release QC requires a native v3 reassessment and light-curve
image for every entry there. Stars that already have a matrix candidate are left out here. A
detection carries no evidence points; it is a target for follow-up.
"""
from __future__ import annotations

import argparse
import json
import math
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from earth_similarity import earth_similarity_record
from habitable_zone import hz_borderline, hz_class, insolation_for_period

SCRIPTS = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = SCRIPTS / "survey" / "data" / "detections.json"
DEFAULT_OUTPUT = SCRIPTS / "dashboard" / "survey-detections.json"
SUMMARY = SCRIPTS / "dashboard" / "candidates-summary.json"
STATUS_ORDER = {"CANDIDATE": 0, "SINGLE_TRANSIT_CANDIDATE": 1, "REVIEW": 2}
SIGNAL_FIELDS = ("status", "period", "epoch", "duration", "depth", "depthError", "snr", "sde", "coveredEvents",
                 "detectedEvents", "planetRadiusEarth", "insolationEarth", "oddEven", "secondary", "depthStability",
                 "sapPdc", "flags", "evidenceScore")


def _number(value: Any) -> float | None:
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def primary_signal(signals: list[dict]) -> dict | None:
    """Strongest periodic signal: a CANDIDATE first, then REVIEW, then anything else; by SNR within."""
    ranked = sorted(signals or [], key=lambda s: ({"CANDIDATE": 0, "REVIEW": 1}.get(s.get("status"), 2),
                                                  -(_number(s.get("snr")) or 0)))
    return ranked[0] if ranked else None


def entry_for(detection: dict) -> dict:
    star = detection.get("star") or {}
    tic = int(star.get("tic") or detection["tic"])
    teff, rstar, mstar = (_number(star.get(k)) for k in ("teff", "rstar", "mstar"))
    signals = [{k: s.get(k) for k in SIGNAL_FIELDS} for s in detection.get("signals") or []]
    primary = primary_signal(signals)
    single = detection.get("singleTransit") or {}
    # A single or duo transit has no fixed period: no HZ class from a guess; the single-transit record
    # carries the allowed period range and the HZ share instead.
    period = _number(primary.get("period")) if primary else None
    transits = primary.get("detectedEvents") if primary else None
    radius = primary.get("planetRadiusEarth") if primary else None
    hz = hz_class(teff, rstar, period, tic=tic, mass=mstar) if period else "UNKNOWN"
    s = insolation_for_period(teff, rstar, period, tic=tic, mass=mstar) if period else None
    earth = earth_similarity_record(period=period, rp=radius, teff=teff, rstar=rstar, mstar=mstar,
                                    visible_transits=transits)
    return {
        "tic": tic,
        "status": detection.get("status"),
        "source": "SURVEY",
        "surveyVersion": detection.get("version"),
        "star": {k: star.get(k) for k in ("ra", "dec", "distanceLy", "tmag", "teff", "logg", "rstar", "mstar", "gaiaDr3")},
        "sectors": detection.get("sectors") or [],
        "providers": detection.get("providers") or [],
        "starFlags": detection.get("flags") or [],
        "signal": primary,
        "signals": signals,
        "singleTransit": {**{k: single.get(k) for k in ("status", "flags", "period", "hz")},
                          "leadEvent": {k: (single.get("leadEvent") or {}).get(k) for k in
                                        ("time", "depth", "durationDays", "snr", "planetRadiusEarth", "sector")}}
                         if single else None,
        "hz": hz,
        "hzBorderline": hz_borderline(teff, s),
        "earthSimilarity": earth,
        "productErrors": len(detection.get("productErrors") or []),
        "missingSectors": detection.get("missingSectors") or [],
        "exofopUrl": f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}",
        "evidencePoints": 0,
    }


def build(payload: dict, known: set[int]) -> dict:
    detections = payload.get("detections") or []
    entries, skipped = [], 0
    for detection in detections:
        tic = int((detection.get("star") or {}).get("tic") or detection.get("tic"))
        if tic in known:
            skipped += 1
            continue
        entries.append(entry_for(detection))
    entries.sort(key=lambda e: (STATUS_ORDER.get(e["status"], 9), _number(e["star"].get("distanceLy")) or 1e9))
    return {
        "schema": 1,
        "publishedAtUtc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "surveyVersion": payload.get("version"),
        "surveyGenerated": payload.get("generated"),
        "progress": payload.get("progress") or {},
        "counts": dict(Counter(e["status"] for e in entries)),
        "skippedKnownCandidates": skipped,
        "note": "Survey detections: new, not yet vetted by the native reassessment; no evidence points, not a confirmation.",
        "detections": entries,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--summary", type=Path, default=SUMMARY)
    args = parser.parse_args(argv)
    payload = json.loads(args.input.read_text(encoding="utf-8")) if args.input.is_file() else {}
    known = {int(c["tic"]) for c in json.loads(args.summary.read_text(encoding="utf-8"))["candidates"]} \
        if args.summary.is_file() else set()
    result = build(payload, known)
    args.output.write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n",
                           encoding="utf-8")
    print(f"survey detections: {len(result['detections'])} published {result['counts']}, "
          f"{result['skippedKnownCandidates']} skipped (already matrix candidates) -> {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
