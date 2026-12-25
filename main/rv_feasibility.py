"""Radial-velocity (RV) feasibility and RV measurement status for transit candidates.

Two separate things, deliberately kept apart:

* RV feasibility (``rvFeasibility``): the *predicted* stellar wobble K if the transit
  signal is a planet. It is derived from the transit radius, so it is not evidence for a
  planet. It only says whether RV follow-up is worthwhile and never adds evidence points.
* RV measurement (``rvMeasurement``): *measured* stellar wobble. Only a measured RV signal
  at the transit period and phase would support a planet. No such orbit fits exist yet, so
  this field currently awards no evidence points.

Gaia astrometric wobble stays a warning in the vetting (a detectable Gaia wobble points to a
stellar or brown-dwarf companion, not to the small transiting planets searched here).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
STELLAR_CATALOGUE = ROOT / "special" / "catalogue" / "tic_stellar_parameters.json"

# Weiss & Marcy (2014): M = 2.69 R^0.93 is calibrated for 1.5 <= R < 4 Earth radii.
WM14_RANGE = (1.5, 4.0)
# Earth around the Sun: K = 0.0895 m/s (e = 0, sin i = 1).
K_EARTH_MS = 0.0895
K_FEASIBLE_MS = 3.0
K_MARGINAL_MS = 1.0
# Brightness limit for routine high-precision RV follow-up (HARPS-class spectrographs).
VMAG_LIMIT = 12.0

# High-precision RV spectrographs and their sites. A star is observable when it culminates at
# airmass <= 2 (altitude >= 30 deg), and well placed at airmass <= 1.5 (altitude >= 41.8 deg).
# Visibility is a follow-up aid like the amplitude: it never changes the status or evidence.
RV_INSTRUMENTS = (
    ("HARPS-N", "TNG, La Palma", 28.754),
    ("HARPS", "ESO 3.6 m, La Silla", -29.257),
)
MIN_ALTITUDE_DEG = 30.0
GOOD_ALTITUDE_DEG = 41.8

RV_FEASIBILITY_STATUSES = ("GREEN", "ORANGE", "RED", "UNKNOWN", "NOT_APPLICABLE")
RV_MEASUREMENT_STATUSES = ("NOT_MEASURED", "MEASUREMENTS_WITHOUT_ORBIT_FIT", "RV_SIGNAL_MATCHES_TRANSIT", "RV_SIGNAL_INCONSISTENT")


# Fields kept only in the candidate-details files: the same text for every star (method, rule) or only shown in the
# candidate card, which loads the detail file first (instruments). Keeps candidates-summary.json small (2026-12-25).
DETAIL_ONLY = {
    "rvFeasibility": ("method", "instruments"),
    "rvMeasurement": ("rule",),
    "earthSimilarity": ("method",),
}


def summary_view(field: str, record: dict[str, Any]) -> dict[str, Any]:
    """The record as stored in candidates-summary.json (the detail file keeps the full record)."""
    drop = DETAIL_ONLY.get(field, ())
    return {key: value for key, value in record.items() if key not in drop}


def number(value: Any) -> float | None:
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def positive(value: float | None) -> float | None:
    """The published data store unknown radii as 0; treat non-positive values as missing."""
    return value if value is not None and value > 0 else None


def outside_mass_relation(rp: float | None) -> bool:
    return rp is not None and not (WM14_RANGE[0] <= rp < WM14_RANGE[1])


def planet_mass(rp: float | None, strict: bool = False) -> float | None:
    """Mp_est [Earth masses] = 2.69 * Rp**0.93 (Weiss & Marcy 2014)."""
    if rp is None or rp <= 0:
        return None
    if strict and outside_mass_relation(rp):
        return None
    return 2.69 * rp ** 0.93


def semi_amplitude(mp: float | None, mstar: float | None, period: float | None) -> float | None:
    """K [m/s] for e = 0 and sin i = 1."""
    if mp is None or mstar is None or period is None or mstar <= 0 or period <= 0:
        return None
    return K_EARTH_MS * mp * mstar ** (-2 / 3) * (period / 365.25) ** (-1 / 3)


def rv_feasible(k: float | None) -> str:
    if k is None:
        return "–"
    if k >= K_FEASIBLE_MS:
        return "ja"
    if k >= K_MARGINAL_MS:
        return "grenzwertig"
    return "nein"


def is_false_positive(candidate: dict[str, Any]) -> bool:
    return (candidate.get("matrixStatus") == "FP" or candidate.get("matrixColor") == "RED"
            or candidate.get("catalogueStatus") == "CATALOGUE_FALSE_POSITIVE")


def load_stellar_catalogue(path: Path = STELLAR_CATALOGUE) -> dict[int, dict[str, float | None]]:
    if not path.is_file():
        return {}
    stars = json.loads(path.read_text(encoding="utf-8")).get("stars", {})
    return {int(tic): {"mstar": number(v.get("mstar")), "vmag": number(v.get("vmag"))} for tic, v in stars.items()}


def instrument_visibility(dec: float | None) -> dict[str, dict[str, Any]] | None:
    """Best altitude, airmass and visibility class per spectrograph from the declination."""
    if dec is None or not -90 <= dec <= 90:
        return None
    result = {}
    for name, site, latitude in RV_INSTRUMENTS:
        altitude = 90.0 - abs(dec - latitude)
        airmass = 1 / math.sin(math.radians(altitude)) if altitude > 0 else None
        visibility = ("GOOD" if altitude >= GOOD_ALTITUDE_DEG else "POSSIBLE" if altitude >= MIN_ALTITUDE_DEG
                      else "NOT_OBSERVABLE")
        result[name] = {"site": site, "maxAltitudeDeg": round(altitude, 1),
                        "minAirmass": round(airmass, 2) if airmass else None, "visibility": visibility}
    return result


def rv_feasibility_record(*, period: float | None, rp: float | None, mstar: float | None,
                          vmag: float | None, false_positive: bool = False,
                          dec: float | None = None) -> dict[str, Any]:
    """Predicted RV wobble and the resulting follow-up colour. Never an evidence input."""
    rp = positive(rp)
    mp = planet_mass(rp, strict=True)
    k = None if false_positive else semi_amplitude(mp, mstar, period)
    if false_positive:
        status, reason = "NOT_APPLICABLE", "FALSE_POSITIVE"
    elif rp is None:
        status, reason = "UNKNOWN", "NO_PLANET_RADIUS"
    elif outside_mass_relation(rp):
        status, reason = "UNKNOWN", "OUTSIDE_MASS_RELATION"
    elif mstar is None or period is None:
        status, reason = "UNKNOWN", "NO_STELLAR_MASS" if mstar is None else "NO_PERIOD"
    elif k >= K_FEASIBLE_MS and vmag is not None and vmag <= VMAG_LIMIT:
        status, reason = "GREEN", "FEASIBLE"
    elif k >= K_FEASIBLE_MS:
        status, reason = "ORANGE", "STAR_TOO_FAINT" if vmag is not None else "NO_VMAG"
    elif k >= K_MARGINAL_MS:
        status, reason = "ORANGE", "MARGINAL_AMPLITUDE"
    else:
        status, reason = "RED", "AMPLITUDE_TOO_SMALL"
    round2 = lambda value: None if value is None else round(value, 2)
    instruments = instrument_visibility(dec)
    return {
        "status": status,
        "reason": reason,
        "kMs": round2(k),
        "planetMassEarth": round2(mp),
        "planetRadiusEarth": round2(rp),
        "stellarMassSun": round2(mstar),
        "vmag": round2(vmag),
        "periodDays": round2(period),
        "instruments": instruments,
        "observableWith": [name for name, v in (instruments or {}).items() if v["visibility"] != "NOT_OBSERVABLE"],
        "evidencePoints": 0,
        "method": "Weiss & Marcy 2014 mass (1.5-4 Earth radii), K for e=0 and sin i=1; predicted, not measured",
    }


def rv_measurement_record(candidate: dict[str, Any], detail: dict[str, Any]) -> dict[str, Any]:
    """Measured RV status. Evidence points need an orbit fit matching the transit; none exist yet."""
    sources = (detail.get("analysisIntegration") or {}).get("sources", {})
    companion_rv = ((sources.get("gaia_companion") or {}).get("metrics") or {}).get("rv") or {}
    dace = detail.get("daceRv") or candidate.get("daceRv") or {}
    dace_count = sum(number(v.get("rvCount")) or 0 for v in (dace.get("rv") or {}).values()) \
        if dace.get("identity") == "MATCHED" else None
    counts = [number(candidate.get("harpsMeasurementCount")), number(companion_rv.get("measurement_count")), dace_count]
    measurements = int(max((c for c in counts if c is not None), default=0))
    status = "MEASUREMENTS_WITHOUT_ORBIT_FIT" if measurements > 0 else "NOT_MEASURED"
    return {
        "status": status,
        "measurementCount": measurements,
        "evidencePoints": 0,
        "rule": "Evidence only for an RV signal at the transit period and phase (orbit fit required).",
    }
