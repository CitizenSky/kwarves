#!/usr/bin/env python3
"""TESS full-frame-image (FFI) light curves: discovery, download, loading and a transit check.

Our photometry uses SPOC 2-min light curves only. Many stars were observed in later sectors only in the
full-frame images. Two public high-level products cover them:

- TESS-SPOC FFI light curves (same columns as SPOC: PDCSAP_FLUX, SAP_FLUX), preferred.
- QLP (MIT Quick-Look Pipeline) light curves: SYS_RM_FLUX (systematics removed, not high-pass
  filtered) is used as flux, SAP_FLUX as comparison; DET_FLUX is not used because its spline
  detrending can suppress long transits.

``transit_check`` measures the candidate's transit at every predicted epoch inside the FFI data with
photometry_v3.event (local linear baseline, red-noise inflation) and compares the depth with the
expected depth. It reports; it adds no evidence points.
"""
from __future__ import annotations

import json
import math
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

import numpy as np

from photometry_v3 import event

MAST = 'https://mast.stsci.edu/api/v0/invoke'
DOWNLOAD = 'https://mast.stsci.edu/api/v0.1/Download/file?uri='
PROVIDERS = ('TESS-SPOC', 'QLP')        # preference order per sector
EVENT_SNR = 3.0
DEPTH_SIGMA = 3.0
CONFIRM_SNR = 5.0                       # combined SNR needed to call the transit confirmed
SHIFTED_SNR = 6.0                       # stricter: the timing search tries many offsets
MIN_EVENTS_TO_CONTRADICT = 2            # one predicted epoch may simply be off after years of drift
DEPTH_RATIO_RANGE = (0.5, 2.0)          # the same planet in another sector: depth within a factor of 2


def _depth_consistent(depth: float, expected: float | None) -> bool:
    return not expected or DEPTH_RATIO_RANGE[0] <= depth / expected <= DEPTH_RATIO_RANGE[1]
FFI_VERDICTS = ('CONFIRMS', 'CONFIRMS_SHIFTED', 'CONTRADICTS', 'INCONCLUSIVE', 'NOT_COVERED', 'NO_FFI_PRODUCT')


def _mast(request: dict, timeout: int = 120) -> list[dict]:
    data = urllib.parse.urlencode({'request': json.dumps(request)}).encode()
    with urllib.request.urlopen(MAST, data=data, timeout=timeout) as response:
        return json.loads(response.read())['data']


def find_ffi_products(tic: int, sectors: list[int] | None = None) -> list[dict[str, Any]]:
    """Best FFI light-curve product per sector (TESS-SPOC before QLP)."""
    filters = [{'paramName': 'target_name', 'values': [str(tic)]},
               {'paramName': 'dataproduct_type', 'values': ['timeseries']},
               {'paramName': 'provenance_name', 'values': list(PROVIDERS)}]
    if sectors:
        filters.append({'paramName': 'sequence_number', 'values': [int(s) for s in sectors]})
    observations = _mast({'service': 'Mast.Caom.Filtered', 'format': 'json',
                          'params': {'columns': 'obsid,provenance_name,sequence_number', 'filters': filters}})
    best: dict[int, dict] = {}
    for row in observations:
        sector, provider = int(row['sequence_number']), row['provenance_name']
        if sector in best and PROVIDERS.index(best[sector]['provider']) <= PROVIDERS.index(provider):
            continue
        files = _mast({'service': 'Mast.Caom.Products', 'format': 'json', 'params': {'obsid': row['obsid']}})
        lc = [f for f in files if str(f.get('productFilename', '')).endswith(('_lc.fits', '_llc.fits'))]
        if lc:
            best[sector] = {'sector': sector, 'provider': provider, 'filename': lc[0]['productFilename'],
                            'uri': lc[0]['dataURI'], 'size': lc[0].get('size')}
    return [best[s] for s in sorted(best)]


def download(product: dict, folder: Path) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / product['filename']
    if not target.is_file() or target.stat().st_size == 0:
        tmp = target.with_suffix('.part')
        urllib.request.urlretrieve(DOWNLOAD + urllib.parse.quote(product['uri']), tmp)
        tmp.replace(target)
    return target


def _header_number(header, key: str) -> float | None:
    try:
        value = float(header.get(key))
    except (TypeError, ValueError):
        return None
    return value if math.isfinite(value) else None


def load_ffi_product(path: Path, tic: int) -> dict[str, Any]:
    """Normalised FFI light curve in the product format of single_transit_search / photometry_v3."""
    from astropy.io import fits
    with fits.open(path, memmap=False) as hdul:
        header, data = hdul[0].header, hdul[1].data
        if int(header.get('TICID', -1)) != int(tic):
            raise ValueError('FFI product TIC mismatch')
        names = set(data.names)
        if 'PDCSAP_FLUX' in names:
            provider, flux_col = 'TESS-SPOC', 'PDCSAP_FLUX'
        elif 'SYS_RM_FLUX' in names:
            provider, flux_col = 'QLP', 'SYS_RM_FLUX'
        else:
            raise ValueError('Unknown FFI light-curve format')
        time = np.array(data['TIME'], float)
        flux = np.array(data[flux_col], float)
        sap = np.array(data['SAP_FLUX'], float)
        keep = np.isfinite(time) & np.isfinite(flux) & np.isfinite(sap) & (data['QUALITY'] == 0) & (flux > 0) & (sap > 0)
        time, flux, sap = time[keep], flux[keep], sap[keep]
        order = np.argsort(time)
        time, flux, sap = time[order], flux[order] / np.median(flux), sap[order] / np.median(sap)
        return {'time': time, 'flux': flux, 'sap': sap, 'sector': int(header['SECTOR']), 'product': Path(path).name,
                'provider': provider, 'cadence_seconds': float(np.median(np.diff(time)) * 86400) if len(time) > 1 else None,
                'crowdsap': _header_number(hdul[1].header, 'CROWDSAP'), 'tessmag': _header_number(header, 'TESSMAG')}


def _combined(products: list[dict], period: float, epoch: float, duration: float) -> tuple[list[dict], float | None, float | None]:
    rows = []
    for product in products:
        t = product['time']
        if len(t) < 50:
            continue
        first = math.ceil((float(t.min()) - epoch) / period)
        last = math.floor((float(t.max()) - epoch) / period)
        for k in range(first, last + 1):
            fit = event(t, product['flux'], epoch + k * period, duration)
            rows.append({'sector': product['sector'], 'provider': product['provider'], 'epoch': k,
                         'time': round(epoch + k * period, 5), 'status': fit.get('status'),
                         'depth': fit.get('depth'), 'error': fit.get('error'), 'snr': fit.get('snr')})
    measured = [r for r in rows if r['status'] == 'MEASURED' and r['error']]
    if not measured:
        return rows, None, None
    weights = np.array([1 / r['error'] ** 2 for r in measured])
    depth = float(np.sum(weights * np.array([r['depth'] for r in measured])) / weights.sum())
    return rows, depth, float(1 / math.sqrt(weights.sum()))


def timing_search(products: list[dict], period: float, epoch: float, duration: float) -> dict[str, Any] | None:
    """Best combined transit within a window around the predicted times (ephemeris drift over years)."""
    window = min(0.5 * period, max(3 * duration, 0.5, 0.02 * period))
    best = None
    for shift in np.arange(-window, window + 1e-9, duration / 4):
        _, depth, error = _combined(products, period, epoch + shift, duration)
        if depth is None or not error:
            continue
        snr = depth / error
        if best is None or snr > best['snr']:
            best = {'shiftDays': float(shift), 'depth': depth, 'depthError': error, 'snr': snr, 'windowDays': window}
    return best


def transit_check(products: list[dict], period: float, epoch: float, duration: float,
                  expected_depth: float | None) -> dict[str, Any]:
    """Measure the transit at every predicted epoch inside the FFI products."""
    result = _transit_check_nominal(products, period, epoch, duration, expected_depth)
    if result['verdict'] == 'CONTRADICTS' and result.get('measured', 0) < MIN_EVENTS_TO_CONTRADICT:
        result['verdict'] = 'INCONCLUSIVE'
        result['flags'] = ['NOT_SEEN_AT_PREDICTED_TIME']
    if result['verdict'] in ('CONTRADICTS', 'INCONCLUSIVE'):
        shifted = timing_search(products, period, epoch, duration)
        if shifted:
            result['timingSearch'] = shifted
            consistent = _depth_consistent(shifted['depth'], expected_depth)
            if shifted['snr'] >= SHIFTED_SNR and consistent and abs(shifted['shiftDays']) > duration / 4:
                result['verdict'] = 'CONFIRMS_SHIFTED'
            elif shifted['snr'] >= SHIFTED_SNR and not consistent:
                result['verdict'] = 'INCONCLUSIVE'   # a periodic dip exists, but with a different depth
                result['flags'] = ['DEPTH_MISMATCH']
            elif result['verdict'] == 'CONTRADICTS' and expected_depth and \
                    shifted['depth'] >= DEPTH_RATIO_RANGE[0] * expected_depth - DEPTH_SIGMA * shifted['depthError']:
                result['verdict'] = 'INCONCLUSIVE'   # a dip of that depth may sit at a shifted time
    return result


def _transit_check_nominal(products: list[dict], period: float, epoch: float, duration: float,
                           expected_depth: float | None) -> dict[str, Any]:
    rows = []
    for product in products:
        t = product['time']
        if len(t) < 50:
            continue
        first = math.ceil((float(t.min()) - epoch) / period)
        last = math.floor((float(t.max()) - epoch) / period)
        for k in range(first, last + 1):
            fit = event(t, product['flux'], epoch + k * period, duration)
            rows.append({'sector': product['sector'], 'provider': product['provider'], 'epoch': k,
                         'time': round(epoch + k * period, 5), 'status': fit.get('status'),
                         'depth': fit.get('depth'), 'error': fit.get('error'), 'snr': fit.get('snr')})
    measured = [r for r in rows if r['status'] == 'MEASURED']
    result: dict[str, Any] = {'predictedInData': len(rows), 'measured': len(measured),
                              'detected': sum(1 for r in measured if (r['snr'] or 0) >= EVENT_SNR),
                              'events': rows, 'evidencePoints': 0}
    if not products:
        result['verdict'] = 'NO_FFI_PRODUCT'
        return result
    if not measured:
        result['verdict'] = 'NOT_COVERED'
        return result
    weights = np.array([1 / r['error'] ** 2 for r in measured])
    depth = float(np.sum(weights * np.array([r['depth'] for r in measured])) / weights.sum())
    error = float(1 / math.sqrt(weights.sum()))
    result.update(depth=depth, depthError=error, snr=depth / error if error else None)
    if expected_depth and expected_depth > 0:
        result['expectedDepth'] = expected_depth
        result['depthRatio'] = depth / expected_depth
        if depth < expected_depth - DEPTH_SIGMA * error:
            # the transit should have been seen at this precision but the data stay flat
            result['verdict'] = 'CONTRADICTS' if expected_depth > DEPTH_SIGMA * error else 'INCONCLUSIVE'
        elif depth / error >= CONFIRM_SNR and _depth_consistent(depth, expected_depth):
            result['verdict'] = 'CONFIRMS'
        else:
            result['verdict'] = 'INCONCLUSIVE'
    else:
        result['verdict'] = 'CONFIRMS' if depth / error >= 5 else 'INCONCLUSIVE'
    return result
