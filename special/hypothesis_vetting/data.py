"""Common data basis for the extended vetting methods (read only).

One loader for all methods, so every hypothesis is compared on the same points with the same errors:

* all local light curves of a star (SPOC / TESS-SPOC under tess_fits, QLP and others, plus the lightkurve cache on
  the external disk "Astro"), one product per sector, the same quality mask and flux choice as
  special/deep_validation/deep_check.py (PDCSAP, else SYS_RM_FLUX, else SAP; SAP always kept);
* transit windows around every predicted event with data, with the production gap rule
  main/single_transit_search.near_gap and the gap edges inside the window.

Nothing in the database, matrix or dashboard is changed.
"""
from __future__ import annotations

import glob
import math
import os
import sys
from dataclasses import dataclass, field

import numpy as np
from astropy.io import fits

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, "main"))
from single_transit_search import CONFIG as GAP_CONFIG, near_gap  # noqa: E402  production gap rule

ROOT = "/Users/koni/astro_projects/tess_fits"
CACHE = "/Volumes/Astro/lightkurve/cache/mastDownload"
BAD = 1 | 2 | 4 | 8 | 16 | 32 | 128 | 1024 | 2048 | 4096   # same quality mask as deep_check.py


@dataclass
class Product:
    sector: int
    camera: int | None
    ccd: int | None
    provider: str            # SPOC, TESS-SPOC, QLP, OTHER
    flux_column: str
    path: str
    t: np.ndarray
    f: np.ndarray            # corrected flux (PDCSAP / SYS_RM / SAP), normalised
    sap: np.ndarray          # simple aperture flux, normalised
    err: np.ndarray          # flux errors (normalised) or NaN
    x: np.ndarray
    y: np.ndarray
    bkg: np.ndarray
    header: dict = field(default_factory=dict)


def provider_of(path: str) -> str:
    name = os.path.basename(path).lower()
    if "qlp" in name: return "QLP"
    if "tess-spoc" in name: return "TESS-SPOC"
    if name.startswith("tess") and name.endswith("_lc.fits"): return "SPOC"
    return "OTHER"


def read_product(path: str) -> Product | None:
    with fits.open(path, memmap=False) as h:
        d = h[1].data; names = set(d.names); hdr = h[0].header
        flux = "PDCSAP_FLUX" if "PDCSAP_FLUX" in names else "SYS_RM_FLUX" if "SYS_RM_FLUX" in names else "SAP_FLUX"
        errc = {"PDCSAP_FLUX": "PDCSAP_FLUX_ERR", "SAP_FLUX": "SAP_FLUX_ERR"}.get(flux)
        if errc not in names: errc = "DET_FLUX_ERR" if "DET_FLUX_ERR" in names else None
        cx = "MOM_CENTR1" if "MOM_CENTR1" in names else "SAP_X" if "SAP_X" in names else None
        cy = "MOM_CENTR2" if "MOM_CENTR2" in names else "SAP_Y" if "SAP_Y" in names else None
        t = np.array(d["TIME"], float); f = np.array(d[flux], float); sap = np.array(d["SAP_FLUX"], float)
        q = np.array(d["QUALITY"], int)
        e = np.array(d[errc], float) if errc else np.full(len(t), np.nan)
        x = np.array(d[cx], float) if cx else np.full(len(t), np.nan)
        y = np.array(d[cy], float) if cy else np.full(len(t), np.nan)
        b = np.array(d["SAP_BKG"], float) if "SAP_BKG" in names else np.full(len(t), np.nan)
        header = {k: hdr.get(k) for k in ("SECTOR", "CAMERA", "CCD", "TESSMAG", "TEFF", "RADIUS", "RA_OBJ", "DEC_OBJ")}
    g = np.isfinite(t) & np.isfinite(f) & np.isfinite(sap) & ((q & BAD) == 0) & (f > 0)
    if g.sum() < 50:
        return None
    mf, ms = np.median(f[g]), np.median(sap[g])
    return Product(sector=int(header["SECTOR"]), camera=header["CAMERA"], ccd=header["CCD"], provider=provider_of(path),
                   flux_column=flux, path=path, t=t[g], f=f[g] / mf, sap=sap[g] / ms, err=e[g] / mf, x=x[g], y=y[g],
                   bkg=b[g], header=header)


# SPOC 2-min first, then TESS-SPOC, then QLP: one product per sector, the most precise one
PREFERENCE = {"SPOC": 0, "TESS-SPOC": 1, "QLP": 2, "OTHER": 3}


def find_files(tic: int) -> list[str]:
    files = sorted(glob.glob(f"{ROOT}/**/*{tic:016d}*.fits", recursive=True))
    if os.path.isdir(CACHE):
        have = {os.path.basename(f) for f in files}
        files += sorted(f for f in glob.glob(f"{CACHE}/*/*{tic:016d}*/*{tic:016d}*.fits")
                        if ("_lc.fits" in f or "_llc.fits" in f) and os.path.basename(f) not in have)
    return [f for f in files if "_tp.fits" not in f]


def load_products(tic: int, providers: tuple[str, ...] | None = None) -> list[Product]:
    best: dict[int, Product] = {}
    for path in find_files(tic):
        try:
            p = read_product(path)
        except Exception:
            continue
        if p is None or (providers and p.provider not in providers):
            continue
        old = best.get(p.sector)
        if old is None or PREFERENCE[p.provider] < PREFERENCE[old.provider]:
            best[p.sector] = p
    return [best[s] for s in sorted(best)]


@dataclass
class Window:
    epoch: int
    sector: int
    provider: str
    tc: float                # predicted mid-time
    t: np.ndarray
    f: np.ndarray
    sap: np.ndarray
    err: np.ndarray
    x: np.ndarray
    y: np.ndarray
    gap_edges: list          # times where a gap of > gap_days ends (ramps start) or begins inside the window
    at_gap: bool             # production near_gap rule
    in_transit: int          # points within T14/2 of tc


def gap_edges(t: np.ndarray, gap: float) -> list[tuple[float, float]]:
    """(end of data before the gap, start of data after the gap) for every gap longer than `gap` days."""
    i = np.where(np.diff(t) > gap)[0]
    return [(float(t[k]), float(t[k + 1])) for k in i]


def windows(products: list[Product], period: float, t0: float, t14: float, half_width: float | None = None,
            min_in: int = 5) -> list[Window]:
    """Every predicted event with at least `min_in` points inside the transit, one window per event and sector."""
    hw = half_width or max(1.0, 3 * t14)
    out = []
    for p in products:
        n0 = math.floor((p.t.min() - t0) / period) - 1
        n1 = math.ceil((p.t.max() - t0) / period) + 1
        for n in range(n0, n1 + 1):
            tc = t0 + n * period
            w = np.abs(p.t - tc) < hw
            n_in = int((np.abs(p.t[w] - tc) < t14 / 2).sum())
            if n_in < min_in or w.sum() < 3 * min_in:
                continue
            edges = gap_edges(p.t[w], GAP_CONFIG["gap_days"])
            out.append(Window(epoch=n, sector=p.sector, provider=p.provider, tc=tc, t=p.t[w], f=p.f[w], sap=p.sap[w],
                              err=p.err[w], x=p.x[w], y=p.y[w], gap_edges=edges, at_gap=bool(near_gap(p.t, tc, t14)),
                              in_transit=n_in))
    return out
