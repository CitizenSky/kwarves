#!/usr/bin/env python3
"""Publish the K-dwarf survey detections to the dashboard (dashboard/survey-detections.json).

Input is the survey export (survey/run_survey.py export -> survey/data/detections.json). Each
detection becomes one entry with the star, the strongest signal, HZ class (TIC mass, shared
definition in habitable_zone.py), Earth similarity and the single-transit result.

Survey detections are new and not yet vetted by the native reassessment chain, so they are kept
out of candidates-summary.json: the release QC requires a native v3 reassessment and light-curve
image for every entry there. Stars that already have a matrix candidate are left out here.

Evidence points come from survey/native_assessment.py (survey/data/native_assessments.json): the same
native reassessment (main/reassess_v3.py, photometry_v3) and evidence policy
(candidate_assessment.assess_candidate) as the matrix evidenceScore. They count only while the record
matches the current photometry core, the current policy and the published signal; the entry also
carries the rank the score would have among the open matrix candidates (archived confirmed planets
left out). Points are a ranking, never a confirmation.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from earth_similarity import earth_similarity_record
from habitable_zone import hz_borderline, hz_class, insolation_for_period

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS / "special"))
sys.path.insert(0, str(SCRIPTS / "survey"))
DEFAULT_INPUT = SCRIPTS / "survey" / "data" / "detections.json"
DEFAULT_OUTPUT = SCRIPTS / "dashboard" / "survey-detections.json"
SUMMARY = SCRIPTS / "dashboard" / "candidates-summary.json"
NATIVE = SCRIPTS / "survey" / "data" / "native_assessments.json"
CONTEXT = SCRIPTS / "survey" / "data" / "context_checks.json"
CORE = SCRIPTS / "main" / "photometry_v3.py"
NATIVE_FIELDS = ("status", "assessedAtUtc", "version", "evidenceScore", "localSignalScore", "assessment",
                 "scoreComponents", "reviewFlags", "period",
                 "epoch", "duration", "depth", "diagnosticSnr", "coveredEvents", "detectedEvents", "oddEven",
                 "secondary", "depthStability", "sapPdc", "availableSectors")
KNOWN = ("KNOWN_PLANET", "KNOWN_FALSE_POSITIVE", "KNOWN_TOI")
STATUS_ORDER = {"CANDIDATE": 0, "SINGLE_TRANSIT_CANDIDATE": 1, "REVIEW": 2}
SIGNAL_FIELDS = ("status", "period", "epoch", "duration", "depth", "depthError", "snr", "sde", "coveredEvents",
                 "detectedEvents", "planetRadiusEarth", "insolationEarth", "oddEven", "secondary", "depthStability",
                 "sapPdc", "centroid", "flags", "evidenceScore")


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


def native_view(record: dict | None, signal: dict | None, core_sha: str, scores: list[float],
                policy_sha: str | None = None) -> tuple[dict | None, float]:
    """Published native reassessment and the evidence points it earns (0 unless current)."""
    if not record:
        return None, 0
    view = {k: record.get(k) for k in NATIVE_FIELDS}
    current = record.get("coreSha256") == core_sha and (policy_sha is None or record.get("policySha256") == policy_sha)
    matches = bool(signal) and all(
        _number(signal.get(k)) is not None and math.isclose(float(signal[k]), float((record.get("hypothesis") or {}).get(k, math.nan)),
                                                            rel_tol=0, abs_tol=1e-5)
        for k in ("period", "epoch", "duration"))
    score = record.get("evidenceScore")
    if record.get("status") != "COMPLETE" or score is None:
        view["publishStatus"] = record.get("status")
        return view, 0
    if not current or not matches:
        view["publishStatus"] = "OUTDATED_CORE" if not current else "OUTDATED_SIGNAL"
        return view, 0
    view["publishStatus"] = "CURRENT"
    view["matrixRank"] = 1 + sum(1 for other in scores if other > score)
    view["matrixCandidates"] = len(scores)
    return view, float(score)


def context_view(tic: int, period: float | None, context: dict | None, event_time: float | None = None) -> dict:
    """Gaia DR4 and DACE RV archive fields as for the matrix candidates (None = not checked yet)."""
    from publish_dace_rv import dace_entry
    from publish_gaia_dr4 import compact
    from gaia_dr4_astrometry import compare_releases
    context = context or {}
    gaia = (context.get("gaiaDr4") or {}).get(str(tic))
    rv = (context.get("daceRv") or {}).get(str(tic))
    catalogs = context.get("catalogs") or {}
    entry = (catalogs.get("stars") or {}).get(str(tic))
    catalog = None
    if entry is not None:
        from catalogs import classify
        catalog = classify(period, entry.get("knownPlanets") or [], entry.get("tois") or [],
                           entry.get("eclipsingBinaries") or [], event_time)
        catalog["missingSources"] = [k for k in ("knownPlanets", "tois", "eclipsingBinaries")
                                     if (catalogs.get("sources") or {}).get(k, {}).get("status") != "OK" and k not in entry]
    return {
        "catalog": catalog,
        "gaiaDr4": compact(gaia["summary"], None) if gaia else None,
        # no published DR3 review for survey stars: the comparison carries the DR4 findings only
        "gaiaReleaseComparison": compare_releases(None, gaia["summary"], period) if gaia else None,
        "daceRv": dace_entry(rv.get("record")) if rv else None,
    }


def entry_for(detection: dict, native: dict | None = None, core_sha: str = "", scores: list[float] | None = None,
              policy_sha: str | None = None, context: dict | None = None) -> dict:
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
    assessed = next((s for s in sorted(detection.get("signals") or [],
                                       key=lambda s: ({"CANDIDATE": 0, "REVIEW": 1}.get(s.get("status"), 2), -(s.get("snr") or 0)))
                     if s.get("status") in ("CANDIDATE", "REVIEW")), None)
    native_record, points = native_view(native, assessed, core_sha, scores or [], policy_sha)
    return {
        "tic": tic,
        "status": detection.get("status"),
        "source": "SURVEY",
        "surveyVersion": detection.get("version"),
        "star": {k: star.get(k) for k in ("ra", "dec", "distanceLy", "tmag", "teff", "logg", "rstar", "mstar", "gaiaDr3")},
        "sectors": detection.get("sectors") or [],
        "providers": detection.get("providers") or [],
        "starFlags": detection.get("flags") or [],
        "activity": detection.get("activity"),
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
        "nativeAssessment": native_record,
        "evidencePoints": points,
        **context_view(tic, period, context, _number((single.get("leadEvent") or {}).get("time")) if not period else None),
    }


def build(payload: dict, known: set[int], native: dict | None = None, core_sha: str = "",
          scores: list[float] | None = None, policy_sha: str | None = None, context: dict | None = None) -> dict:
    detections = payload.get("detections") or []
    native = native or {}
    entries, skipped = [], 0
    for detection in detections:
        tic = int((detection.get("star") or {}).get("tic") or detection.get("tic"))
        if tic in known:
            skipped += 1
            continue
        entries.append(entry_for(detection, native.get(tic), core_sha, scores, policy_sha, context))
    # what is already in a catalogue (known planet, TOI, eclipsing binary) goes behind the new finds
    entries.sort(key=lambda e: (STATUS_ORDER.get(e["status"], 9), (e.get("catalog") or {}).get("status") in KNOWN, -e["evidencePoints"],
                                _number(e["star"].get("distanceLy")) or 1e9))
    return {
        "schema": 1,
        "publishedAtUtc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "surveyVersion": payload.get("version"),
        "surveyGenerated": payload.get("generated"),
        "progress": payload.get("progress") or {},
        "counts": dict(Counter(e["status"] for e in entries)),
        "nativeAssessed": sum(1 for e in entries if e["evidencePoints"] > 0),
        "catalogCounts": dict(Counter((e.get("catalog") or {}).get("status", "NOT_CHECKED") for e in entries)),
        "skippedKnownCandidates": skipped,
        "note": "Survey detections: new; evidence points from the same native reassessment as the matrix candidates where available. Not a confirmation.",
        "detections": entries,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--summary", type=Path, default=SUMMARY)
    parser.add_argument("--native", type=Path, default=NATIVE)
    parser.add_argument("--context", type=Path, default=CONTEXT)
    args = parser.parse_args(argv)
    payload = json.loads(args.input.read_text(encoding="utf-8")) if args.input.is_file() else {}
    candidates = json.loads(args.summary.read_text(encoding="utf-8"))["candidates"] if args.summary.is_file() else []
    known = {int(c["tic"]) for c in candidates}
    # rank among the open candidates: archived confirmed planets carry a fixed 100
    scores = [float(c["evidenceScore"]) for c in candidates
              if _number(c.get("evidenceScore")) is not None and c.get("investigationStatus") not in ("COMPLETED_CONFIRMED", "COMPLETED_FALSE_POSITIVE")]
    native = {int(k): v for k, v in (json.loads(args.native.read_text(encoding="utf-8")).get("assessments") or {}).items()} \
        if args.native.is_file() else {}
    from candidate_assessment import policy_hash
    context = json.loads(args.context.read_text(encoding="utf-8")) if args.context.is_file() else {}
    result = build(payload, known, native, hashlib.sha256(CORE.read_bytes()).hexdigest(), scores, policy_hash(), context)
    args.output.write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n",
                           encoding="utf-8")
    print(f"survey detections: {len(result['detections'])} published {result['counts']}, "
          f"{result['nativeAssessed']} with native evidence points, {result['skippedKnownCandidates']} skipped (already matrix candidates) -> {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
