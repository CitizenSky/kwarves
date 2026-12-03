"""Stellar mass for habitable-zone periods: the TIC mass, one source project-wide.

HZ edges are fixed in insolation (Kopparapu 2014); turning them into orbital periods needs the
stellar mass (Kepler III). Matrix, dashboard, Earth similarity and the survey all use the TIC mass
(TESS Input Catalog v8.2, ``mass``). Only where the TIC has no mass does the rough main-sequence
estimate below stand in, and the source is reported with the value.
"""
from __future__ import annotations

import json
import math
from functools import lru_cache
from pathlib import Path

TIC_STELLAR_CATALOGUE = Path(__file__).resolve().parents[1] / "special" / "catalogue" / "tic_stellar_parameters.json"
L_SUN_TEFF = 5772.0  # IAU 2015 nominal solar effective temperature


@lru_cache(maxsize=1)
def _tic_masses() -> dict[int, float]:
    if not TIC_STELLAR_CATALOGUE.is_file():
        return {}
    stars = json.loads(TIC_STELLAR_CATALOGUE.read_text(encoding="utf-8")).get("stars", {})
    out = {}
    for tic, row in stars.items():
        try:
            mass = float(row.get("mstar"))
        except (TypeError, ValueError):
            continue
        if math.isfinite(mass) and mass > 0:
            out[int(tic)] = mass
    return out


def tic_mass(tic: object) -> float | None:
    try:
        return _tic_masses().get(int(tic))
    except (TypeError, ValueError):
        return None


def estimated_mass(teff: float, radius: float) -> float:
    """Fallback only: rough main-sequence mass-radius relation."""
    if teff < 3700:
        return radius
    if teff < 5300:
        return radius ** 0.8 * 0.95
    return radius ** 0.8


def hz_mass(teff: float, radius: float, tic: object = None, mass: object = None) -> tuple[float, str]:
    """(mass in M_sun, source). Order: explicit TIC mass, TIC catalogue by TIC id, estimate."""
    try:
        given = float(mass)
    except (TypeError, ValueError):
        given = float("nan")
    if math.isfinite(given) and given > 0:
        return given, "TIC"
    catalogued = tic_mass(tic)
    if catalogued is not None:
        return catalogued, "TIC"
    return estimated_mass(teff, radius), "ESTIMATE"
