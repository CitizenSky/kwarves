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
def _tic_stars() -> dict[str, dict]:
    if not TIC_STELLAR_CATALOGUE.is_file():
        return {}
    return json.loads(TIC_STELLAR_CATALOGUE.read_text(encoding="utf-8")).get("stars", {})


def _positive(value: object) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) and number > 0 else None


def tic_uncertainties(tic: object) -> dict | None:
    """TIC v8.2 1-sigma errors of Teff [K], radius and mass [solar units] and the luminosity class.

    None when the star is not in the catalogue file; a missing error is None (reported as missing)."""
    try:
        row = _tic_stars().get(str(int(tic)))
    except (TypeError, ValueError):
        return None
    if row is None or "teff_err" not in row:
        return None
    return {"teff_err": _positive(row.get("teff_err")), "rad_err": _positive(row.get("rad_err")),
            "mass_err": _positive(row.get("mass_err")), "lumclass": row.get("lumclass")}


@lru_cache(maxsize=1)
def _tic_masses() -> dict[int, float]:
    stars = _tic_stars()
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
