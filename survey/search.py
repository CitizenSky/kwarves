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
    """
    from astropy.io import fits
    with fits.open(path, memmap=False) as hdul:
        header, data = hdul[0].header, hdul[1].data
        if int(header.get('TICID', -1)) != int(tic):
            raise ValueError('TIC mismatch')
        names = set(data.names)
        flux_col = 'PDCSAP_FLUX' if 'PDCSAP_FLUX' in names else 'SYS_RM_FLUX' if 'SYS_RM_FLUX' in names else None
        if flux_col is None or 'SAP_FLUX' not in names:
            raise ValueError('unknown light-curve format')
        time = np.array(data['TIME'], float)
        flux = np.array(data[flux_col], float)
        sap = np.array(data['SAP_FLUX'], float)
        quality = np.array(data['QUALITY']) if 'QUALITY' in names else np.zeros(len(time), int)
        keep = np.isfinite(time) & np.isfinite(flux) & np.isfinite(sap) & (quality == 0) & (flux > 0) & (sap > 0)
        time, flux, sap = time[keep], flux[keep], sap[keep]
        if len(time) < 100:
            raise ValueError('too few valid points')
        order = np.argsort(time)
        time, flux, sap = time[order], flux[order] / np.median(flux), sap[order] / np.median(sap)
        sigma = S._robust_sigma(flux)
        keep = flux - 1 < 5 * sigma if np.isfinite(sigma) else np.ones(len(flux), bool)
        name = Path(path).name
        provider = 'QLP' if '_qlp_' in name else 'TESS-SPOC' if 'tess-spoc' in name else 'SPOC'
        diluted = provider == 'QLP' and contratio is not None and math.isfinite(contratio) and contratio > 0
        if diluted:
            flux, sap = flux * (1 + contratio) - contratio, sap * (1 + contratio) - contratio
        return {'dilutionCorrected': bool(diluted), 'time': time[keep], 'flux': flux[keep], 'sap': sap[keep], 'sector': int(header['SECTOR']),
                'product': name, 'provider': provider,
                'cadence_seconds': float(np.median(np.diff(time)) * 86400),
                'crowdsap': S._header_number(hdul[1].header, 'CROWDSAP'),
                'tessmag': S._header_number(header, 'TESSMAG')}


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
        out.append({**product, 'time': t, 'flux': f, 'sap': np.interp(t, product['time'], product['sap'])})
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
                  y_long: np.ndarray | None = None, e_long: np.ndarray | None = None) -> dict[str, np.ndarray]:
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
        long_trend = y_long is not None and float(use.max()) >= C.LONG_TREND_MIN_DURATION
        ys, es = (y_long, e_long) if long_trend else (y, e)
        xb, yb, eb = _rebin(x, ys, es, width) if width > C.BIN_MINUTES * 1.2 else (x, ys, es)
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            result = BoxLeastSquares(xb, yb, dy=eb).power(periods[sel], use, objective='snr', oversample=C.BLS_PHASE_OVERSAMPLE)
        for key in parts:
            parts[key].append(np.asarray(getattr(result, key), float))
    return {k: np.concatenate(v) if v else np.array([]) for k, v in parts.items()}


def bls_signals(products: list[dict], long_products: list[dict] | None = None) -> tuple[list[dict], dict]:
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
        result = segmented_bls(x, y, e, periods, yl, ell)
        power = result['power']
        if not len(power) or not np.isfinite(power).any():
            break
        i = int(np.nanargmax(power))
        period, epoch, duration = (float(result[k][i]) for k in ('period', 'transit_time', 'duration'))
        depth, snr = float(result['depth'][i]), float(result['depth_snr'][i])
        if snr < C.DETECTION_SNR or depth <= 0:
            break
        long_trend = yl is not None and duration >= C.LONG_TREND_MIN_DURATION
        rows = epoch_depths(x, yl if long_trend else y, ell if long_trend else e, period, epoch, duration)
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
    severe = {'ODD_EVEN_REVIEW', 'SECONDARY_REVIEW', 'TOO_LARGE_FOR_PLANET', 'SATURATED_STAR'} & set(flags)
    status = 'CANDIDATE' if established and not severe else 'REVIEW' if established else 'WEAK'
    return {'status': status, 'period': round(s['period'], 6), 'epoch': round(s['epoch'], 6),
            'duration': round(s['duration'], 5), 'depth': a['depth'], 'depthError': a['depth_error'],
            'snr': round(a['diagnostic_snr'], 2), 'blsSnr': round(signal['snr'], 2), 'sde': round(signal['sde'], 2),
            'coveredEvents': a['covered_events'], 'detectedEvents': a['detected_events'],
            'planetRadiusEarth': round(radius, 2) if radius else None,
            'insolationEarth': round(sinc, 3) if sinc is not None else None,
            'hzZone': hz_zone(star.get('teff'), sinc) if sinc is not None else None,
            'oddEven': a['odd_even_status'], 'secondary': a['secondary_status'], 'depthStability': a['depth_status'],
            'sapPdc': a['sap_pdc_status'], 'flags': flags, 'evidenceScore': a['evidence_score'],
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
    signals, record['search'] = bls_signals(flat, flat_long)
    record['signals'] = [vet(flat_long if signal['duration'] >= C.LONG_TREND_MIN_DURATION else flat,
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
