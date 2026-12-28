"""Transit search for one star: periodic BLS search, vetting of each signal, single-transit search.

1. Light curves: the best product per sector (SPOC 2-min, else TESS-SPOC FFI, else QLP), normalised
   per sector, quality-flagged points removed, upward outliers clipped (dips untouched).
2. Periodic search: per-sector trend removal (photometry_v3.prepare), binning to 10 min, BLS over
   0.5-400 d (at least two transits inside the data) with durations 1-11 h. Up to three signals:
   after each detection the transits are masked and the search repeats (multi-planet systems).
3. Each signal with depth SNR >= 7, robust SDE >= 7 and a leave-one-out SNR >= 3.5 is vetted with photometry_v3.assess on the unbinned
   flattened light curve (individual events, odd/even, secondary, depth consistency, SAP/PDCSAP).
4. Single/duo-transit search (single_transit_search) on the raw normalised light curves with the
   periodic signals masked: long-period and habitable-zone planets with only one or two transits.

Output: a compact JSON-ready record. Detections are candidates for follow-up, never confirmations.
"""
from __future__ import annotations

import math
from contextlib import contextmanager
import sys
import warnings
from pathlib import Path
from typing import Any

import numpy as np
from astropy.timeseries import BoxLeastSquares

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'main'))
import config as C  # noqa: E402
import photometry_v3 as P  # noqa: E402
import single_transit_search as S  # noqa: E402
from earth_similarity import hz_zone, insolation  # noqa: E402

PLANET_RADIUS_LIMIT = 22.0     # Earth radii; deeper signals are almost always eclipsing binaries


# ----------------------------------------------------------------------------------------- loading

def load_product(path: Path, tic: int, contratio: float | None = None) -> dict[str, Any]:
    """SPOC (PDCSAP) or FFI (TESS-SPOC PDCSAP, QLP SYS_RM_FLUX) light curve in the common product format.

    SPOC and TESS-SPOC PDCSAP are corrected for the light of neighbour stars, QLP is not: its flux is
    corrected here with the TIC contamination ratio c (flux of neighbours / target), f -> f (1 + c) - c,
    so that depths, radii and the depth comparison between sectors agree across pipelines.

    Older QLP products (up to about sector 55) carry only SAP_FLUX and the spline-detrended KSPSAP_FLUX. KSPSAP
    removes part of long or deep transits, so SAP_FLUX is used as the flux, as in main/reassess_v3.py; with one
    flux only there is no SAP/PDCSAP comparison for that sector ('sap' is left out, legacySapOnly is set).
    """
    from astropy.io import fits
    with fits.open(path, memmap=False) as hdul:
        header, data = hdul[0].header, hdul[1].data
        if int(header.get('TICID', -1)) != int(tic):
            raise ValueError('TIC mismatch')
        names = set(data.names)
        flux_col = 'PDCSAP_FLUX' if 'PDCSAP_FLUX' in names else 'SYS_RM_FLUX' if 'SYS_RM_FLUX' in names else None
        legacy = flux_col is None and '_qlp_' in Path(path).name and 'SAP_FLUX' in names
        if legacy:
            flux_col = 'SAP_FLUX'
        if flux_col is None or 'SAP_FLUX' not in names:
            raise ValueError('unknown light-curve format')
        time = np.array(data['TIME'], float)
        flux = np.array(data[flux_col], float)
        sap = np.array(data['SAP_FLUX'], float)
        # flux-weighted centroids (SPOC and TESS-SPOC; QLP has none): an off-target eclipse moves them
        centroid = (np.array(data['MOM_CENTR1'], float), np.array(data['MOM_CENTR2'], float)) \
            if {'MOM_CENTR1', 'MOM_CENTR2'} <= names else None
        quality = np.array(data['QUALITY']) if 'QUALITY' in names else np.zeros(len(time), int)
        keep = np.isfinite(time) & np.isfinite(flux) & np.isfinite(sap) & (quality == 0) & (flux > 0) & (sap > 0)
        time, flux, sap = time[keep], flux[keep], sap[keep]
        if centroid is not None:
            centroid = (centroid[0][keep], centroid[1][keep])
        if len(time) < 100:
            raise ValueError('too few valid points')
        order = np.argsort(time)
        time, flux, sap = time[order], flux[order] / np.median(flux), sap[order] / np.median(sap)
        if centroid is not None:
            centroid = (centroid[0][order], centroid[1][order])
        sigma = S._robust_sigma(flux)
        keep = flux - 1 < 5 * sigma if np.isfinite(sigma) else np.ones(len(flux), bool)
        name = Path(path).name
        provider = 'QLP' if '_qlp_' in name else 'TESS-SPOC' if 'tess-spoc' in name else 'SPOC'
        diluted = provider == 'QLP' and contratio is not None and math.isfinite(contratio) and contratio > 0
        if diluted:
            flux, sap = flux * (1 + contratio) - contratio, sap * (1 + contratio) - contratio
        product = {'dilutionCorrected': bool(diluted), 'time': time[keep], 'flux': flux[keep], 'sap': sap[keep], 'sector': int(header['SECTOR']),
                'centroid': (centroid[0][keep], centroid[1][keep]) if centroid is not None else None,
                'product': name, 'provider': provider,
                'cadence_seconds': float(np.median(np.diff(time)) * 86400),
                'crowdsap': S._header_number(hdul[1].header, 'CROWDSAP'),
                'tessmag': S._header_number(header, 'TESSMAG')}
        if legacy:                       # one flux only: no SAP/PDCSAP comparison for this sector
            del product['sap']
            product['legacySapOnly'] = True
        return product


# ------------------------------------------------------------------------------------ periodic BLS

@contextmanager
def _trend_window(trend_days: float | None):
    """Run photometry_v3.prepare with another trend window.

    photometry_v3.py is the frozen core of the published reassessment: the release QC compares its
    SHA-256 with the one the candidates were evaluated with, so the file itself must stay unchanged.
    prepare() reads CONFIG['trend_days'] at call time; the survey sets it per call and restores it.
    Each survey worker is a single-threaded process, so no other call sees the temporary value."""
    if trend_days is None:
        yield
        return
    previous = P.CONFIG['trend_days']
    P.CONFIG['trend_days'] = float(trend_days)
    try:
        yield
    finally:
        P.CONFIG['trend_days'] = previous


def flatten(products: list[dict], trend_days: float | None = None) -> list[dict]:
    """Per-sector trend removal. The 2-d default window keeps transits up to ~4 h; long (HZ) transits of
    6-11 h lose 20-45 % of their depth in it, so long-period searches use C.LONG_TREND_DAYS (4 d)."""
    out = []
    for product in products:
        with _trend_window(trend_days):
            t, f = P.prepare(product['time'], product['flux'])
        item = {**product, 'time': t, 'flux': f}
        if 'sap' in product:             # legacy QLP sectors have no second flux
            item['sap'] = np.interp(t, product['time'], product['sap'])
        if product.get('centroid') is not None:   # prepare() keeps a subset of the time stamps
            idx = np.clip(np.searchsorted(product['time'], t), 0, len(product['time']) - 1)
            same = product['time'][idx] == t
            item['centroid'] = tuple(np.where(same, c[idx], np.nan) for c in product['centroid'])
        out.append(item)
    return out


def _stitched(products: list[dict]) -> tuple[np.ndarray, np.ndarray]:
    t = np.concatenate([p['time'] for p in products])
    f = np.concatenate([p['flux'] for p in products])
    order = np.argsort(t)
    return t[order], f[order]


def _binned(t: np.ndarray, f: np.ndarray, minutes: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    width = minutes / 1440.0
    keys = np.floor((t - t.min()) / width).astype(np.int64)
    _, idx, counts = np.unique(keys, return_index=True, return_counts=True)
    tb = np.add.reduceat(t, idx) / counts
    fb = np.add.reduceat(f, idx) / counts
    sigma = P.scatter(f - 1) / np.sqrt(counts)   # white-noise error per bin
    return tb, fb, sigma


def expected_duration(period: np.ndarray | float, rho_solar: float = 2.0) -> np.ndarray:
    """Central transit duration (days) of a K dwarf: T = 13 h (P/365 d)^(1/3) rho^(-1/3)."""
    return 13 / 24 * (np.asarray(period, float) / 365.25) ** (1 / 3) * rho_solar ** (-1 / 3)


def period_grid(t: np.ndarray, durations: np.ndarray, oversample: float = C.OVERSAMPLE) -> np.ndarray:
    """Period grid whose step keeps the accumulated phase error over the whole baseline below a
    fraction of the transit duration at that period: dln f = D(P) / (oversample * T).

    A uniform frequency grid sized for the shortest duration would need ~1e8 points for multi-year
    baselines; sizing the step by the duration expected at each period (half the central duration,
    for grazing transits) keeps it at a few 1e5 without losing phase resolution.
    """
    baseline = float(t.max() - t.min())
    max_period = min(C.MAX_PERIOD, baseline / (C.MIN_TRANSITS - 1) if C.MIN_TRANSITS > 1 else C.MAX_PERIOD)
    if max_period <= C.MIN_PERIOD:
        return np.array([])
    periods, period = [], C.MIN_PERIOD
    while period <= max_period:
        periods.append(period)
        width = max(0.5 * float(expected_duration(period)), durations.min() * 0.75)
        period *= 1 + width / (oversample * baseline)
    grid = np.array(periods)
    if len(grid) > C.MAX_FREQUENCIES:   # extremely long baselines: thin evenly (logged as gridThinned)
        grid = grid[np.linspace(0, len(grid) - 1, C.MAX_FREQUENCIES).astype(int)]
    return grid


def _covered_transits(t: np.ndarray, period: float, epoch: float, duration: float) -> int:
    phase = np.abs(P.phase(t, period, epoch)) < duration / 2
    if not phase.any():
        return 0
    return len(np.unique(np.round((t[phase] - epoch) / period)))


def epoch_depths(t: np.ndarray, f: np.ndarray, e: np.ndarray, period: float, epoch: float,
                 duration: float) -> list[dict]:
    """Depth and SNR of every individual transit epoch on the binned light curve."""
    inside = np.abs(P.phase(t, period, epoch)) < duration / 2
    numbers = np.round((t[inside] - epoch) / period).astype(int)
    rows = []
    for k in np.unique(numbers):
        sel = numbers == k
        w = 1 / e[inside][sel] ** 2
        depth = float(1 - np.sum(w * f[inside][sel]) / w.sum())
        error = float(1 / np.sqrt(w.sum()))
        rows.append({'epoch': int(k), 'depth': depth, 'error': error, 'snr': depth / error})
    return rows


def leave_one_out_snr(rows: list[dict]) -> float:
    """Combined SNR without the strongest epoch: a single deep event cannot carry a periodic signal."""
    if len(rows) < 2:
        return 0.0
    rest = sorted(rows, key=lambda r: r['snr'])[:-1]
    w = np.array([1 / r['error'] ** 2 for r in rest])
    depth = float(np.sum(w * np.array([r['depth'] for r in rest])) / w.sum())
    return depth * math.sqrt(w.sum())


def robust_sde(power: np.ndarray, i: int) -> float:
    finite = power[np.isfinite(power)]
    median = float(np.median(finite))
    spread = 1.4826 * float(np.median(np.abs(finite - median))) or float(np.std(finite)) or np.inf
    return float((power[i] - median) / spread)


def _rebin(x: np.ndarray, y: np.ndarray, e: np.ndarray, minutes: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Combine already binned points into wider bins (inverse-variance weights)."""
    keys = np.floor((x - x.min()) / (minutes / 1440.0)).astype(np.int64)
    _, idx = np.unique(keys, return_index=True)
    w = 1 / e ** 2
    sw = np.add.reduceat(w, idx)
    return np.add.reduceat(w * x, idx) / sw, np.add.reduceat(w * y, idx) / sw, 1 / np.sqrt(sw)


def segmented_bls(x: np.ndarray, y: np.ndarray, e: np.ndarray, periods: np.ndarray,
                  y_long: np.ndarray | None = None, e_long: np.ndarray | None = None,
                  y_active: np.ndarray | None = None, e_active: np.ndarray | None = None,
                  active_max_duration: float = 0.0) -> dict[str, np.ndarray]:
    """BLS in period segments, each with only the plausible durations and a matching bin width.

    A K-dwarf transit lasts about D(P) = 13 h (P/1 yr)^(1/3) rho^(-1/3); durations between 0.5 D (grazing,
    dense late-K star) and 1.5 D (low-density early-K star) are searched. Bins are a sixth of the shortest
    searched duration (at least BIN_MINUTES). About twice as fast as all durations at all periods.
    """
    durations = np.array(C.DURATIONS)
    edges = np.unique(np.r_[np.geomspace(periods.min(), periods.max(), C.PERIOD_SEGMENTS + 1)])
    parts: dict[str, list] = {k: [] for k in ('period', 'power', 'transit_time', 'duration', 'depth', 'depth_snr')}
    for lo, hi in zip(edges[:-1], edges[1:]):
        sel = (periods >= lo) & ((periods < hi) | (hi == edges[-1]))
        if not sel.any():
            continue
        lo_d, hi_d = float(expected_duration(lo)), float(expected_duration(hi))
        use = durations[(durations >= C.DURATION_WINDOW[0] * lo_d) & (durations <= C.DURATION_WINDOW[1] * hi_d) & (durations < 0.3 * lo)]
        if not len(use):
            use = durations[[int(np.argmin(np.abs(durations - lo_d)))]]
            use = use[use < 0.3 * lo] if (use < 0.3 * lo).any() else durations[:1]
        width = max(C.BIN_MINUTES, float(use.min()) * 1440 / 6)
        ys, es = _flattening(float(use.max()), (y, e), (y_long, e_long), (y_active, e_active), active_max_duration)
        xb, yb, eb = _rebin(x, ys, es, width) if width > C.BIN_MINUTES * 1.2 else (x, ys, es)
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            result = BoxLeastSquares(xb, yb, dy=eb).power(periods[sel], use, objective='snr', oversample=C.BLS_PHASE_OVERSAMPLE)
        for key in parts:
            parts[key].append(np.asarray(getattr(result, key), float))
    return {k: np.concatenate(v) if v else np.array([]) for k, v in parts.items()}


def _flattening(duration: float, normal, long, active, active_max_duration: float):
    """Which flattened light curve a duration is searched and vetted in: long transits in the 4-d
    window, short ones of an active star after removing its rotation, the rest in the default."""
    def present(choice) -> bool:   # (flux, errors) of the binned search or a list of products
        return choice is not None and not (isinstance(choice, tuple) and choice[0] is None)
    if present(long) and duration >= C.LONG_TREND_MIN_DURATION:
        return long
    if present(active) and duration <= active_max_duration:
        return active
    return normal


def bls_signals(products: list[dict], long_products: list[dict] | None = None,
                active_products: list[dict] | None = None, active_max_duration: float = 0.0) -> tuple[list[dict], dict]:
    """Iterative BLS on the flattened, binned light curve.

    Each peak must be periodic: at least two transit epochs with data and a combined SNR without the
    strongest epoch of at least half the detection threshold. A peak carried by one deep event (an
    eclipse, a long-period planet, a systematic) is masked and the search repeats; such events are
    left to the single-transit search. Accepted signals are masked as well (multi-planet systems).
    long_products: the same light curves flattened with the long trend window; period segments with
    long durations are searched in them (both share the time stamps).
    """
    t, f = _stitched(products)
    tb, fb, eb = _binned(t, f, C.BIN_MINUTES)
    fl = el = None
    if long_products is not None:
        t2, f2 = _stitched(long_products)
        if len(t2) == len(t) and np.array_equal(t2, t):
            _, fl, el = _binned(t2, f2, C.BIN_MINUTES)
    fa = ea = None
    if active_products is not None:
        t3, f3 = _stitched(active_products)
        if len(t3) == len(t) and np.array_equal(t3, t):
            _, fa, ea = _binned(t3, f3, C.BIN_MINUTES)
    durations = np.array(C.DURATIONS)
    periods = period_grid(tb, durations)
    info = {'points': int(len(t)), 'binnedPoints': int(len(tb)), 'baselineDays': round(float(t.max() - t.min()), 2),
            'periods': int(len(periods)), 'gridThinned': bool(len(periods) == C.MAX_FREQUENCIES),
            'maxPeriodDays': round(float(periods.max()), 2) if len(periods) else None,
            'maskedSingleEvents': []}
    signals: list[dict] = []
    mask = np.ones(len(tb), bool)
    if not len(periods):
        return signals, info
    for _ in range(C.MAX_SIGNALS + C.MAX_MASKED_EVENTS):
        x, y, e = tb[mask], fb[mask], eb[mask]
        if len(x) < 200 or len(signals) >= C.MAX_SIGNALS:
            break
        yl, ell = (fl[mask], el[mask]) if fl is not None else (None, None)
        ya, eact = (fa[mask], ea[mask]) if fa is not None else (None, None)
        result = segmented_bls(x, y, e, periods, yl, ell, ya, eact, active_max_duration)
        power = result['power']
        if not len(power) or not np.isfinite(power).any():
            break
        i = int(np.nanargmax(power))
        period, epoch, duration = (float(result[k][i]) for k in ('period', 'transit_time', 'duration'))
        depth, snr = float(result['depth'][i]), float(result['depth_snr'][i])
        if snr < C.DETECTION_SNR or depth <= 0:
            break
        ys, es = _flattening(duration, (y, e), (yl, ell), (ya, eact), active_max_duration)
        rows = epoch_depths(x, ys, es, period, epoch, duration)
        if not rows:   # peak without in-transit data (edge case): nothing to vet
            break
        loo = leave_one_out_snr(rows)
        if len(rows) < C.MIN_TRANSITS or loo < C.DETECTION_SNR / 2:
            if len(info['maskedSingleEvents']) >= C.MAX_MASKED_EVENTS:
                break
            strongest = max(rows, key=lambda r: r['snr'])
            center = epoch + strongest['epoch'] * period
            info['maskedSingleEvents'].append({'time': round(center, 4), 'depth': round(strongest['depth'], 6),
                                               'snr': round(strongest['snr'], 1), 'duration': duration})
            mask &= np.abs(tb - center) > duration
            continue
        sde = robust_sde(power, i)
        signal = {'period': period, 'epoch': epoch, 'duration': duration, 'depth': depth, 'snr': snr, 'sde': sde,
                  'coveredTransits': len(rows), 'leaveOneOutSnr': loo}
        if sde < C.DETECTION_SDE:
            break
        signals.append(signal)
        mask &= np.abs(P.phase(tb, period, epoch)) > duration   # 2 x duration around every transit
    return signals, info


# ------------------------------------------------------------------------------- stellar activity

def activity(products: list[dict]) -> dict[str, Any]:
    """Rotation period and amplitude from the normalised (not flattened) light curves.

    K dwarfs are often active. A fast spot modulation survives the 2-d trend window as residual
    wiggles: the BLS then finds the rotation itself and loses shallow transits. For a fast and strong
    modulation the rotation is removed first (prewhiten), then the usual trend window is applied."""
    from astropy.timeseries import LombScargle
    t, f = _stitched(products)
    none = {'rotationDays': None, 'amplitude': None, 'prewhitened': False}
    if len(t) < 500:
        return none
    tb, fb, eb = _binned(t, f, 30.0)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        frequency, power = LombScargle(tb, fb).autopower(minimum_frequency=1 / C.ACTIVITY_MAX_ROTATION,
                                                         maximum_frequency=1 / C.ACTIVITY_MIN_ROTATION,
                                                         samples_per_peak=5)
    if not len(power):
        return none
    rotation = float(1 / frequency[int(np.argmax(power))])
    amplitude = float(np.percentile(fb, 95) - np.percentile(fb, 5)) / 2
    active = rotation <= C.ACTIVITY_FAST_ROTATION and float(np.max(power)) >= C.ACTIVITY_MIN_POWER \
        and amplitude >= C.ACTIVITY_MIN_AMPLITUDE_NOISE * float(np.median(eb))
    return {'rotationDays': round(rotation, 4), 'amplitude': round(amplitude, 6), 'power': round(float(np.max(power)), 3),
            'noise': round(float(np.median(eb)), 7), 'prewhitened': bool(active)}


def _rotation_design(t: np.ndarray, t0: float, rotation: float) -> np.ndarray:
    x = t - t0
    cols = [np.ones_like(t), x, x ** 2]
    for k in range(1, C.ACTIVITY_HARMONICS + 1):
        for fn in (np.sin, np.cos):
            base = fn(2 * np.pi * k * t / rotation)
            cols += [base, base * x, base * x ** 2]     # spots evolve: amplitude may drift within a segment
    return np.column_stack(cols)


def prewhiten(product: dict, rotation: float) -> dict:
    """Divide out the spot modulation: harmonics of the rotation period with drifting amplitude, fitted
    in segments of ACTIVITY_SEGMENT_ROTATIONS rotations (half a segment overlap on each side). Points
    more than 3 sigma below the fit are excluded from it, so transits are not fitted away."""
    t, f = product['time'], product['flux']
    out = f.copy()
    segment = max(C.ACTIVITY_SEGMENT_ROTATIONS * rotation, 1.0)
    edges = np.arange(t.min(), t.max() + segment, segment)
    for a, b in zip(edges[:-1], edges[1:]):
        core = (t >= a) & (t < b)
        near = (t >= a - segment / 2) & (t < b + segment / 2)
        if core.sum() < 50 or near.sum() < 100:
            continue
        t0 = (a + b) / 2
        matrix, y = _rotation_design(t[near], t0, rotation), f[near]
        use = np.ones(len(y), bool)
        for _ in range(3):
            coef, *_ = np.linalg.lstsq(matrix[use], y[use], rcond=None)
            r = y - matrix @ coef
            sigma = 1.4826 * float(np.median(np.abs(r - np.median(r))))
            use = r > -3 * sigma
        model = _rotation_design(t[core], t0, rotation) @ coef
        out[core] = f[core] / np.maximum(model, 1e-6)
    return {**product, 'flux': out}


# -------------------------------------------------------------------------------------- centroid

def _centroid_residuals(flat: list[dict]) -> list[tuple[np.ndarray, list[np.ndarray]]]:
    """Per sector: time and both centroid axes minus a running median (1 d); NaN where missing."""
    out = []
    for product in flat:
        if product.get('centroid') is None:
            continue
        t = product['time']
        axes = []
        for c in product['centroid']:
            ok = np.isfinite(c)
            if ok.sum() < 25:
                axes = []
                break
            r = np.full(len(c), np.nan)
            r[ok] = c[ok] - _running_median(t[ok], c[ok], 1.0)
            axes.append(r)
        if len(axes) == 2:
            out.append((t, axes))
    return out


def _centroid_statistic(residuals, period: float, epoch: float, duration: float, depth: float | None):
    """Chi-square of the in-transit centroid shifts (all sectors, both axes), degrees of freedom and
    the implied source distance (weighted over sectors)."""
    total, dof, offsets, weights = 0.0, 0, [], []
    for t, axes in residuals:
        ph = np.abs(P.phase(t, period, epoch))
        inside, near = ph < duration / 2, (ph > duration) & (ph < 3 * duration)
        shifts = []
        for r in axes:
            ok = np.isfinite(r)
            if (inside & ok).sum() < 5 or (near & ok).sum() < 20:
                shifts = []
                break
            out = r[near & ok]
            sigma = 1.4826 * float(np.median(np.abs(out - np.median(out)))) or float(np.std(out))
            shifts.append((float(np.mean(r[inside & ok]) - np.mean(out)), sigma / math.sqrt(int((inside & ok).sum()))))
        if len(shifts) != 2 or not all(e > 0 for _, e in shifts):
            continue
        total += sum((d / e) ** 2 for d, e in shifts)
        dof += 2
        if depth and depth > 0:
            offsets.append(math.hypot(*(d for d, _ in shifts)) / depth * C.TESS_PIXEL_ARCSEC)
            weights.append(1 / sum(e ** 2 for _, e in shifts))
    offset = float(np.average(offsets, weights=weights)) if offsets else None
    return total, dof, offset


def centroid_shift(flat: list[dict], period: float, epoch: float, duration: float, depth: float | None,
                   permutations: int | None = None) -> dict[str, Any]:
    """In-transit motion of the flux-weighted centroid, per sector (the pixel axes differ by camera).

    A transit on the target barely moves the centroid; an eclipse on a neighbour star moves it by
    about depth x separation. Per sector the centroid is detrended with a running median (1 d), the
    in-transit mean is compared with the mean right around the transits, and the sectors are combined
    as a chi-square. offsetArcsec is the implied distance of the dimming source (shift / depth).

    The centroid noise is correlated and has jumps (momentum dumps), so the chi-square p-value alone
    is far too optimistic: at phases without a transit it fell below 1e-4 in ~11 % of the trials.
    The implied source distance is therefore also computed at `permutations` phases without a transit
    (same period and duration, shifted epoch). A SHIFT needs the hypothesis to beat them
    (permutationP <= CENTROID_PERMUTATION_P); limitArcsec is the distance that noise alone exceeds in
    only that fraction of the phases: a dimming neighbour further away would have shown up."""
    from scipy.stats import chi2
    permutations = C.CENTROID_PERMUTATIONS if permutations is None else permutations
    residuals = _centroid_residuals(flat)
    total, dof, offset = _centroid_statistic(residuals, period, epoch, duration, depth)
    if not dof:
        return {'status': 'NO_CENTROIDS'}
    p_value = float(chi2.sf(total, dof))
    null_chi, null_offset = [], []
    span = period - 8 * duration                 # fake transits stay 4 durations away from the real ones
    if permutations and span > 0:
        rng = np.random.default_rng(int(abs(epoch) * 1e4) % (2 ** 32))   # reproducible per hypothesis
        for shift in 4 * duration + rng.uniform(0.0, span, permutations):
            n_total, n_dof, n_offset = _centroid_statistic(residuals, period, epoch + shift, duration, depth)
            if n_dof:
                null_chi.append(n_total / n_dof)
                if n_offset is not None:
                    null_offset.append(n_offset)
    # the test statistic is the implied source distance itself (with a depth), else the chi-square
    if offset is not None and len(null_offset) >= C.CENTROID_MIN_PERMUTATIONS:
        perm_p = (1 + sum(v >= offset for v in null_offset)) / (len(null_offset) + 1)
        limit = float(np.quantile(null_offset, 1 - C.CENTROID_PERMUTATION_P))
    elif len(null_chi) >= C.CENTROID_MIN_PERMUTATIONS:
        perm_p, limit = (1 + sum(v >= total / dof for v in null_chi)) / (len(null_chi) + 1), None
    else:
        perm_p, limit = None, None
    significant = p_value < C.CENTROID_P_VALUE and (offset is None or offset >= C.CENTROID_MIN_OFFSET_ARCSEC) \
        and (perm_p is None or perm_p <= C.CENTROID_PERMUTATION_P)
    return {'status': 'SHIFT' if significant else 'NO_SIGNIFICANT_SHIFT', 'pValue': p_value, 'sectors': dof // 2,
            'permutationP': round(perm_p, 5) if perm_p is not None else None, 'permutations': len(null_chi),
            'offsetArcsec': round(offset, 1) if offset is not None else None,
            'limitArcsec': round(limit, 1) if limit is not None else None}


def _running_median(t: np.ndarray, y: np.ndarray, window: float) -> np.ndarray:
    """Median in bins of a tenth of the window, interpolated back (fast enough for 2-min data)."""
    width = window / 10
    keys = np.floor((t - t.min()) / width).astype(int)
    centers, medians = [], []
    for k in np.unique(keys):
        sel = keys == k
        centers.append(float(np.mean(t[sel])))
        medians.append(float(np.median(y[sel])))
    centers, medians = np.array(centers), np.array(medians)
    smooth = np.array([np.median(medians[np.abs(centers - c) <= window / 2]) for c in centers])
    return np.interp(t, centers, smooth)


# -------------------------------------------------------------------------------------- vetting

def planet_radius(depth: float | None, rstar: float | None) -> float | None:
    if not depth or depth <= 0 or not rstar:
        return None
    return float(math.sqrt(depth) * rstar * 109.076)


def vet(flat: list[dict], signal: dict, star: dict, star_flags: list[str] | None = None) -> dict:
    a = P.assess(flat, signal['period'], signal['epoch'], signal['duration'])
    s = a['search']
    radius = planet_radius(a['depth'], star.get('rstar'))
    flags = list(a['review_flags'])
    if radius and radius > PLANET_RADIUS_LIMIT:
        flags.append('TOO_LARGE_FOR_PLANET')
    sinc = insolation(star.get('teff'), star.get('rstar'), star.get('mstar'), s['period']) \
        if all(star.get(k) for k in ('teff', 'rstar', 'mstar')) else None
    # Two dips years apart fit some period among ~1e5-1e6 trials by chance: a periodic candidate needs
    # MIN_PERIODIC_EVENTS detected transits. Two-transit signals are left to the duo-transit search,
    # which demands SNR >= 7 per event and consistent depth and duration.
    if a['detected_events'] == 2:
        flags.append('ONLY_TWO_TRANSITS')
    flags += [f for f in (star_flags or []) if f == 'SATURATED_STAR']
    established = a['diagnostic_snr'] >= C.DETECTION_SNR and a['detected_events'] >= C.MIN_PERIODIC_EVENTS
    # a saturated star bleeds over many pixels: its centroid says nothing about the source
    centroid = centroid_shift(flat, s['period'], s['epoch'], s['duration'], a['depth']) \
        if established and 'SATURATED_STAR' not in flags else {'status': 'NOT_TESTED'}
    if centroid['status'] == 'SHIFT':
        flags.append('CENTROID_SHIFT_REVIEW')
    severe = {'ODD_EVEN_REVIEW', 'SECONDARY_REVIEW', 'TOO_LARGE_FOR_PLANET', 'SATURATED_STAR', 'CENTROID_SHIFT_REVIEW'} & set(flags)
    status = 'CANDIDATE' if established and not severe else 'REVIEW' if established else 'WEAK'
    return {'status': status, 'period': round(s['period'], 6), 'epoch': round(s['epoch'], 6),
            'duration': round(s['duration'], 5), 'depth': a['depth'], 'depthError': a['depth_error'],
            'snr': round(a['diagnostic_snr'], 2), 'blsSnr': round(signal['snr'], 2), 'sde': round(signal['sde'], 2),
            'coveredEvents': a['covered_events'], 'detectedEvents': a['detected_events'],
            'planetRadiusEarth': round(radius, 2) if radius else None,
            'insolationEarth': round(sinc, 3) if sinc is not None else None,
            'hzZone': hz_zone(star.get('teff'), sinc) if sinc is not None else None,
            'oddEven': a['odd_even_status'], 'secondary': a['secondary_status'], 'depthStability': a['depth_status'],
            'sapPdc': a['sap_pdc_status'], 'centroid': centroid, 'flags': flags, 'evidenceScore': a['evidence_score'],
            'events': [{'time': round(r['center'], 4), 'sector': r['sector'], 'snr': round(r['snr'], 1)}
                       for r in a['events'] if r.get('status') == 'MEASURED'][:40]}


# ------------------------------------------------------------------------------------------ star

def search_products(products: list[dict], star: dict) -> dict[str, Any]:
    record: dict[str, Any] = {'tic': int(star['tic']), 'version': C.VERSION,
                              'sectors': sorted({p['sector'] for p in products}),
                              'providers': sorted({p['provider'] for p in products}),
                              'signals': [], 'singleTransit': None, 'flags': S.star_quality_flags(products)}
    if not products:
        record['status'] = 'NO_DATA'
        return record
    flat = flatten(products)
    flat_long = flatten(products, C.LONG_TREND_DAYS)
    record['activity'] = activity(products)
    rotation = record['activity']['rotationDays'] if record['activity']['prewhitened'] else None
    flat_active = flatten([prewhiten(p, rotation) for p in products]) if rotation else None
    # long transits next to a segment of a few rotations would be partly fitted away: those keep the 4-d window
    active_max = C.ACTIVITY_SEGMENT_ROTATIONS * rotation / C.ACTIVITY_SEGMENT_PER_DURATION if rotation else 0.0
    signals, record['search'] = bls_signals(flat, flat_long, flat_active, active_max)
    record['signals'] = [vet(_flattening(signal['duration'], flat, flat_long, flat_active, active_max),
                             signal, star, record['flags']) for signal in signals]
    mask = [{'period': s['period'], 'epoch': s['epoch'], 'duration': s['duration']} for s in record['signals']]
    single = S.search_star(products, tic=int(star['tic']), teff=star.get('teff'), rstar=star.get('rstar'),
                           mstar=star.get('mstar'), mask=mask or None)
    record['singleTransit'] = {k: single.get(k) for k in ('status', 'flags', 'period', 'hz', 'leadEvent')}
    record['status'] = overall_status(record)
    return record


def overall_status(record: dict) -> str:
    statuses = {s['status'] for s in record['signals']}
    single = (record.get('singleTransit') or {}).get('status')
    single_flags = (record.get('singleTransit') or {}).get('flags') or []
    if 'CANDIDATE' in statuses:
        return 'CANDIDATE'
    if single in ('SINGLE_TRANSIT', 'DUO_TRANSIT', 'MULTI_TRANSIT') and 'TOO_LARGE_FOR_PLANET' not in single_flags \
            and 'SATURATED_STAR' not in record.get('flags', []):
        return 'SINGLE_TRANSIT_CANDIDATE'
    if 'REVIEW' in statuses:
        return 'REVIEW'
    return 'NO_SIGNAL'
