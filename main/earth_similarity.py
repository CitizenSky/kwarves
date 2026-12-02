#!/usr/bin/env python3
"""Earth similarity of a transit candidate: insolation, equilibrium temperature, HZ zone and ESI.

Display aid only. It ranks candidates by how Earth-like they would be if the transit is a planet;
it never adds evidence for the planet itself (``evidencePoints`` is always 0).

- Luminosity  L = R*^2 (Teff/5772)^4                         [L_sun]
- Orbit       a = (M* P^2)^(1/3), P in years                  [AU]
- Insolation  S = L / a^2                                     [S_earth]
- Teq         = 278.6 K * (1 - 0.3)^(1/4) * S^(1/4)           (Bond albedo 0.3, full redistribution)
- HZ edges    Kopparapu et al. 2014, same coefficients as special/compute_hz.py
- ESI         = 1 - sqrt(((S-1)/(S+1))^2 / 2 + ((R-1)/(R+1))^2 / 2)   (radius/flux form, Earth = 1)
"""

from __future__ import annotations

import math
from typing import Any

from rv_feasibility import number, positive

ROCKY_RADIUS = (0.8, 1.6)  # Earth radii; above ~1.6 R_earth most planets keep a thick envelope
MIN_TRANSITS_FOR_PERIOD = 2  # a single transit does not fix the period, so the HZ zone is a guess
EARTH_SIMILARITY_STATUSES = {"EARTH_LIKE_CONSERVATIVE", "EARTH_LIKE_OPTIMISTIC", "NOT_EARTH_LIKE",
                             "UNKNOWN", "NOT_APPLICABLE"}
METHOD = ("S = L/a^2 with L from Teff and R*, a from Kepler III with TIC stellar mass; "
          "HZ edges Kopparapu 2014; Teq for albedo 0.3; ESI from radius and insolation; "
          "rocky = 0.8-1.6 R_earth. Display aid, no evidence.")

KOPPARAPU = {  # S_eff(T) = S0 + a T + b T^2 + c T^3 + d T^4, T = Teff - 5780 K
    "RECENT_VENUS": (1.7763, 1.4335e-4, 3.3954e-9, -7.6364e-12, -1.1950e-15),
    "RUNAWAY_GREENHOUSE": (1.0385, 1.2456e-4, 1.4612e-8, -7.6345e-12, -1.7511e-15),
    "MAXIMUM_GREENHOUSE": (0.3507, 5.9578e-5, 1.6707e-9, -3.0058e-12, -5.1925e-16),
    "EARLY_MARS": (0.3207, 5.4471e-5, 1.5275e-9, -2.1709e-12, -3.8282e-16),
}


def hz_edge(teff: float, edge: str) -> float:
    s0, a, b, c, d = KOPPARAPU[edge]
    t = teff - 5780.0
    return s0 + a * t + b * t ** 2 + c * t ** 3 + d * t ** 4


def insolation(teff: float | None, rstar: float | None, mstar: float | None, period: float | None) -> float | None:
    if not all(value is not None and value > 0 for value in (teff, rstar, mstar, period)):
        return None
    luminosity = rstar ** 2 * (teff / 5772.0) ** 4
    semi_major_axis = (mstar * (period / 365.25) ** 2) ** (1 / 3)
    return luminosity / semi_major_axis ** 2


def equilibrium_temperature(s: float | None, albedo: float = 0.3) -> float | None:
    return None if s is None else 278.6 * (1 - albedo) ** 0.25 * s ** 0.25


def hz_zone(teff: float, s: float) -> str:
    if s > hz_edge(teff, "RECENT_VENUS"):
        return "ZU_HEISS"
    if s > hz_edge(teff, "RUNAWAY_GREENHOUSE"):
        return "OPT_HZ_INNEN"
    if s >= hz_edge(teff, "MAXIMUM_GREENHOUSE"):
        return "KONSERVATIVE_HZ"
    if s >= hz_edge(teff, "EARLY_MARS"):
        return "OPT_HZ_AUSSEN"
    return "ZU_KALT"


def esi(rp: float, s: float) -> float:
    return 1 - math.sqrt(0.5 * ((s - 1) / (s + 1)) ** 2 + 0.5 * ((rp - 1) / (rp + 1)) ** 2)


def _rounded(value: float | None, digits: int) -> float | None:
    return None if value is None else round(value, digits)


def earth_similarity_record(*, period: float | None, rp: float | None, teff: float | None, rstar: float | None,
                            mstar: float | None, visible_transits: Any = None,
                            false_positive: bool = False) -> dict[str, Any]:
    rp, teff, rstar, mstar, period = (positive(number(v)) for v in (rp, teff, rstar, mstar, period))
    transits = number(visible_transits)
    s = insolation(teff, rstar, mstar, period)
    zone = hz_zone(teff, s) if s is not None else None
    record: dict[str, Any] = {
        "status": "UNKNOWN",
        "reason": None,
        "insolationEarth": _rounded(s, 3),
        "teqK": _rounded(equilibrium_temperature(s), 0),
        "hzZone": zone,
        "esi": _rounded(esi(rp, s), 3) if rp is not None and s is not None else None,
        "planetRadiusEarth": _rounded(rp, 2),
        "periodDays": _rounded(period, 4),
        "visibleTransits": int(transits) if transits is not None else None,
        "periodConstrained": transits is not None and transits >= MIN_TRANSITS_FOR_PERIOD,
        "evidencePoints": 0,
        "method": METHOD,
    }
    if false_positive:
        record.update(status="NOT_APPLICABLE", reason="FALSE_POSITIVE")
    elif period is None:
        record["reason"] = "NO_PERIOD"
    elif teff is None or rstar is None:
        record["reason"] = "NO_STELLAR_PARAMETERS"
    elif mstar is None:
        record["reason"] = "NO_STELLAR_MASS"
    elif rp is None:
        record["reason"] = "NO_PLANET_RADIUS"
    elif rp > ROCKY_RADIUS[1]:
        record.update(status="NOT_EARTH_LIKE", reason="TOO_LARGE")
    elif rp < ROCKY_RADIUS[0]:
        record.update(status="NOT_EARTH_LIKE", reason="TOO_SMALL")
    elif zone == "ZU_HEISS":
        record.update(status="NOT_EARTH_LIKE", reason="TOO_HOT")
    elif zone == "ZU_KALT":
        record.update(status="NOT_EARTH_LIKE", reason="TOO_COLD")
    elif zone == "KONSERVATIVE_HZ":
        record.update(status="EARTH_LIKE_CONSERVATIVE", reason="ROCKY_IN_CONSERVATIVE_HZ")
    else:
        record.update(status="EARTH_LIKE_OPTIMISTIC", reason="ROCKY_IN_OPTIMISTIC_HZ")
    return record
