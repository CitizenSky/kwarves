"""Which TESS light curves exist per star (SPOC 2-min/20 s, TESS-SPOC FFI, QLP FFI).

One MAST query per batch of TICs. A batch that still fails after retries raises: the caller keeps
those stars pending (never "no data"), so a MAST outage cannot silently drop part of the sky.
"""
from __future__ import annotations

import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Iterable

import config as C

MAST = 'https://mast.stsci.edu/api/v0/invoke'
DOWNLOAD = 'https://mast.stsci.edu/api/v0.1/Download/file?uri='


class NetworkError(RuntimeError):
    """MAST unreachable or overloaded: the star is retried later, it never counts as a failed attempt."""


def _network(exc: BaseException) -> bool:
    import socket
    import urllib.error
    if isinstance(exc, urllib.error.HTTPError):
        return exc.code in (408, 429) or exc.code >= 500
    return isinstance(exc, (urllib.error.URLError, TimeoutError, socket.timeout, ConnectionError))


def mast(request: dict, timeout: int = 180) -> list[dict]:
    data = urllib.parse.urlencode({'request': json.dumps(request)}).encode()
    try:
        with urllib.request.urlopen(MAST, data=data, timeout=timeout) as response:
            return json.loads(response.read())['data']
    except Exception as exc:
        if _network(exc):
            raise NetworkError(f'MAST: {exc}') from exc
        raise


def _rank(row: dict) -> tuple[int, float]:
    """SPOC before TESS-SPOC before QLP; within SPOC 120 s before 20 s (same sector)."""
    provider = row['provenance_name']
    exptime = float(row.get('t_exptime') or 0)
    return C.PROVIDERS.index(provider), abs(exptime - 120)


MULTI_SECTOR = re.compile(r'-s\d{4}-s\d{4}-')   # SPOC multi-sector DV reports carry no light curve


def best_per_sector(rows: Iterable[dict]) -> list[dict[str, Any]]:
    best: dict[int, dict] = {}
    for row in rows:
        if row.get('provenance_name') not in C.PROVIDERS or row.get('sequence_number') is None:
            continue
        if MULTI_SECTOR.search(str(row.get('obs_id') or '')):
            continue
        sector = int(row['sequence_number'])
        if sector not in best or _rank(row) < _rank(best[sector]):
            best[sector] = row
    return [{'sector': s, 'provider': best[s]['provenance_name'], 'obsid': str(best[s]['obsid']),
             'exptime': float(best[s].get('t_exptime') or 0)} for s in sorted(best)]


def inventory_batch(tics: list[int]) -> dict[int, list[dict]]:
    """Best light-curve observation per sector for every TIC of the batch (empty list = none at MAST)."""
    request = {'service': 'Mast.Caom.Filtered', 'format': 'json', 'pagesize': 200000, 'page': 1, 'params': {
        'columns': 'target_name,obsid,obs_id,provenance_name,sequence_number,t_exptime',
        'filters': [{'paramName': 'target_name', 'values': [str(t) for t in tics]},
                    {'paramName': 'obs_collection', 'values': ['TESS', 'HLSP']},
                    {'paramName': 'dataproduct_type', 'values': ['timeseries']},
                    {'paramName': 'provenance_name', 'values': list(C.PROVIDERS)}]}}
    error = None
    for attempt in range(C.INVENTORY_RETRIES):
        try:
            rows = mast(request)
            break
        except Exception as exc:  # retried; the last failure propagates
            error = exc
            time.sleep(5 * 2 ** attempt)
    else:
        raise RuntimeError(f'MAST inventory failed for {len(tics)} TICs: {error}')
    by_tic: dict[int, list[dict]] = {int(t): [] for t in tics}
    for row in rows:
        try:
            tic = int(str(row['target_name']).replace('TIC', '').strip())
        except ValueError:
            continue
        if tic in by_tic:
            by_tic[tic].append(row)
    return {tic: best_per_sector(rows) for tic, rows in by_tic.items()}


def product_files(observations: list[dict]) -> list[dict]:
    """Light-curve file (name, URI) for each chosen observation."""
    if not observations:
        return []
    ids = ','.join(o['obsid'] for o in observations)
    files = mast({'service': 'Mast.Caom.Products', 'format': 'json', 'params': {'obsid': ids}})
    by_obs: dict[str, dict] = {}
    for item in files:
        name = str(item.get('productFilename', ''))
        if name.endswith(('_lc.fits', '_llc.fits')) and not name.endswith('_fast-lc.fits'):
            by_obs.setdefault(str(item.get('obsID') or item.get('parent_obsid')), item)
    out = []
    for o in observations:
        item = by_obs.get(o['obsid'])
        if item is None:  # 20-s products are named *_fast-lc.fits
            item = next((f for f in files if str(f.get('obsID')) == o['obsid']
                         and str(f.get('productFilename', '')).endswith('lc.fits')), None)
        if item:
            out.append({**o, 'filename': item['productFilename'], 'uri': item['dataURI']})
    return out


def download(product: dict, folder) -> Path:
    """Light-curve file into folder. A stalled connection times out (C.DOWNLOAD_TIMEOUT per read) instead of
    blocking a survey worker for good; the star then stays queued as a network error."""
    from pathlib import Path
    import shutil
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / product['filename']
    if not target.is_file() or target.stat().st_size == 0:
        tmp = target.with_suffix('.part')
        try:
            with urllib.request.urlopen(DOWNLOAD + urllib.parse.quote(product['uri']), timeout=C.DOWNLOAD_TIMEOUT) as response, \
                    open(tmp, 'wb') as handle:
                shutil.copyfileobj(response, handle, 1 << 20)
        except Exception as exc:
            tmp.unlink(missing_ok=True)
            if _network(exc):
                raise NetworkError(f'download {product["filename"]}: {exc}') from exc
            raise
        tmp.replace(target)
    return target
