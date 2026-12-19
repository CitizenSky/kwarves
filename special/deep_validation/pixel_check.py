#!/usr/bin/env python3
"""Difference-image pixel check for a transit hypothesis from SPOC target pixel files (read only).

  python pixel_check.py TIC RA DEC P T0 T14 OUTDIR TPF [TPF ...]

Per TPF: out-of-transit minus in-transit image (local linear baseline per pixel), per-pixel significance, the
difference-image centroid against the out-of-transit centroid and the Gaia position of the target, the correlation
of the difference image with the target's PSF image, and the Gaia neighbours on the image.
"""
import json, math, sys
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

TIC = int(sys.argv[1]); RA, DEC = float(sys.argv[2]), float(sys.argv[3])
P, T0, T14 = float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6]); OUT = sys.argv[7]; TPFS = sys.argv[8:]
NEIGH = json.load(open(f"{OUT}/neighbours.json")) if __import__("os").path.exists(f"{OUT}/neighbours.json") else []
BAD = 1 | 2 | 4 | 8 | 16 | 32 | 128 | 1024 | 2048 | 4096

def centroid(img, mask):
    w = np.where(mask & np.isfinite(img), np.clip(img, 0, None), 0); s = w.sum()
    yy, xx = np.indices(img.shape)
    return (float((w * xx).sum() / s), float((w * yy).sum() / s)) if s > 0 else (np.nan, np.nan)

results = []
fig, axes = plt.subplots(2, len(TPFS), figsize=(4.2 * len(TPFS), 8.2))
axes = np.atleast_2d(axes).reshape(2, len(TPFS))
for k, path in enumerate(TPFS):
    with fits.open(path, memmap=False) as h:
        d = h[1].data; t = np.array(d["TIME"], float); flux = np.array(d["FLUX"], float); q = np.array(d["QUALITY"], int)
        sec = h[0].header["SECTOR"]; ap = h[2].data; wcs = WCS(h[2].header)
    good = np.isfinite(t) & ((q & BAD) == 0) & np.all(np.isfinite(flux.reshape(len(t), -1)), axis=1)
    t, flux = t[good], flux[good]
    n = round((t.mean() - T0) / P); tc = T0 + n * P
    inn = np.abs(t - tc) < 0.35 * T14
    out = (np.abs(t - tc) > 0.75 * T14) & (np.abs(t - tc) < 0.75 * T14 + 1.0)
    # per-pixel linear baseline from out-of-transit, evaluated at the in-transit times
    X = np.vstack([np.ones(out.sum()), t[out] - tc]).T
    coef, *_ = np.linalg.lstsq(X, flux[out].reshape(out.sum(), -1), rcond=None)
    base_in = (np.vstack([np.ones(inn.sum()), t[inn] - tc]).T @ coef).reshape(inn.sum(), *flux.shape[1:])
    resid_out = flux[out] - (X @ coef).reshape(out.sum(), *flux.shape[1:])
    diff = (base_in - flux[inn]).mean(axis=0)                      # positive where flux drops in transit
    noise = resid_out.std(axis=0) / math.sqrt(inn.sum())
    snr = diff / noise
    img = flux[out].mean(axis=0)
    aper = (ap & 2) > 0
    tx, ty = (float(v) for v in wcs.world_to_pixel_values(RA, DEC))
    ox, oy = centroid(img, aper)
    near = np.hypot(*np.meshgrid(np.arange(img.shape[1]) - tx, np.arange(img.shape[0]) - ty)) < 3.5
    dx, dy = centroid(diff, near)
    # correlation of the difference image with the target's own PSF image within 3.5 px of the target
    m = near & np.isfinite(diff) & np.isfinite(img)
    corr = float(np.corrcoef(diff[m], img[m])[0, 1])
    # flux-weighted depth in the pipeline aperture
    depth_ap = float(diff[aper].sum() / img[aper].sum())
    peak = np.unravel_index(np.nanargmax(snr), snr.shape)
    neigh_px = []
    for nb in NEIGH:
        x, y = wcs.world_to_pixel_values(nb["ra"], nb["dec"])
        if -1 <= x <= img.shape[1] and -1 <= y <= img.shape[0]:
            neigh_px.append(dict(sep=nb["sep"], dRP=nb["dRP"], x=float(x), y=float(y),
                                 dist_to_diff_centroid_px=float(math.hypot(x - dx, y - dy))))
    res = dict(sector=int(sec), epoch=int(n), tc=float(tc), n_in=int(inn.sum()), n_out=int(out.sum()),
               aperture_depth_ppm=depth_ap * 1e6, target_px=[float(tx), float(ty)], oot_centroid_px=[ox, oy],
               diff_centroid_px=[dx, dy], diff_offset_from_target_arcsec=21.0 * math.hypot(dx - tx, dy - ty),
               diff_offset_from_oot_arcsec=21.0 * math.hypot(dx - ox, dy - oy), diff_psf_correlation=corr,
               peak_snr_pixel=[int(peak[1]), int(peak[0])], peak_snr=float(snr[peak]),
               snr_at_target_pixel=float(snr[int(round(ty)), int(round(tx))]),
               neighbours_on_image=sorted(neigh_px, key=lambda r: r["dist_to_diff_centroid_px"])[:6])
    results.append(res)
    for row, (arr, title) in enumerate(((img, f"S{sec}: Bild außerhalb Transit"), (snr, f"S{sec}: Differenz-SNR"))):
        ax = axes[row, k]; im = ax.imshow(arr, origin="lower", cmap="viridis" if row == 0 else "RdBu_r",
                                          vmin=None if row == 0 else -max(3, np.nanmax(np.abs(snr))), vmax=None if row == 0 else max(3, np.nanmax(np.abs(snr))))
        ax.contour(aper, levels=[0.5], colors="w", linewidths=0.8)
        ax.plot(tx, ty, "r+", ms=14, mew=2, label="Stern (Gaia)")
        if row == 1: ax.plot(dx, dy, "kx", ms=10, mew=2, label="Differenz-Schwerpunkt")
        for nb in neigh_px[:10] if row == 0 else neigh_px:
            ax.plot(nb["x"], nb["y"], "o", mfc="none", mec="orange", ms=6 + 10 * max(0, 8 - nb["dRP"]) / 8)
        ax.set_title(title, fontsize=9); plt.colorbar(im, ax=ax, fraction=0.046)
        if k == 0: ax.legend(fontsize=7, loc="upper left")
fig.tight_layout(); fig.savefig(f"{OUT}/pixel_check.png", dpi=110)
json.dump(results, open(f"{OUT}/pixel_check.json", "w"), indent=1)
for r in results:
    print(json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items() if k != "neighbours_on_image"}))
    print("   nächste Nachbarn zum Differenz-Schwerpunkt:", [(round(n["sep"], 1), round(n["dRP"], 2), round(n["dist_to_diff_centroid_px"], 2)) for n in r["neighbours_on_image"][:4]])
