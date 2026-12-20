#!/usr/bin/env python3
"""PRF scene fit of a transit hypothesis in SPOC target pixel files (read only).

  python prf_fit.py GAIA_CSV PRF_DIR OUTDIR TARGET_GAIA_ID NEIGHBOUR_GAIA_ID P T0 T14 TPF [TPF ...]

GAIA_CSV: Gaia DR3 cone (source_id, ra, dec, pmra, pmdec, phot_rp_mean_mag, sep in arcsec).
PRF_DIR: camX_ccdY/ folders with the MAST start_s0004 PRF FITS files around the target position.

Per TPF:
  1. Scene model: official TESS PRF (start_s0004 models, bilinear between the four nearest CCD grid points,
     spline over the 9x super-sampled image) for every Gaia DR3 source within 170", positions from the TPF WCS
     with proper motion to the observing epoch. A common sub-pixel shift is fitted on the out-of-transit image,
     bright stars get free fluxes, the faint rest is one template with Gaia RP ratios, plus a constant background.
     The four PRF orientations (as is, flipped in x, in y, both) are tried; the best chi2 is kept.
  2. Difference image (local linear baseline per pixel, out minus in) fitted as a linear combination of
     source PRFs plus the two shift derivatives of the scene (image motion) plus a constant.
     - joint fit: target and the named neighbour together -> depth of each in its own flux
     - single-source fits: each Gaia source alone -> chi2, the best one is the most likely origin
  3. Empirical errors: the same fits at fake epochs away from the transit in the same sector.
"""
import csv, glob, json, math, os, sys
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.interpolate import RectBivariateSpline
from scipy.optimize import least_squares
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

GAIA, PRFDIR, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
TARGET, NEIGH = sys.argv[4], sys.argv[5]
P, T0, T14 = float(sys.argv[6]), float(sys.argv[7]), float(sys.argv[8]); TPFS = sys.argv[9:]
BAD = 1 | 2 | 4 | 8 | 16 | 32 | 128 | 1024 | 2048 | 4096
stars = [dict(id=r["source_id"], ra=float(r["ra"]), dec=float(r["dec"]), pmra=float(r["pmra"] or 0),
              pmdec=float(r["pmdec"] or 0), rp=float(r["phot_rp_mean_mag"]), sep=float(r["sep"]))
         for r in csv.DictReader(open(GAIA)) if r["phot_rp_mean_mag"] and float(r["sep"]) < 170]
RP0 = next(s["rp"] for s in stars if s["id"] == TARGET)


def prf_at(cam, ccd, col, row):
    """Bilinear interpolation of the four grid PRFs around (col, row); returns a spline over pixel offsets."""
    files = glob.glob(f"{PRFDIR}/cam{cam}_ccd{ccd}/*.fits")
    grid = {}
    for f in files:
        h = fits.getheader(f); grid[(h["CCD_CREF"], h["CCD_RREF"])] = fits.getdata(f).astype(float)
    cs, rs = sorted({k[0] for k in grid}), sorted({k[1] for k in grid})

    def bracket(vals, v):
        lo = [x for x in vals if x <= v]; hi = [x for x in vals if x > v]
        if lo and hi: return lo[-1], hi[0]
        return (vals[0], vals[1]) if not lo else (vals[-2], vals[-1])
    (c0, c1), (r0, r1) = bracket(cs, col), bracket(rs, row)
    missing = [k for k in ((c0, r0), (c1, r0), (c0, r1), (c1, r1)) if k not in grid]
    if missing: raise SystemExit(f"PRF grid points missing in {PRFDIR}/cam{cam}_ccd{ccd}: {missing}")
    fc, fr = np.clip((col - c0) / (c1 - c0), 0, 1), np.clip((row - r0) / (r1 - r0), 0, 1)
    img = ((1 - fc) * (1 - fr) * grid[(c0, r0)] + fc * (1 - fr) * grid[(c1, r0)]
           + (1 - fc) * fr * grid[(c0, r1)] + fc * fr * grid[(c1, r1)])
    off = (np.arange(img.shape[0]) - (img.shape[0] - 1) / 2) / 9.0
    return RectBivariateSpline(off, off, img, kx=3, ky=3)


def render(spl, xs, ys, shape, flip):
    """Pixel image of a unit-flux star at (xs, ys); flip = (fx, fy) mirrors the PRF."""
    yy, xx = np.indices(shape)
    dx, dy = (xx - xs) * flip[0], (yy - ys) * flip[1]
    inside = (np.abs(dx) < 6.4) & (np.abs(dy) < 6.4)
    im = np.zeros(shape); im[inside] = spl.ev(dy[inside], dx[inside])
    return np.clip(im, 0, None) / 81.0   # 9x9 samples per pixel: grid normalised to sum 1 over samples


def lin_fit(A, b, w):
    Aw = A * w[:, None]; coef, *_ = np.linalg.lstsq(Aw, b * w, rcond=None)
    r = (b - A @ coef) * w
    cov = np.linalg.pinv(Aw.T @ Aw)
    return coef, float(r @ r), cov


results, figs = [], []
fig, axes = plt.subplots(3, len(TPFS), figsize=(4.3 * len(TPFS), 12))
axes = np.atleast_2d(axes).reshape(3, len(TPFS))
for k, path in enumerate(TPFS):
    with fits.open(path, memmap=False) as h:
        d = h[1].data; t = np.array(d["TIME"], float); flux = np.array(d["FLUX"], float); q = np.array(d["QUALITY"], int)
        sec, cam, ccd = h[0].header["SECTOR"], h[0].header["CAMERA"], h[0].header["CCD"]
        col0, row0 = h[1].header["1CRV5P"], h[1].header["2CRV5P"]; wcs = WCS(h[2].header)
    good = np.isfinite(t) & ((q & BAD) == 0) & np.all(np.isfinite(flux.reshape(len(t), -1)), axis=1)
    t, flux = t[good], flux[good]; shape = flux.shape[1:]
    n = round((t.mean() - T0) / P); tc = T0 + n * P
    years = (t.mean() + 2457000.0 - 2457389.0) / 365.25        # BTJD -> years since Gaia epoch J2016.0
    pos = {}
    for s in stars:
        dec = s["dec"] + s["pmdec"] * years / 3.6e6
        ra = s["ra"] + s["pmra"] * years / 3.6e6 / math.cos(math.radians(dec))
        x, y = (float(v) for v in wcs.world_to_pixel_values(ra, dec))
        if -4 < x < shape[1] + 3 and -4 < y < shape[0] + 3: pos[s["id"]] = (x, y)
    spl = prf_at(cam, ccd, col0 + shape[1] / 2, row0 + shape[0] / 2)
    rel = {s["id"]: 10 ** (-0.4 * (s["rp"] - RP0)) for s in stars}
    bright = [i for i in pos if rel[i] > 10 ** (-0.4 * 4.0) or i == NEIGH]
    faint = [i for i in pos if i not in bright]

    def window(tcen):
        inn = np.abs(t - tcen) < 0.35 * T14
        out = (np.abs(t - tcen) > 0.75 * T14) & (np.abs(t - tcen) < 0.75 * T14 + 1.0)
        return inn, out

    inn, out = window(tc)
    img = flux[out].mean(axis=0)
    w_img = 1 / np.sqrt(np.clip(img, 1, None) + 30.0 ** 2)      # Poisson + floor

    def scene(sh, flip):
        cols = [render(spl, pos[i][0] + sh[0], pos[i][1] + sh[1], shape, flip).ravel() for i in bright]
        cols.append(sum(rel[i] * render(spl, pos[i][0] + sh[0], pos[i][1] + sh[1], shape, flip) for i in faint).ravel()
                    if faint else np.zeros(img.size))
        cols.append(np.ones(img.size))
        return np.array(cols).T

    best = None
    for flip in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        f = lambda sh: (img.ravel() - scene(sh, flip) @ lin_fit(scene(sh, flip), img.ravel(), w_img.ravel())[0]) * w_img.ravel()
        r = least_squares(f, [0.0, 0.0], diff_step=1e-3)
        c2 = float(r.fun @ r.fun)
        if best is None or c2 < best[0]: best = (c2, flip, r.x)
    chi2_img, flip, sh = best
    A = scene(sh, flip); coef, _, _ = lin_fit(A, img.ravel(), w_img.ravel())
    F = dict(zip(bright, coef[:len(bright)]))
    model = (A @ coef).reshape(shape)
    eps = 0.02
    dMx = ((scene(sh + [eps, 0], flip) @ coef) - (scene(sh - [eps, 0], flip) @ coef)) / (2 * eps)
    dMy = ((scene(sh + [0, eps], flip) @ coef) - (scene(sh - [0, eps], flip) @ coef)) / (2 * eps)
    unit = {i: render(spl, pos[i][0] + sh[0], pos[i][1] + sh[1], shape, flip).ravel() for i in pos}
    flux_of = {i: (F[i] if i in F else rel[i] * coef[len(bright)]) for i in pos}

    def diff_image(tcen):
        inn, out = window(tcen)
        if inn.sum() < 5 or out.sum() < 20: return None
        X = np.vstack([np.ones(out.sum()), t[out] - tcen]).T
        cf, *_ = np.linalg.lstsq(X, flux[out].reshape(out.sum(), -1), rcond=None)
        base_in = np.vstack([np.ones(inn.sum()), t[inn] - tcen]).T @ cf
        res_out = flux[out].reshape(out.sum(), -1) - X @ cf
        return (base_in - flux[inn].reshape(inn.sum(), -1)).mean(axis=0), res_out.std(axis=0) / math.sqrt(inn.sum())

    def fit_sources(D, sig, ids):
        A = np.array([unit[i] for i in ids] + [dMx, dMy, np.ones(D.size)]).T
        coef, c2, cov = lin_fit(A, D, 1 / sig)
        return coef, c2, cov

    D, sig = diff_image(tc)
    joint, c2_joint, cov_joint = fit_sources(D, sig, [TARGET, NEIGH])
    singles = {i: fit_sources(D, sig, [i])[1] for i in pos}
    none_c2 = lin_fit(np.array([dMx, dMy, np.ones(D.size)]).T, D, 1 / sig)[1]
    # fake epochs: same fits on windows away from the transit
    fakes = []
    for tf in np.arange(t.min() + 1.5, t.max() - 1.5, 0.6):
        if abs(tf - tc) < 2 * T14: continue
        r = diff_image(tf)
        if r is None: continue
        cf, c2f, _ = fit_sources(r[0], r[1], [TARGET, NEIGH])
        dchi = fit_sources(r[0], r[1], [TARGET])[1] - fit_sources(r[0], r[1], [NEIGH])[1]
        fakes.append((cf[0] / flux_of[TARGET], cf[1] / flux_of[NEIGH], dchi))
    fakes = np.array(fakes)
    dT, dN = joint[0] / flux_of[TARGET], joint[1] / flux_of[NEIGH]
    eT_f, eN_f = (float(np.std(fakes[:, 0])), float(np.std(fakes[:, 1]))) if len(fakes) > 5 else (np.nan, np.nan)
    eT_s, eN_s = math.sqrt(cov_joint[0, 0]) / flux_of[TARGET], math.sqrt(cov_joint[1, 1]) / flux_of[NEIGH]
    ranking = sorted(singles.items(), key=lambda kv: kv[1])
    sep_of = {s["id"]: s["sep"] for s in stars}
    res = dict(sector=int(sec), camera=int(cam), ccd=int(ccd), epoch=int(n), tc=float(tc), n_in=int(inn.sum()),
               prf_flip=list(flip), shift_px=[float(v) for v in sh], scene_chi2_red=chi2_img / (img.size - len(coef) - 2),
               scene_resid_rms_frac=float(np.std(img - model) / img.max()),
               flux_ratio_neigh_target_fit=float(flux_of[NEIGH] / flux_of[TARGET]),
               flux_ratio_neigh_target_gaia=float(rel[NEIGH]),
               depth_target_ppm=dT * 1e6, err_target_ppm_stat=eT_s * 1e6, err_target_ppm_fake=eT_f * 1e6,
               depth_neigh_ppm=dN * 1e6, err_neigh_ppm_stat=eN_s * 1e6, err_neigh_ppm_fake=eN_f * 1e6,
               n_fake=int(len(fakes)),
               dchi2_target_minus_neigh=singles[TARGET] - singles[NEIGH],
               dchi2_fake_std=float(np.std(fakes[:, 2])) if len(fakes) > 5 else None,
               dchi2_fake_abs_max=float(np.max(np.abs(fakes[:, 2]))) if len(fakes) > 5 else None, chi2_diff_joint=c2_joint, chi2_no_source=none_c2,
               chi2_target_only=singles[TARGET], chi2_neigh_only=singles[NEIGH],
               best_single_sources=[dict(id=i, sep=round(sep_of[i], 1), dRP=round(next(s["rp"] for s in stars if s["id"] == i) - RP0, 2),
                                         chi2=round(c2, 1)) for i, c2 in ranking[:5]])
    results.append(res)
    # plots: data, scene residual, difference image with model
    Dm = (np.array([unit[TARGET], unit[NEIGH], dMx, dMy, np.ones(D.size)]).T @ joint).reshape(shape)
    for row, (arr, title) in enumerate(((img, f"S{sec}: außerhalb Transit"),
                                         ((img - model) / img.max(), f"S{sec}: Szene-Residuum (rel.)"),
                                         (D.reshape(shape) / sig.reshape(shape), f"S{sec}: Differenz/σ"))):
        ax = axes[row, k]; vm = np.nanmax(np.abs(arr)) if row else None
        im = ax.imshow(arr, origin="lower", cmap="viridis" if row == 0 else "RdBu_r", vmin=-vm if row else None, vmax=vm)
        for i, (x, y) in pos.items():
            if rel[i] > 1e-3 or i == NEIGH:
                ax.plot(x + sh[0], y + sh[1], "+" if i == TARGET else "o", color="r" if i == TARGET else "orange",
                        ms=12 if i == TARGET else 4 + 6 * min(1, rel[i] * 5), mfc="none", mew=1.5)
        if row == 2: ax.contour(Dm / sig.reshape(shape), levels=[2, 4, 8], colors="k", linewidths=0.7)
        ax.set_title(title, fontsize=9); plt.colorbar(im, ax=ax, fraction=0.046)
fig.tight_layout(); fig.savefig(f"{OUT}/prf_fit.png", dpi=110)
json.dump(results, open(f"{OUT}/prf_fit.json", "w"), indent=1)
for r in results:
    print(json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}))
