"""Habitable zone (Kopparapu et al. 2014), one definition and one stellar mass project-wide.

- HZ = conservative HZ plus both optimistic edges: KONSERVATIVE_HZ, OPT_HZ_INNEN, OPT_HZ_AUSSEN
  (Recent Venus .. Early Mars). Same set in dashboard/src/logic/habitableZone.js.
- Luminosity L = R*^2 (Teff/5772 K)^4.
- HZ periods from Kepler III with the TIC stellar mass (stellar_mass.hz_mass); the rough mass
  estimate is used only when the TIC has no mass.
"""
from __future__ import annotations

import math

from stellar_mass import L_SUN_TEFF, hz_mass

HZ_CLASSES = ("KONSERVATIVE_HZ", "OPT_HZ_INNEN", "OPT_HZ_AUSSEN")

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


def luminosity(teff: float, radius: float) -> float:
    return radius ** 2 * (teff / L_SUN_TEFF) ** 4


def hz_periods(teff: object, radius: object, tic: object = None, mass: object = None) -> dict | None:
    """HZ edges in days, with the stellar mass used and its source (TIC or ESTIMATE)."""
    try:
        teff, radius = float(teff), float(radius)
    except (TypeError, ValueError):
        return None
    if not (math.isfinite(teff) and math.isfinite(radius) and teff > 0 and radius > 0):
        return None
    m, source = hz_mass(teff, radius, tic=tic, mass=mass)
    lum = luminosity(teff, radius)

    def period(edge: str) -> float:
        au = math.sqrt(lum / hz_edge(teff, edge))
        return math.sqrt(au ** 3 / m) * 365.25

    return {"opt_inner_d": period("RECENT_VENUS"), "cons_inner_d": period("RUNAWAY_GREENHOUSE"),
            "cons_outer_d": period("MAXIMUM_GREENHOUSE"), "opt_outer_d": period("EARLY_MARS"),
            "mass": m, "mass_source": source}


def classify_period(edges: dict, period_days: float) -> str:
    if not math.isfinite(period_days):
        return "UNKNOWN"
    if period_days < edges["opt_inner_d"]:
        return "ZU_HEISS"
    if period_days < edges["cons_inner_d"]:
        return "OPT_HZ_INNEN"
    if period_days <= edges["cons_outer_d"]:
        return "KONSERVATIVE_HZ"
    if period_days <= edges["opt_outer_d"]:
        return "OPT_HZ_AUSSEN"
    return "ZU_KALT"


def hz_class(teff: object, radius: object, period_days: object, tic: object = None, mass: object = None) -> str:
    edges = hz_periods(teff, radius, tic=tic, mass=mass)
    try:
        period = float(period_days)
    except (TypeError, ValueError):
        return "UNKNOWN"
    if edges is None or not period > 0:
        return "UNKNOWN"
    return classify_period(edges, period)
