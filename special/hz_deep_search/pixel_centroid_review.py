#!/usr/bin/env python3
"""Pixel and centroid review of the single-transit check list (HZ Deep Search, after Venner et al. 2026).

Experimental layer: production stays unchanged; output goes to dashboard/data/hz-deep-search/ only.

Per event (TESS FFI cutout of the sector that contains it, 17 x 17 px):
1. Scene model of the out-of-transit image: pixel-integrated Gaussian PSF at every TIC star (Tmag-weighted),
   common offset, width, flux scale and background fitted. Aligns catalogue and image.
2. Difference image: per pixel, quadratic baseline + box over the event core (local window).
3. Source test: the difference image is fitted with one PSF at each catalogue star (amplitude only) and with one
   PSF at a free position. Pixel noise and position errors come from control windows of the same sector (the same
   fit at times without the event), so red noise and systematics enter empirically.
4. Required eclipse depth of each star if it were the source (fitted amplitude / modelled star flux).
5. Flux-weighted centroid shift (r = 2 px) measured, and the shift expected for each candidate source.
6. Depth against aperture (1, 1.5, 2, 2.5 px).
7. Systematics: dips of other stars in the cutout at the same time, background excursion, quality flags,
   difference-image position in the first versus the second half of the event (moving object).

Verdict per event: ON_TARGET_COMPATIBLE, OFF_TARGET, SYSTEMATIC_SUSPECT, NOT_DETECTED_IN_FFI, UNRESOLVED.
Compatible with the target is not a confirmation: TESS pixels are 21", a background star blended inside the
target PSF cannot be excluded here.

  python3 special/hz_deep_search/pixel_centroid_review.py [--cache DIR] [--figures]
"""
from __future__ import annotations

# ---- Überblick (deutsch) ------------------------------------------------------------
# Pixel- und Schwerpunktprüfung der fünf Einzeltransit-Kandidaten aus SINGLE_TRANSIT_REVIEW.md.
# Je Ereignis: FFI-Ausschnitt des Sektors, Szenenmodell aller TIC-Sterne, Differenzbild, Quellentest
# (Zielstern gegen jeden Nachbarn), nötige Bedeckungstiefe je Stern, Schwerpunktverschiebung, Tiefe gegen
# Aperturgröße, Systematiktests. Fehler aus Kontrollfenstern desselben Sektors. Produktion unverändert.
# --------------------------------------------------------------------------------------

import argparse
import json
import math
import sys
import warnings
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares
from scipy.special import erf

SCRIPTS = Path(__file__).resolve().parents[2]
REVIEW = SCRIPTS / "dashboard" / "data" / "hz-deep-search" / "single_transit_review.json"
OUT = SCRIPTS / "dashboard" / "data" / "hz-deep-search" / "pixel_centroid_review.json"
FIGURES = SCRIPTS / "dashboard" / "data" / "hz-deep-search" / "pixel"

CHECKLIST = [149912916, 191402176, 20704268, 229707225, 315809345]
EVENT_SNR_MIN = 6.0           # events from the review that are examined (main event always)
CUTOUT = 17
FIT_RADIUS = 5.0              # px around the target used for scene and difference fits
DELTA_TMAG = 8.0              # fainter stars cannot produce a ~1e-3 dip even when fully eclipsed
QUALITY_MASK = 1 | 2 | 4 | 8 | 32 | 128   # attitude tweak, safe mode, coarse/earth point, desat, manual exclude
SECTOR1_START, SECTOR_DAYS = 1325.3, 27.4   # first guess only; sector coverage is verified on the data


# ---------------------------------------------------------------- data
def sector_guess(btjd: float) -> int:
    return int(round((btjd - SECTOR1_START) / SECTOR_DAYS + 0.5))


def tic_scene(tic: int):
    from astroquery.mast import Catalogs
    from astropy.coordinates import SkyCoord
    import astropy.units as u
    star = Catalogs.query_criteria(catalog="TIC", ID=tic)[0]
    coord = SkyCoord(float(star["ra"]), float(star["dec"]), unit="deg")
    near = Catalogs.query_region(coord, radius=4.5 * u.arcmin, catalog="TIC")
    rows = []
    for r in near:
        if r["objType"] != "STAR" or not np.isfinite(r["Tmag"]):
            continue
        if float(r["Tmag"]) > float(star["Tmag"]) + DELTA_TMAG:
            continue
        rows.append({"tic": int(r["ID"]), "ra": float(r["ra"]), "dec": float(r["dec"]),
                     "pmra": float(r["pmRA"]) if np.isfinite(r["pmRA"]) else 0.0,
                     "pmdec": float(r["pmDEC"]) if np.isfinite(r["pmDEC"]) else 0.0,
                     "tmag": float(r["Tmag"]), "sepArcsec": float(r["dstArcSec"]),
                     "target": int(r["ID"]) == tic})
    info = {"tmag": float(star["Tmag"]), "teff": float(star["Teff"]), "radius": float(star["rad"]),
            "contratio": float(star["contratio"]) if np.isfinite(star["contratio"]) else None,
            "gaia": str(star["GAIA"])}
    return info, sorted(rows, key=lambda r: r["sepArcsec"])


def cutout_for(tic: int, ra: float, dec: float, sectors: list[int], t0: float, cache: Path):
    """FFI cutout of the sector whose data cover t0."""
    from astroquery.mast import Tesscut
    from astropy.coordinates import SkyCoord
    from astropy.io import fits
    coord = SkyCoord(ra, dec, unit="deg")
    guess = sector_guess(t0)
    order = sorted(sectors, key=lambda s: abs(s - guess))[:4]
    cache.mkdir(parents=True, exist_ok=True)
    for sector in order:
        path = cache / f"tic{tic}_s{sector:04d}_{CUTOUT}.fits"
        if not path.exists():
            got = Tesscut.download_cutouts(coordinates=coord, size=CUTOUT, sector=sector, path=str(cache))
            Path(got["Local Path"][0]).rename(path)
        with fits.open(path) as h:
            time = np.asarray(h[1].data["TIME"], float)
        ok = np.isfinite(time)
        if ok.any() and time[ok].min() - 0.5 <= t0 <= time[ok].max() + 0.5:
            return sector, path
    return None, None


def load_cutout(path: Path):
    from astropy.io import fits
    from astropy.wcs import WCS
    with fits.open(path) as h:
        d = h[1].data
        out = {"time": np.asarray(d["TIME"], float), "flux": np.asarray(d["FLUX"], float),
               "bkg": np.asarray(d["FLUX_BKG"], float), "quality": np.asarray(d["QUALITY"], int)}
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            out["wcs"] = WCS(h[2].header)
        out["camera"], out["ccd"] = h[0].header.get("CAMERA"), h[0].header.get("CCD")
    return out


def star_pixels(stars, wcs, btjd):
    from astropy.coordinates import SkyCoord
    from astropy.time import Time
    import astropy.units as u
    years = (Time(btjd + 2457000, format="jd").jyear - 2000.0)
    xs, ys = [], []
    for s in stars:  # TIC positions are epoch 2000
        dec = s["dec"] + s["pmdec"] * years / 3.6e6
        ra = s["ra"] + s["pmra"] * years / 3.6e6 / max(math.cos(math.radians(s["dec"])), 1e-6)
        x, y = wcs.world_to_pixel(SkyCoord(ra, dec, unit="deg"))
        xs.append(float(x)), ys.append(float(y))
    return np.array(xs), np.array(ys)


# ---------------------------------------------------------------- PSF
def psf(shape, x0, y0, sigma):
    """Pixel-integrated circular Gaussian with unit total flux; pixel centres at integers."""
    yy, xx = np.indices(shape)
    s = sigma * math.sqrt(2)
    fx = 0.5 * (erf((xx + 0.5 - x0) / s) - erf((xx - 0.5 - x0) / s))
    fy = 0.5 * (erf((yy + 0.5 - y0) / s) - erf((yy - 0.5 - y0) / s))
    return fx * fy


def fit_scene(image, xs, ys, weights, region):
    """image ~ scale * sum_i w_i PSF(x_i+dx, y_i+dy, sigma) + background."""
    def model(p):
        scale, dx, dy, sigma, bg = p
        m = sum(w * psf(image.shape, x + dx, y + dy, sigma) for x, y, w in zip(xs, ys, weights))
        return scale * m + bg
    good = region & np.isfinite(image)
    peak = np.nanmax(image[good])
    p0 = [peak * 3, 0, 0, 0.9, np.nanmedian(image[good])]
    res = least_squares(lambda p: (model(p) - image)[good], p0,
                        bounds=([0, -1.5, -1.5, 0.4, -np.inf], [np.inf, 1.5, 1.5, 2.5, np.inf]))
    scale, dx, dy, sigma, bg = res.x
    return {"scale": float(scale), "dx": float(dx), "dy": float(dy), "sigma": float(sigma), "background": float(bg),
            "model": model(res.x)}


# ---------------------------------------------------------------- event measurements
def box_fit(t, values, inside):
    """Least squares of values (n, ...) on [1, t, t^2, -inside]; returns depth coefficient and residual scatter."""
    design = np.column_stack([np.ones_like(t), t, t * t, -inside.astype(float)])
    flat = values.reshape(len(t), -1)
    coef, *_ = np.linalg.lstsq(design, flat, rcond=None)
    return coef[3].reshape(values.shape[1:])


def window(time, center, half):
    return np.abs(time - center) <= half


def event_arrays(data, good, center, duration, half):
    sel = good & window(data["time"], center, half)
    t = data["time"][sel] - center
    core = np.abs(t) <= 0.4 * duration
    keep = core | (np.abs(t) >= 0.75 * duration)
    return sel, t[keep], core[keep], keep


def control_centers(time, good, t0, duration, half):
    """Control event times in the same sector: full local window and enough in- and out-of-core cadences."""
    tg = time[good]
    centers = []
    for c in np.arange(tg.min() + half, tg.max() - half, 0.25):
        if abs(c - t0) < half + duration:
            continue
        local = tg[np.abs(tg - c) <= half]
        core = np.abs(local - c) <= 0.4 * duration
        if core.sum() >= 0.6 * expected_count(duration * 0.8, tg) and (~core).sum() >= 20:
            # two-sided baseline
            if (local < c - 0.75 * duration).sum() >= 5 and (local > c + 0.75 * duration).sum() >= 5:
                centers.append(float(c))
    return centers


def expected_count(span, tg):
    cadence = np.median(np.diff(tg))
    return span / cadence


def difference_image(data, good, center, duration, half):
    sel, t, core, keep = event_arrays(data, good, center, duration, half)
    cube = data["flux"][sel][keep]
    finite = np.all(np.isfinite(cube), axis=(1, 2))
    if core[finite].sum() < 3 or (~core[finite]).sum() < 10:
        return None
    return box_fit(t[finite], cube[finite], core[finite])


def photometry(cube, mask, bgmask):
    bg = np.nanmedian(cube[:, bgmask], axis=1)
    return np.nansum(cube[:, mask], axis=1) - mask.sum() * bg


def centroid(cube, mask, bgmask):
    bg = np.nanmedian(cube[:, bgmask], axis=1)[:, None, None]
    img = np.where(mask, cube - bg, 0.0)
    yy, xx = np.indices(cube.shape[1:])
    tot = img.sum(axis=(1, 2))
    return (img * xx).sum(axis=(1, 2)) / tot, (img * yy).sum(axis=(1, 2)) / tot


def series_depth(data, good, center, duration, half, series, time=None):
    time = data["time"] if time is None else time
    sel = good & window(time, center, half)
    t = time[sel] - center
    core = np.abs(t) <= 0.4 * duration
    keep = (core | (np.abs(t) >= 0.75 * duration)) & np.isfinite(series[sel])
    if core[keep].sum() < 3 or (~core[keep]).sum() < 10:
        return None
    return float(box_fit(t[keep], series[sel][keep][:, None], core[keep])[0])


def fit_sources(diff, sigma_pix, xs, ys, psf_sigma, region, controls):
    """Amplitude-only fit at each star; free-position fit with control-based position errors."""
    good = region & np.isfinite(diff) & (sigma_pix > 0)
    w = 1.0 / sigma_pix[good]
    chi = []
    for x, y in zip(xs, ys):
        g = psf(diff.shape, x, y, psf_sigma)[good]
        a = float(np.sum(g * diff[good] * w * w) / np.sum(g * g * w * w))
        chi.append((a, float(np.sum(((diff[good] - a * g) * w) ** 2))))
    null = float(np.sum((diff[good] * w) ** 2))

    def free(image):
        tgt = int(np.argmin(np.hypot(xs - xs[0], ys - ys[0])))
        p0 = [max(float(np.nansum(image[good])), 1e-3), xs[tgt], ys[tgt]]

        def resid(p):
            return ((image - p[0] * psf(image.shape, p[1], p[2], psf_sigma))[good]) * w
        r = least_squares(resid, p0, bounds=([-np.inf, xs[0] - FIT_RADIUS, ys[0] - FIT_RADIUS],
                                             [np.inf, xs[0] + FIT_RADIUS, ys[0] + FIT_RADIUS]))
        return r.x
    best = free(diff)
    model = best[0] * psf(diff.shape, best[1], best[2], psf_sigma)
    sims = np.array([free(model + c) for c in controls])
    sx = float(1.4826 * np.median(np.abs(sims[:, 1] - np.median(sims[:, 1]))))
    sy = float(1.4826 * np.median(np.abs(sims[:, 2] - np.median(sims[:, 2]))))
    return chi, null, best, (sx, sy)


def analyse_event(tic, event, info, stars, data, sector):
    t0, duration = event["time"], event["durationDays"]
    half = max(1.0, 3 * duration)
    time = data["time"]
    good = np.isfinite(time) & ((data["quality"] & QUALITY_MASK) == 0) & np.all(np.isfinite(data["flux"]), axis=(1, 2))
    xs, ys = star_pixels(stars, data["wcs"], t0)
    shape = data["flux"].shape[1:]
    tx, ty = xs[0], ys[0]
    yy, xx = np.indices(shape)
    region = np.hypot(xx - tx, yy - ty) <= FIT_RADIUS
    flags = []

    # local quality / coverage
    loc = np.isfinite(time) & window(time, t0, half)
    bits = int(np.bitwise_or.reduce(data["quality"][loc & window(time, t0, 0.6 * duration)])) if loc.any() else 0
    core_n = int((good & window(time, t0, 0.4 * duration)).sum())
    near = np.isfinite(time) & window(time, t0, duration / 2 + 0.2)
    if np.any(data["quality"][near] & 32):
        flags.append("MOMENTUM_DUMP_NEAR_EVENT")
    before = (good & (time >= t0 - half) & (time <= t0 - 0.75 * duration)).sum()
    after = (good & (time <= t0 + half) & (time >= t0 + 0.75 * duration)).sum()
    need = 0.5 * duration / np.median(np.diff(time[good]))
    if before < need or after < need:
        flags.append("DATA_EDGE_OR_GAP")
    core_window = np.sort(time[good & window(time, t0, 0.5 * duration)])
    if len(core_window) < 0.5 * duration / np.median(np.diff(time[good])):
        flags.append("EVENT_POORLY_SAMPLED")
    if bits & QUALITY_MASK & ~32:
        flags.append("QUALITY_FLAGS_IN_EVENT")

    # scene model on the out-of-transit median image
    oot = good & window(time, t0, half) & ~window(time, t0, 0.75 * duration)
    image = np.nanmedian(data["flux"][oot], axis=0)
    weights = 10 ** (-0.4 * (np.array([s["tmag"] for s in stars]) - info["tmag"]))
    inside_img = (xs > -3) & (xs < shape[1] + 2) & (ys > -3) & (ys < shape[0] + 2)
    scene = fit_scene(image, xs[inside_img], ys[inside_img], weights[inside_img], region)
    xs, ys = xs + scene["dx"], ys + scene["dy"]
    tx, ty = xs[0], ys[0]
    region = np.hypot(xx - tx, yy - ty) <= FIT_RADIUS
    star_flux = scene["scale"] * weights  # e/s of each star (total, PSF-integrated)

    # data gaps next to the event (momentum dumps, orbit gaps): edges within dur/2 + 0.3 d
    tg = time[good]
    cadence = float(np.median(np.diff(tg)))
    gap_idx = np.where(np.diff(tg) > 5 * cadence)[0]
    gaps = [(float(tg[i]), float(tg[i + 1])) for i in gap_idx]
    reach = duration / 2 + 0.3
    near_gaps = [g for g in gaps if g[1] >= t0 - reach and g[0] <= t0 + reach]
    gap_info = None
    if near_gaps:
        dist = min(min(abs(g[0] - t0), abs(g[1] - t0)) if not (g[0] <= t0 <= g[1]) else 0.0 for g in near_gaps)
        gap_info = {"nearestEdgeHours": dist * 24, "gapsHours": [(g[1] - g[0]) * 24 for g in near_gaps]}
        flags.append("ADJACENT_TO_GAP")
    own_gap = min(near_gaps, key=lambda g: min(abs(g[0] - t0), abs(g[1] - t0))) if near_gaps else None
    matched_centers = []
    if own_gap is not None:
        own_len = own_gap[1] - own_gap[0]
        before_gap = t0 < own_gap[0]
        for g in gaps:
            if g == own_gap or (g[1] - g[0]) < 0.5 * own_len:
                continue
            c = g[0] - (own_gap[0] - t0) if before_gap else g[1] + (t0 - own_gap[1])
            if abs(c - t0) > 2 * half and tg.min() <= c <= tg.max() and (good & window(time, c, 0.4 * duration)).sum() >= 3:
                matched_centers.append(float(c))

    # difference image and control difference images
    diff = difference_image(data, good, t0, duration, half)
    if diff is None:
        return {"time": t0, "sector": sector, "verdict": "NOT_DETECTED_IN_FFI", "reason": "no core coverage in FFI",
                "flags": flags}
    centers = control_centers(time, good, t0, duration, half)
    controls = [d for d in (difference_image(data, good, c, duration, half) for c in centers) if d is not None]
    if len(controls) < 8:
        return {"time": t0, "sector": sector, "verdict": "UNRESOLVED", "reason": f"only {len(controls)} control windows",
                "flags": flags}
    controls = np.array(controls)
    sigma_pix = 1.4826 * np.median(np.abs(controls - np.median(controls, axis=0)), axis=0)

    # photometric depth per aperture (relative), errors from controls
    bgmask = (np.hypot(xx - tx, yy - ty) >= 4) & (scene["model"] - scene["background"] < 0.01 * scene["scale"])
    if bgmask.sum() < 20:
        bgmask = np.hypot(xx - tx, yy - ty) >= 5
    apertures = {}
    for r in (1.0, 1.5, 2.0, 2.5):
        mask = np.hypot(xx - tx, yy - ty) <= r
        lc = photometry(data["flux"], mask, bgmask)
        norm = np.nanmedian(lc[oot])
        rel = lc / norm
        d = series_depth(data, good, t0, duration, half, rel)
        cd = [series_depth(data, good, c, duration, half, rel) for c in centers]
        cd = np.array([v for v in cd if v is not None])
        err = float(1.4826 * np.median(np.abs(cd - np.median(cd))))
        model_tot = float(np.sum((scene["model"] - scene["background"])[mask]))
        model_tgt = float(scene["scale"] * np.sum(psf(shape, tx, ty, scene["sigma"])[mask]))
        apertures[f"r{r:g}"] = {"depthPpm": d * 1e6 if d is not None else None, "errorPpm": err * 1e6,
                                "snr": d / err if d is not None and err > 0 else None,
                                "targetFluxFraction": model_tgt / model_tot if model_tot > 0 else None,
                                "controlFalseAlarmFraction": float(np.mean(cd >= d)) if d is not None else None}
    ref = apertures["r1.5"]
    ffi_snr = ref["snr"] or 0.0

    # jitter model: diff = A * PSF(target) + Bx dI/dx + By dI/dy + c ; A is the jitter-corrected dimming
    sel_inside = inside_img

    def scene_image(dx, dy):
        return scene["scale"] * sum(w * psf(shape, x + dx, y + dy, scene["sigma"])
                                    for x, y, w in zip(xs[sel_inside], ys[sel_inside], weights[sel_inside]))
    h = 0.05
    gx = (scene_image(h, 0) - scene_image(-h, 0)) / (2 * h)
    gy = (scene_image(0, h) - scene_image(0, -h)) / (2 * h)
    pt = psf(shape, tx, ty, scene["sigma"])
    fit_mask = region & np.isfinite(diff) & (sigma_pix > 0)

    def jitter_fit(image):
        wv = 1 / sigma_pix[fit_mask]
        design = np.column_stack([pt[fit_mask], gx[fit_mask], gy[fit_mask], np.ones(fit_mask.sum())]) * wv[:, None]
        coef, *_ = np.linalg.lstsq(design, image[fit_mask] * wv, rcond=None)
        full = float(np.sum((image[fit_mask] * wv - design @ coef) ** 2))
        only = design[:, [0, 3]]
        c2, *_ = np.linalg.lstsq(only, image[fit_mask] * wv, rcond=None)
        psf_only = float(np.sum((image[fit_mask] * wv - only @ c2) ** 2))
        return coef, full, psf_only
    jc, jfull, jpsf = jitter_fit(diff)
    cj = np.array([jitter_fit(c)[0][0] for c in controls])
    jerr = float(1.4826 * np.median(np.abs(cj - np.median(cj))))
    jitter = {"depthPpm": float(jc[0] / star_flux[0] * 1e6), "snr": float((jc[0] - np.median(cj)) / jerr) if jerr > 0 else None,
              "shiftPx": [float(jc[1] / star_flux[0]), float(jc[2] / star_flux[0])],
              "chi2PsfOnly": jpsf, "chi2WithJitter": jfull,
              "jitterShare": float(1 - jfull / jpsf) if jpsf > 0 else None}

    # gap-matched controls: same distance to an equally long gap in the same sector
    gap_matched = None
    if matched_centers:
        mask25 = np.hypot(xx - tx, yy - ty) <= 2.5
        lc25 = photometry(data["flux"], mask25, bgmask)
        rel25 = lc25 / np.nanmedian(lc25[oot])
        ev_depth = series_depth(data, good, t0, duration, half, rel25)
        ctrl = []
        for c in matched_centers:
            dimg = difference_image(data, good, c, duration, half)
            cd = series_depth(data, good, c, duration, half, rel25)
            ctrl.append({"time": c, "depthR25Ppm": cd * 1e6 if cd is not None else None,
                         "jitterDepthPpm": float(jitter_fit(dimg)[0][0] / star_flux[0] * 1e6) if dimg is not None else None})
        vals = [abs(v["depthR25Ppm"]) for v in ctrl if v["depthR25Ppm"] is not None]
        jvals = [abs(v["jitterDepthPpm"]) for v in ctrl if v["jitterDepthPpm"] is not None]
        gap_matched = {"n": len(ctrl), "eventDepthR25Ppm": ev_depth * 1e6 if ev_depth is not None else None,
                       "eventJitterDepthPpm": jitter["depthPpm"], "controls": ctrl,
                       "fractionR25AtLeastAsLarge": float(np.mean([v >= abs(ev_depth) for v in vals])) if vals and ev_depth is not None else None,
                       "fractionJitterAtLeastAsLarge": float(np.mean([v >= abs(jitter["depthPpm"]) for v in jvals])) if jvals else None}
        frac = gap_matched["fractionR25AtLeastAsLarge"]
        if frac is not None and frac >= 0.25:
            flags.append("GAP_CONTROLS_AS_LARGE")

    # source test
    chi, null, best, (sx, sy) = fit_sources(diff, sigma_pix, xs, ys, scene["sigma"], region, controls)
    candidates = []
    for i, s in enumerate(stars):
        if not np.hypot(xs[i] - tx, ys[i] - ty) <= FIT_RADIUS + 1.5:
            continue
        a, c2 = chi[i]
        candidates.append({"tic": s["tic"], "target": s["target"], "tmag": s["tmag"],
                           "sepArcsec": round(s["sepArcsec"], 1), "x": round(float(xs[i]), 2), "y": round(float(ys[i]), 2),
                           "amplitude": a, "chi2": c2, "requiredDepth": a / star_flux[i] if star_flux[i] > 0 else None})
    best_chi = min(c["chi2"] for c in candidates)
    for c in candidates:
        c["deltaChi2"] = c["chi2"] - best_chi
    tgt = next(c for c in candidates if c["target"])
    offset_px = float(np.hypot(best[1] - tx, best[2] - ty))
    offset_sig = float(np.hypot((best[1] - tx) / max(sx, 1e-3), (best[2] - ty) / max(sy, 1e-3)))

    # centroid shift: measured vs expected for target and the best neighbour
    cmask = np.hypot(xx - tx, yy - ty) <= 2.0
    cx, cy = centroid(data["flux"], cmask, bgmask)
    mx = series_depth(data, good, t0, duration, half, cx)
    my = series_depth(data, good, t0, duration, half, cy)
    cdx = np.array([v for v in (series_depth(data, good, c, duration, half, cx) for c in centers) if v is not None])
    cdy = np.array([v for v in (series_depth(data, good, c, duration, half, cy) for c in centers) if v is not None])
    ex = float(1.4826 * np.median(np.abs(cdx - np.median(cdx))))
    ey = float(1.4826 * np.median(np.abs(cdy - np.median(cdy))))
    base = scene["model"] - scene["background"]

    def model_centroid(img):
        im = np.where(cmask, img, 0.0)
        return float((im * xx).sum() / im.sum()), float((im * yy).sum() / im.sum())
    c_oot = model_centroid(base)
    for c in candidates:
        i = next(k for k, s in enumerate(stars) if s["tic"] == c["tic"])
        c_in = model_centroid(base - c["amplitude"] * psf(shape, xs[i], ys[i], scene["sigma"]))
        # series_depth returns (out - in) so the expected value is c_oot - c_in
        c["expectedCentroidShift"] = [c_oot[0] - c_in[0], c_oot[1] - c_in[1]]
        c["centroidZ"] = float(math.hypot((mx - c["expectedCentroidShift"][0]) / max(ex, 1e-6),
                                          (my - c["expectedCentroidShift"][1]) / max(ey, 1e-6)))

    # systematics: other stars, background, halves
    others = []
    for i, s in enumerate(stars):
        if s["target"] or not (2 <= xs[i] <= shape[1] - 3 and 2 <= ys[i] <= shape[0] - 3):
            continue
        if np.hypot(xs[i] - tx, ys[i] - ty) < 3.5 or s["tmag"] > info["tmag"] + 2.5:
            continue
        mask = np.hypot(xx - xs[i], yy - ys[i]) <= 1.5
        lc = photometry(data["flux"], mask, bgmask)
        rel = lc / np.nanmedian(lc[oot])
        d = series_depth(data, good, t0, duration, half, rel)
        cd = np.array([v for v in (series_depth(data, good, c, duration, half, rel) for c in centers) if v is not None])
        err = float(1.4826 * np.median(np.abs(cd - np.median(cd))))
        if d is not None and err > 0:
            others.append({"tic": s["tic"], "tmag": s["tmag"], "depthPpm": d * 1e6, "snr": d / err})
        if len(others) >= 6:
            break
    bkg_series = np.nanmedian(data["bkg"], axis=(1, 2))
    bd = series_depth(data, good, t0, duration, half, -bkg_series)  # positive = background brighter in event
    bc = np.array([v for v in (series_depth(data, good, c, duration, half, -bkg_series) for c in centers) if v is not None])
    bz = float((bd - np.median(bc)) / (1.4826 * np.median(np.abs(bc - np.median(bc))))) if bd is not None else None
    allimg = np.where(np.isfinite(data["flux"]), data["flux"], 0.0)
    tot = allimg.sum(axis=(1, 2))
    px, py = (allimg * xx).sum(axis=(1, 2)) / tot, (allimg * yy).sum(axis=(1, 2)) / tot
    pointing = {}
    for name, series in (("x", px), ("y", py)):
        v = series_depth(data, good, t0, duration, half, series)
        cv = np.array([u for u in (series_depth(data, good, c, duration, half, series) for c in centers) if u is not None])
        sc = 1.4826 * np.median(np.abs(cv - np.median(cv)))
        pointing[name] = float((v - np.median(cv)) / sc) if v is not None and sc > 0 else None
    if any(z is not None and abs(z) >= 4 for z in pointing.values()):
        flags.append("POINTING_SHIFT")
    if others and np.median([o["snr"] for o in others]) >= 3:
        flags.append("OTHER_STARS_DIP")
    if bz is not None and abs(bz) >= 4:
        flags.append("BACKGROUND_EXCURSION")

    halves = []
    for sign in (-1, 1):
        sel, t, core, keep = event_arrays(data, good, t0, duration, half)
        part = core & (np.sign(t) == sign)
        use = part | ~core
        cube = data["flux"][sel][keep][use]
        if part.sum() >= 3:
            dh = box_fit(t[use], cube, part[use])
            _, _, bh, _ = fit_sources(dh, sigma_pix * math.sqrt(2), xs, ys, scene["sigma"], region, controls[:12])
            halves.append([float(bh[1]), float(bh[2])])
    if len(halves) == 2 and ffi_snr >= 8 and math.hypot(halves[0][0] - halves[1][0], halves[0][1] - halves[1][1]) > 1.5:
        flags.append("MOVING_SOURCE_HINT")

    # verdict
    neighbours_ok = [c for c in candidates if not c["target"] and c["deltaChi2"] < 9
                     and c["requiredDepth"] is not None and 0 < c["requiredDepth"] <= 1.0]
    jsnr = jitter["snr"] or 0.0
    systematic = any(f in flags for f in ("OTHER_STARS_DIP", "BACKGROUND_EXCURSION", "MOVING_SOURCE_HINT", "POINTING_SHIFT"))
    pointing_like = systematic or (("ADJACENT_TO_GAP" in flags or "MOMENTUM_DUMP_NEAR_EVENT" in flags)
                                   and (jitter["jitterShare"] or 0) > 0.5)
    if "GAP_CONTROLS_AS_LARGE" in flags:
        verdict = "SYSTEMATIC_SUSPECT"
    elif pointing_like and jsnr < 5:
        verdict = "SYSTEMATIC_SUSPECT"
    elif ffi_snr < 3 and jsnr < 3:
        verdict = "NOT_DETECTED_IN_FFI"
    elif systematic:
        verdict = "SYSTEMATIC_SUSPECT"
    elif tgt["deltaChi2"] >= 9 and offset_sig >= 3 and offset_px >= 1.0:
        verdict = "OFF_TARGET"
    elif tgt["deltaChi2"] < 4 and offset_sig < 3 and tgt["centroidZ"] < 3:
        verdict = "ON_TARGET_COMPATIBLE"
    else:
        verdict = "UNRESOLVED"
    return {
        "time": t0, "durationHours": round(duration * 24, 2), "reviewSnrRed": event["snrRed"],
        "reviewDepthPpm": event["depthPpm"], "sector": sector, "camera": data["camera"], "ccd": data["ccd"],
        "coreCadences": core_n, "controlWindows": len(controls), "flags": flags, "pixelVerdict": verdict,
        "scene": {k: round(v, 3) for k, v in scene.items() if k != "model"},
        "apertures": apertures, "ffiSnr": ffi_snr,
        "differenceFit": {"x": float(best[1]), "y": float(best[2]), "targetX": float(tx), "targetY": float(ty),
                          "offsetPixels": offset_px, "offsetArcsec": offset_px * 21.0, "offsetSigma": offset_sig,
                          "positionErrorPixels": [sx, sy], "halves": halves},
        "centroidShift": {"measured": [mx, my], "error": [ex, ey]},
        "background": {"z": bz}, "pointingZ": pointing, "gap": gap_info, "jitterCorrected": jitter, "gapMatched": gap_matched,
        "_matched_centers": matched_centers, "otherStars": others,
        "sources": sorted(candidates, key=lambda c: c["chi2"]),
        "neighboursNotExcluded": [c["tic"] for c in neighbours_ok],
        "_plot": {"image": image, "diff": diff, "sigma": sigma_pix, "xs": xs, "ys": ys, "stars": stars,
                  "data": data, "good": good, "half": half, "cmask": cmask, "bgmask": bgmask, "cx": cx, "cy": cy},
    }


def spoc_check(tic, sector, event, cache: Path, matched_centers=()):
    """SPOC 2-min light curve of the same sector, if it exists: SAP/PDCSAP depth and centroid shift, control-based."""
    from astroquery.mast import Observations
    from astropy.io import fits
    path = cache / f"spoc_tic{tic}_s{sector:04d}_lc.fits"
    if not path.exists():
        obs = Observations.query_criteria(obs_collection="TESS", dataproduct_type="timeseries", provenance_name="SPOC",
                                          target_name=str(tic), sequence_number=sector)
        if len(obs) == 0:
            return None
        prods = Observations.filter_products(Observations.get_product_list(obs), productSubGroupDescription="LC")
        prods = prods[[("fast" not in str(n)) for n in prods["productFilename"]]]
        if len(prods) == 0:
            return None
        got = Observations.download_products(prods[:1], download_dir=str(cache / "spoc"))
        Path(got["Local Path"][0]).rename(path)
    with fits.open(path) as h:
        d = h[1].data
        time = np.asarray(d["TIME"], float)
        cols = {k: np.asarray(d[k], float) for k in ("SAP_FLUX", "PDCSAP_FLUX", "MOM_CENTR1", "MOM_CENTR2")}
        quality = np.asarray(d["QUALITY"], int)
    t0, duration = event["time"], event["durationDays"]
    half = max(1.0, 3 * duration)
    good = np.isfinite(time) & ((quality & QUALITY_MASK) == 0) & np.isfinite(cols["PDCSAP_FLUX"])
    if (good & window(time, t0, 0.4 * duration)).sum() < 10:
        return {"sector": sector, "status": "NO_CORE_COVERAGE"}
    centers = control_centers(time, good, t0, duration, half)
    holder = {"time": time}
    out = {"sector": sector, "status": "MEASURED", "controlWindows": len(centers)}
    for name in ("SAP_FLUX", "PDCSAP_FLUX", "MOM_CENTR1", "MOM_CENTR2"):
        series = cols[name] / np.nanmedian(cols[name][good]) if "FLUX" in name else cols[name]
        v = series_depth(holder, good, t0, duration, half, series)
        cv = np.array([u for u in (series_depth(holder, good, c, duration, half, series) for c in centers) if u is not None])
        sc = float(1.4826 * np.median(np.abs(cv - np.median(cv)))) if len(cv) >= 8 else None
        key = {"SAP_FLUX": "sap", "PDCSAP_FLUX": "pdcsap", "MOM_CENTR1": "centroidColumn", "MOM_CENTR2": "centroidRow"}[name]
        if "FLUX" in name:
            out[key] = {"depthPpm": v * 1e6 if v is not None else None, "errorPpm": sc * 1e6 if sc else None,
                        "snr": v / sc if v is not None and sc else None}
            gm = [series_depth(holder, good, c, duration, half, series) for c in matched_centers]
            gm = [g * 1e6 for g in gm if g is not None]
            if gm:
                out[key]["gapMatchedDepthsPpm"] = gm
                out[key]["gapMatchedFractionAtLeastAsLarge"] = float(np.mean([abs(g) >= abs(v * 1e6) for g in gm])) if v is not None else None
        else:
            out[key] = {"shiftPx": v, "z": (v - float(np.median(cv))) / sc if v is not None and sc else None}
    return out


SYSTEMATIC_FLAGS = ("POINTING_SHIFT", "ADJACENT_TO_GAP", "MOMENTUM_DUMP_NEAR_EVENT", "OTHER_STARS_DIP",
                    "BACKGROUND_EXCURSION", "MOVING_SOURCE_HINT", "GAP_CONTROLS_AS_LARGE")


def final_verdict(res):
    """Combine pixel tests with the jitter-robust large-aperture photometry (FFI r = 2.5 px, SPOC SAP)."""
    flags = list(res.get("flags", []))
    spoc = res.get("spoc2min") or {}
    robust = [res["apertures"]["r2.5"]["snr"]]
    if spoc.get("status") == "MEASURED":
        robust.append(spoc["sap"]["snr"])
        if any(abs(spoc[k]["z"] or 0) >= 5 for k in ("centroidColumn", "centroidRow")):
            flags.append("SPOC_CENTROID_SHIFT")
    robust = [r for r in robust if r is not None]
    res["robustSnr"] = max(robust) if robust else None
    systematic = [f for f in flags if f in SYSTEMATIC_FLAGS or f == "SPOC_CENTROID_SHIFT"]
    if systematic:
        res["verdict"] = "SYSTEMATIC_SUSPECT"
        res["reason"] = "event next to data gap / pointing change: " + ", ".join(systematic)
    elif (res["robustSnr"] or 0) < 3:
        res["verdict"] = "NOT_DETECTED_IN_FFI"
        res["reason"] = "no dip >= 3 sigma in large-aperture photometry"
    else:
        res["verdict"] = res["pixelVerdict"]
        res["reason"] = "pixel source test"
    res["flags"] = flags
    return res


def plot_event(tic, ev, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    p = ev["_plot"]
    d, t0 = p["data"], ev["time"]
    fig, ax = plt.subplots(2, 3, figsize=(14, 8.5))
    ext = dict(origin="lower", interpolation="nearest")
    for a, img, title in ((ax[0, 0], np.log10(np.clip(p["image"], 1, None)), "Bild außerhalb (log)"),
                          (ax[0, 1], p["diff"], "Differenzbild (außen − innen)"),
                          (ax[0, 2], p["diff"] / p["sigma"], "Differenz / σ (Kontrollen)")):
        im = a.imshow(img, cmap="viridis" if a is ax[0, 0] else "RdBu_r", **ext,
                      **({} if a is ax[0, 0] else {"vmin": -np.nanmax(abs(img)), "vmax": np.nanmax(abs(img))}))
        fig.colorbar(im, ax=a, fraction=0.046)
        sel = (p["xs"] > -0.5) & (p["xs"] < img.shape[1] - .5) & (p["ys"] > -.5) & (p["ys"] < img.shape[0] - .5)
        a.scatter(p["xs"][sel][1:], p["ys"][sel][1:], s=18, facecolors="none", edgecolors="w")
        a.scatter([p["xs"][0]], [p["ys"][0]], marker="+", s=120, c="r")
        a.scatter([ev["differenceFit"]["x"]], [ev["differenceFit"]["y"]], marker="x", s=80, c="k")
        a.set_title(title, fontsize=10)
    time = d["time"]
    loc = p["good"] & (np.abs(time - t0) <= p["half"])
    lc = photometry(d["flux"], np.hypot(*np.meshgrid(np.arange(d["flux"].shape[2]) - p["xs"][0],
                                                     np.arange(d["flux"].shape[1]) - p["ys"][0])) <= 1.5, p["bgmask"])
    ax[1, 0].plot(time[loc] - t0, lc[loc] / np.nanmedian(lc[loc]), ".", ms=3)
    ax[1, 0].axvspan(-ev["durationHours"] / 48, ev["durationHours"] / 48, color="orange", alpha=.2)
    ax[1, 0].set_title(f"FFI-Photometrie r=1,5 px (S{ev['sector']}), SNR {ev['ffiSnr']:.1f}", fontsize=10)
    ax[1, 0].set_xlabel("t − t0 [d]")
    for k, (c, lab) in enumerate(((p["cx"], "x"), (p["cy"], "y"))):
        v = c[loc]
        ax[1, 1].plot(time[loc] - t0, v - np.nanmedian(v) + 0.02 * k, ".", ms=3, label=f"Schwerpunkt {lab}")
    ax[1, 1].axvspan(-ev["durationHours"] / 48, ev["durationHours"] / 48, color="orange", alpha=.2)
    ax[1, 1].legend(fontsize=8)
    ax[1, 1].set_title("Schwerpunkt (r = 2 px)", fontsize=10)
    rs = [1, 1.5, 2, 2.5]
    dep = [ev["apertures"][f"r{r:g}"]["depthPpm"] for r in rs]
    err = [ev["apertures"][f"r{r:g}"]["errorPpm"] for r in rs]
    ax[1, 2].errorbar(rs, dep, err, fmt="o")
    ax[1, 2].axhline(ev["reviewDepthPpm"], ls="--", c="gray", label="Review-Tiefe")
    ax[1, 2].set_xlabel("Aperturradius [px]")
    ax[1, 2].set_ylabel("Tiefe [ppm]")
    ax[1, 2].legend(fontsize=8)
    ax[1, 2].set_title("Tiefe gegen Apertur", fontsize=10)
    fig.suptitle(f"TIC {tic} · t0 {t0:.3f} BTJD · {ev['verdict']}", fontsize=12)
    fig.tight_layout()
    fig.savefig(path, dpi=90)
    plt.close(fig)


def clean(o):
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items() if not k.startswith("_")}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, (np.floating, float)):
        return None if not math.isfinite(float(o)) else round(float(o), 4)
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.bool_):
        return bool(o)
    return o


STAR_ORDER = ["ON_TARGET_COMPATIBLE", "UNRESOLVED", "NOT_DETECTED_IN_FFI", "SYSTEMATIC_SUSPECT", "OFF_TARGET"]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", type=Path, default=Path("/tmp/kwarves-cutouts"))
    ap.add_argument("--tic", type=int, nargs="*", default=CHECKLIST)
    ap.add_argument("--figures", action="store_true")
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args(argv)
    review = {s["tic"]: s for s in json.loads(REVIEW.read_text())["stars"]}
    from astroquery.mast import Tesscut
    from astropy.coordinates import SkyCoord
    results = []
    for tic in args.tic:
        star = review[tic]
        info, stars = tic_scene(tic)
        target = next(s for s in stars if s["target"])
        stars = [target] + [s for s in stars if not s["target"]]
        sectors = [int(s) for s in Tesscut.get_sectors(coordinates=SkyCoord(target["ra"], target["dec"], unit="deg"))["sector"]]
        main_event = max((e for e in star["events"] if "period" in e), key=lambda e: e["snrRed"])
        events = [main_event] + [e for e in star["events"] if e is not main_event and e["snrRed"] >= EVENT_SNR_MIN
                                 and "FLANK_DIP" not in e["flags"]]
        out = []
        for ev in events:
            sector, path = cutout_for(tic, target["ra"], target["dec"], sectors, ev["time"], args.cache)
            if path is None:
                out.append({"time": ev["time"], "verdict": "NOT_DETECTED_IN_FFI", "reason": "no FFI sector covers t0"})
                continue
            res = analyse_event(tic, ev, info, stars, load_cutout(path), sector)
            res["main"] = ev is main_event
            try:
                res["spoc2min"] = spoc_check(tic, sector, ev, args.cache, res.get("_matched_centers", []))
            except Exception as exc:  # archive hiccups must not stop the review
                res["spoc2min"] = {"status": "ERROR", "error": str(exc)[:200]}
            if "apertures" in res:
                final_verdict(res)
            if args.figures and "_plot" in res:
                FIGURES.mkdir(parents=True, exist_ok=True)
                name = f"TIC_{tic}_{ev['time']:.2f}.png"
                plot_event(tic, res, FIGURES / name)
                res["figure"] = f"data/hz-deep-search/pixel/{name}"
            out.append(res)
            print(f"TIC {tic} t0={ev['time']:.3f} S{sector}: {res['verdict']} "
                  f"ffiSNR={res.get('ffiSnr', 0):.1f} jitterSNR={(res.get('jitterCorrected') or {}).get('snr')} "
                  f"gapMatched={clean({k: v for k, v in (res.get('gapMatched') or {}).items() if k != 'controls'})} flags={res.get('flags')} spoc={clean(res.get('spoc2min'))}", flush=True)
        results.append({"tic": tic, "star": info, "reviewClass": star["class"], "reviewThreshold": star["threshold"],
                        "neighboursInScene": len(stars) - 1, "events": out,
                        "mainVerdict": out[0]["verdict"] if out else None})
    payload = {"mode": "HZ_DEEP_SEARCH", "experimental": True, "schema": 1,
               "generatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
               "basis": "single_transit_review.json, check list of 5 HZ single-transit candidates",
               "parameters": {"cutoutPx": CUTOUT, "fitRadiusPx": FIT_RADIUS, "deltaTmag": DELTA_TMAG,
                              "eventSnrMin": EVENT_SNR_MIN, "qualityMask": QUALITY_MASK,
                              "psf": "pixel-integrated Gaussian, width fitted per event"},
               "stars": clean(results)}
    args.out.write_text(json.dumps(payload, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
