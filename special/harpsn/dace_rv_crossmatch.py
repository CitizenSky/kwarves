#!/usr/bin/env python3
"""Public HARPS-N (and HARPS/ESPRESSO) radial velocities from DACE for every candidate.

For each candidate a cone search (60") over the public DACE spectroscopy database finds the
science spectra near the star. The nearest DACE target within 10" is taken as the star; a second
target name within the cone or a nearest target beyond 10" sends the match to identity review.
For a matched target the public RV time series (DRS standard processing and published RVs) gives
per instrument: number of RVs, time span, scatter and peak-to-peak.

This is a data inventory, not a planet confirmation: an RV signal only supports a planet when an
orbit fit matches the transit period and phase. A large RV variation (km/s) points to a stellar
companion and is reported as a warning. Needs `pip install dace-query`; DACE answers in public
mode without an account. Writes special/harpsn/dace_rv_inventory.json.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DASHBOARD = ROOT / "dashboard"
OUTPUT = Path(__file__).resolve().parent / "dace_rv_inventory.json"
CONE_ARCSEC = 60.0
IDENTITY_ARCSEC = 10.0
LARGE_VARIATION_MS = 1000.0      # peak-to-peak above 1 km/s: stellar companion, not a small planet
ELEVATED_SCATTER_MS = 20.0       # scatter far above HARPS-N precision for a quiet K dwarf
INSTRUMENT_GROUPS = (("HARPS-N", ("HARPN",)), ("HARPS", ("HARPS",)), ("ESPRESSO", ("ESPRESSO",)))


def separation_arcsec(ra1: float, dec1: float, ra2: float, dec2: float) -> float:
    ra1, dec1, ra2, dec2 = map(math.radians, (ra1, dec1, ra2, dec2))
    value = (math.sin((dec2 - dec1) / 2) ** 2
             + math.cos(dec1) * math.cos(dec2) * math.sin((ra2 - ra1) / 2) ** 2)
    return math.degrees(2 * math.asin(min(1.0, math.sqrt(value)))) * 3600


def cone_filters(ra: float, dec: float, radius_arcsec: float = CONE_ARCSEC) -> list[dict]:
    """DACE range filters for a box around the cone; split in two when it crosses RA = 0."""
    radius = radius_arcsec / 3600
    half_width = min(180.0, radius / max(math.cos(math.radians(dec)), 1e-3))
    dec_range = {"min": max(-90.0, dec - radius), "max": min(90.0, dec + radius)}
    low, high = ra - half_width, ra + half_width
    ranges = [(low, high)] if low >= 0 and high <= 360 else \
        [(low % 360, 360.0), (0.0, high % 360)] if low < 0 else [(low, 360.0), (0.0, high - 360)]
    return [{"ra_deg": {"min": a, "max": b}, "dec_deg": dec_range, "dpr_catg": {"equal": ["SCIENCE"]}}
            for a, b in ranges]


def _finite(value: Any) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) and number > -99999 else None


def nearby_targets(rows: dict[str, list], ra: float, dec: float) -> list[dict]:
    """Distinct DACE targets in the cone with spectra counts per instrument, nearest first."""
    targets: dict[str, dict] = {}
    names = rows.get("target_catname") or []
    for i, name in enumerate(names):
        if not name or name == "NONE":
            continue
        tra, tdec = _finite(rows["ra_deg"][i]), _finite(rows["dec_deg"][i])
        if tra is None or tdec is None:
            continue
        sep = separation_arcsec(ra, dec, tra, tdec)
        if sep > CONE_ARCSEC:
            continue
        entry = targets.setdefault(name, {"name": name, "separationArcsec": sep, "spectra": {}})
        entry["separationArcsec"] = min(entry["separationArcsec"], sep)
        instrument = str(rows["instrument_name"][i])
        entry["spectra"][instrument] = entry["spectra"].get(instrument, 0) + 1
    result = sorted(targets.values(), key=lambda t: t["separationArcsec"])
    for entry in result:
        entry["separationArcsec"] = round(entry["separationArcsec"], 1)
    return result


def instrument_group(name: str) -> str:
    upper = str(name).upper()
    for group, prefixes in INSTRUMENT_GROUPS:
        if any(upper.startswith(prefix) for prefix in prefixes) and not (group == "HARPS" and upper.startswith("HARPN")):
            return group
    return "OTHER"


def series_key(series: dict[str, list], i: int) -> str:
    """One RV series with a common zero point: instrument (incl. upgrade suffix) and data source.

    DRS RVs are absolute, published RVs (program PUB) are often relative to their own mean, and
    HARPS before and after the 2015 fibre upgrade (HARPS03 / HARPS15) carry an offset; mixing them
    would fake scatter.
    """
    name = str(series["instrument_name"][i])
    program = str((series.get("program_code") or [""] * (i + 1))[i])
    if program == "PUB":
        reference = str((series.get("pub_bibcode") or [""] * (i + 1))[i]) or "PUB"
        return f"{name}|{reference}"
    return f"{name}|DRS"


def _scatter(values: list[float]) -> float | None:
    if len(values) < 2:
        return None
    mean = sum(values) / len(values)
    return math.sqrt(sum((v - mean) ** 2 for v in values) / (len(values) - 1))


def rv_statistics(series: dict[str, list]) -> dict[str, dict]:
    """Per instrument group: RV count, time span, and scatter / peak-to-peak (m/s) of the largest
    zero-point-consistent series. Only RVs that passed the DRS quality check."""
    groups: dict[str, list[tuple[float, float, float | None]]] = {}
    per_series: dict[str, dict[str, list[float]]] = {}
    instruments: dict[str, set] = {}
    count = len(series.get("rv") or [])
    for i in range(count):
        if series.get("drs_qc") is not None and not bool(series["drs_qc"][i]):
            continue
        rv, rjd = _finite(series["rv"][i]), _finite(series["rjd"][i])
        if rv is None or rjd is None:
            continue
        name = str(series["instrument_name"][i])
        group = instrument_group(name)
        groups.setdefault(group, []).append((rjd, rv, _finite((series.get("rv_err") or [None] * count)[i])))
        instruments.setdefault(group, set()).add(name)
        per_series.setdefault(group, {}).setdefault(series_key(series, i), []).append(rv)
    stats = {}
    for group, points in groups.items():
        times = [p[0] for p in points]
        errors = sorted(p[2] for p in points if p[2] is not None)
        # the longest consistent series decides scatter and peak-to-peak
        main_key, main = max(per_series[group].items(), key=lambda item: len(item[1]))
        scatter = _scatter(main)
        stats[group] = {
            "rvCount": len(points),
            "instruments": sorted(instruments[group]),
            "series": len(per_series[group]),
            "mainSeries": main_key,
            "mainSeriesCount": len(main),
            "baselineDays": round(max(times) - min(times), 1),
            "firstRjd": round(min(times), 3),
            "lastRjd": round(max(times), 3),
            "rvScatterMs": round(scatter, 2) if scatter is not None else None,
            "rvPeakToPeakMs": round(max(main) - min(main), 1) if len(main) > 1 else None,
            "medianRvErrorMs": round(errors[len(errors) // 2], 2) if errors else None,
        }
    return stats


def flags_for(identity: str, stats: dict[str, dict]) -> list[str]:
    flags = []
    if identity != "MATCHED":
        flags.append("IDENTITY_REVIEW")
    for group in ("HARPS-N", "HARPS", "ESPRESSO"):
        entry = stats.get(group) or {}
        if (entry.get("rvPeakToPeakMs") or 0) > LARGE_VARIATION_MS:
            flags.append("LARGE_RV_VARIATION")
        elif (entry.get("rvScatterMs") or 0) > ELEVATED_SCATTER_MS and entry.get("mainSeriesCount", 0) >= 3:
            flags.append("ELEVATED_RV_SCATTER")
    return sorted(set(flags))


def record_for(tic: int, ra: float, dec: float, client) -> dict | None:
    rows: dict[str, list] = {}
    for filters in cone_filters(ra, dec):
        part = client.query_database(limit=20000, filters=filters, output_format="dict") or {}
        for key, values in part.items():
            rows.setdefault(key, []).extend(list(values))
    targets = nearby_targets(rows, ra, dec)
    if not targets:
        return None
    nearest = targets[0]
    close = [t for t in targets if t["separationArcsec"] <= IDENTITY_ARCSEC]
    identity = ("MATCHED" if len(close) == 1 else "MULTIPLE_TARGETS" if len(close) > 1 else "OFFSET_TARGET")
    try:
        series = client.get_timeseries(nearest["name"], sorted_by_instrument=False, output_format="dict") or {}
        stats = rv_statistics(series)
        error = None
    except Exception as exc:  # no public RVs for this target, or the service failed for it
        stats, error = {}, f"{type(exc).__name__}: {str(exc)[:160]}"
    harpsn = stats.get("HARPS-N") or {}
    return {
        "tic": tic,
        "daceTarget": nearest["name"],
        "separationArcsec": nearest["separationArcsec"],
        "identity": identity,
        "targetsInCone": targets[:5],
        "rv": stats,
        "harpsnRvCount": harpsn.get("rvCount", 0),
        "harpsnSpectra": sum(n for k, n in nearest["spectra"].items() if k.upper().startswith("HARPN")),
        "flags": flags_for(identity, stats),
        "timeseriesError": error,
    }


def candidate_positions(dashboard: Path) -> list[tuple[int, float, float]]:
    summary = json.loads((dashboard / "candidates-summary.json").read_text(encoding="utf-8"))
    positions = []
    for candidate in summary["candidates"]:
        path = dashboard / str(candidate.get("detailsPath") or f"candidate-details/TIC_{candidate['tic']}.json")
        detail = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
        ra, dec = _finite(detail.get("raDeg")), _finite(detail.get("decDeg"))
        if ra is not None and dec is not None:
            positions.append((int(candidate["tic"]), ra, dec))
    return positions


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dashboard", type=Path, default=DASHBOARD)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--limit", type=int, help="only the first N candidates (test runs)")
    args = parser.parse_args(argv)
    from dace_query.spectroscopy import Spectroscopy

    positions = candidate_positions(args.dashboard)[: args.limit or None]
    stars, failures, started = {}, [], time.time()
    for number, (tic, ra, dec) in enumerate(positions, 1):
        for attempt in range(3):
            try:
                record = record_for(tic, ra, dec, Spectroscopy)
                break
            except Exception as exc:
                if attempt == 2:
                    failures.append({"tic": tic, "error": f"{type(exc).__name__}: {str(exc)[:160]}"})
                    record = None
                time.sleep(5 * (attempt + 1))
        if record:
            stars[str(tic)] = record
            print(f"{number}/{len(positions)} TIC {tic}: {record['daceTarget']} ({record['identity']}, "
                  f"{record['separationArcsec']}\") HARPS-N RVs {record['harpsnRvCount']} {record['flags']}", flush=True)
            for group, v in record["rv"].items():
                print(f"    {group}: n={v['rvCount']} series={v['series']} main={v['mainSeries']}({v['mainSeriesCount']}) "
                      f"span={v['baselineDays']}d sigma={v['rvScatterMs']} p2p={v['rvPeakToPeakMs']} err={v['medianRvErrorMs']}",
                      flush=True)
            if record["timeseriesError"]:
                print(f"    timeseries: {record['timeseriesError']}", flush=True)
        elif number % 100 == 0:
            print(f"{number}/{len(positions)} checked, {len(stars)} with DACE data ({time.time() - started:.0f}s)", flush=True)
    if len(failures) > max(20, len(positions) // 10):
        print(f"{len(failures)} queries failed - DACE unreachable? nothing written", file=sys.stderr)
        return 1
    payload = {
        "schema": 1,
        "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": "DACE public spectroscopy database (dace.unige.ch), public mode without account",
        "coneArcsec": CONE_ARCSEC,
        "identityArcsec": IDENTITY_ARCSEC,
        "checked": len(positions),
        "failed": failures,
        "rule": "Inventory only. Evidence needs an orbit fit at the transit period and phase.",
        "stars": dict(sorted(stars.items(), key=lambda item: int(item[0]))),
    }
    args.output.write_text(json.dumps(payload, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    with_harpsn = sum(1 for s in stars.values() if s["harpsnRvCount"])
    print(f"{len(positions)} candidates checked, {len(stars)} with public DACE spectra, {with_harpsn} with HARPS-N RVs, "
          f"{len(failures)} failed -> {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
