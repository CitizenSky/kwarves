"""Search order: stars where an Earth in the habitable zone would be measurable come first.

Score = expected SNR of one Earth-sized planet at the middle of the habitable zone (S = 0.8 S_earth)
with the star's TESS data:

    depth      (R_earth / R*)^2
    period     Kepler III at a = sqrt(L / 0.8) with L = R*^2 (Teff / 5772)^4
    duration   13 h (P / 365 d)^(1/3) rho^(-1/3)                  (central transit)
    noise      1-h noise from the TESS magnitude, 60 ppm at Tmag 8, x 2 per 1 mag (approximate)
    transits   observed days / P, observed days = 25 per sector (a fraction is an expected value)
    SNR        depth / noise * sqrt(duration in h) * sqrt(transits)

This orders the queue; every star is still searched. Stars without the needed values go last (score 0).
"""
from __future__ import annotations

import math
from typing import Any

R_EARTH_SOLAR = 0.009158
DAYS_PER_SECTOR = 25.0
HZ_INSOLATION = 0.8


def _value(star: dict, key: str) -> float | None:
    try:
        value = float(star.get(key))
    except (TypeError, ValueError):
        return None
    return value if math.isfinite(value) and value > 0 else None


def noise_1h_ppm(tmag: float) -> float:
    return 60.0 * 10 ** (0.3 * (tmag - 8.0))


def earth_hz_snr(star: dict[str, Any], sectors: int) -> float:
    teff, rstar, mstar, tmag = (_value(star, k) for k in ('teff', 'rstar', 'mstar', 'tmag'))
    if not all((teff, rstar, mstar, tmag)) or sectors <= 0:
        return 0.0
    luminosity = rstar ** 2 * (teff / 5772.0) ** 4
    a = math.sqrt(luminosity / HZ_INSOLATION)
    period = 365.25 * math.sqrt(a ** 3 / mstar)
    rho = mstar / rstar ** 3
    duration_h = 13.0 * (period / 365.25) ** (1 / 3) * rho ** (-1 / 3)
    depth_ppm = (R_EARTH_SOLAR / rstar) ** 2 * 1e6
    transits = sectors * DAYS_PER_SECTOR / period
    return depth_ppm / noise_1h_ppm(tmag) * math.sqrt(duration_h) * math.sqrt(transits)
