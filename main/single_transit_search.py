#!/usr/bin/env python3
"""Search native TESS light curves for single and double transits (long periods, HZ).

The periodic BLS search needs at least two transits inside one stitched light curve, so
Earth analogues around K dwarfs (P about 80-300 d) are mostly missed. This search looks for
individual transit-like events instead and derives what the period can be:

1. Matched box filter over time (no period), per sector and duration; noise is calibrated
   per sector from the depth series itself, so correlated noise raises the threshold.
2. Each peak is re-measured with photometry_v3.event (local fit with red-noise inflation)
   and must have data before and after the event.
3. One event  -> SINGLE_TRANSIT: periods are allowed only where no other transit epoch falls
   on covered data; the duration with the stellar density gives a second constraint.
   Two or more consistent events -> DUO_TRANSIT / MULTI_TRANSIT: the period is the spacing
   divided by n; aliases whose extra epochs fall on covered flat data are excluded.
4. Insolation and HZ zone (earth_similarity.py) for every allowed period, weighted with
   the geometric and observation probability (P^-5/3 per log P).

Results describe detections for follow-up; they never add evidence points.
Input: an inventory JSON (TIC -> list of SPOC FITS paths, as for reassess_v3.py) or
``--fetch`` to download SPOC light curves from MAST.
"""

# ---- Überblick (deutsch) ------------------------------------------------------------
# Einzeltransit-Suche: findet einzelne Transits ohne vorher eine Periode zu kennen. Die periodische Suche
# (BLS) braucht mehrere Transits; Planeten in der HZ von K-Zwergen (80 bis 300 Tage) zeigen in TESS aber oft
# nur einen oder zwei. Ablauf: (1) Box-Filter über die Zeit, Rauschen je Sektor aus der eigenen Messreihe
# kalibriert, (2) jedes Ereignis mit einer unabhängigen lokalen Anpassung bestätigen und auf Warnzeichen
# prüfen (SAP gegen PDCSAP, Datenlücke, korreliertes Rauschen), (3) aus der Dauer und den Lücken ableiten,
# welche Perioden überhaupt möglich sind, (4) HZ-Gewichte für diese Perioden. Produktiv gilt die Schwelle SNR
# 7 (Kalibrierung in HZ Deep Search: bei Sternen mit vielen Sektoren zu niedrig).
# --------------------------------------------------------------------------------------

from __future__ import annotations

import argparse
import json
import math
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from earth_similarity import hz_zone, insolation  # noqa: E402
from photometry_v3 import event, prepare  # noqa: E402
from reassess_v3 import is_legacy_qlp, native_flux_column, product_rank, provider  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT / "special" / "single_transits" / "single_transit_results.json"
VERSION = "1.1.1"
CONFIG = {
    "durations_days": [0.06, 0.09, 0.13, 0.18, 0.25, 0.35, 0.5, 0.7],
    "center_step_fraction": 0.25,   # box centre step as a fraction of the duration
    "filter_snr": 7.0,              # matched-filter threshold (sector-calibrated)
    "event_snr": 7.0,               # threshold of the independent local fit
    "min_fill": 0.6,                # in-box points relative to the expected cadence count
    "max_events": 6,
    "max_depth": 0.08,              # deeper dips are stellar eclipses rather than planets
    "planet_radius_limit_earth": 22.0,
    "pair_depth_ratio": 2.0,        # depths of two events of the same planet agree within this factor
    "pair_duration_ratio": 1.6,
    "alias_exclusion_sigma": 3.0,
    "max_alias_n": 60,
    "min_period_days": 1.0,
    "max_period_days": 1000.0,
    "period_grid_points": 6000,
    "duration_period_range": [0.5, 3.0],  # allowed P / P(duration, b=0): impact parameter and stellar errors
    "sap_disagreement_ratio": 0.5,
    # PDCSAP removes the light of neighbours: depth_pdc should equal depth_sap / CROWDSAP. A PDC depth far
    # from that means the cotrending (systematics shared with other stars) changed the dip.
    "depth_consistency_range": [0.5, 2.0],
    "blended_crowdsap": 0.8,        # less than 80 % of the aperture light from the target
    "saturated_tmag": 6.0,          # brighter stars saturate; bleed columns and huge apertures
    "max_red_noise_factor": 3.0,    # stronger correlated noise around the event: systematics
    "gap_days": 0.1,
    "mask_min_visible_transits": 3, # only an established periodic signal is masked before the search                # data gaps this long start ramps (momentum dumps, downlinks)
}
SINGLE_TRANSIT_STATUSES = {"NO_DATA", "NO_EVENT", "SYSTEMATICS_ONLY", "SINGLE_TRANSIT", "DUO_TRANSIT", "MULTI_TRANSIT"}
METHOD = ("Matched box filter over time with sector-calibrated noise, confirmation by a local fit with "
          "red-noise inflation; period constraints from data coverage and the transit duration; HZ weights "
          "P^-5/3 per log P. Detection list for follow-up, no evidence.")


# ---------------------------------------------------------------- physics

# [de] Welche Periode passt zu dieser Transitdauer bei einem zentralen Transit? (Kepler III mit Sterndichte.)
def period_from_duration(duration: float, rstar: float | None, mstar: float | None) -> float | None:
    """Period [d] of a central (b=0), circular transit with this full duration [d]."""
    if not duration or not rstar or not mstar or rstar <= 0 or mstar <= 0:
        return None
    scale = 0.00465047 * rstar * mstar ** (-1 / 3) * 365.25 ** (2 / 3) / math.pi
    return (duration / scale) ** 3


# [de] Planetenradius in Erdradien aus Tiefe und Sternradius.
def planet_radius(depth: float, rstar: float | None) -> float | None:
    if rstar is None or depth is None or depth <= 0:
        return None
    return math.sqrt(depth) * rstar * 109.1


# ---------------------------------------------------------------- light curves

# [de] Baut aus Zeit- und Flusswerten ein Produkt im Format der Suche (für Tests und HZ Deep Search).
def products_from_arrays(time: np.ndarray, flux: np.ndarray, sector: int = 0, sap: np.ndarray | None = None) -> dict:
    product = {"time": np.asarray(time, float), "flux": np.asarray(flux, float), "sector": int(sector),
               "product": f"sector_{sector}"}
    if sap is not None:
        product["sap"] = np.asarray(sap, float)
    return product


# [de] Liest eine Original-SPOC-Lichtkurve und normiert sie je Sektor.
def load_product(path: str, tic: int) -> dict:
    """Native SPOC product, normalised per sector only.

    No smoothing filter: a 2-day trend fit (photometry_v3.prepare) removes a large part of a
    0.3-0.7 d long HZ transit. The box filter and the local fit use their own local baselines.
    """
    from astropy.io import fits
    with fits.open(path, memmap=False) as hdul:
        if int(hdul[0].header.get("TICID", -1)) != tic:
            raise ValueError("Original FITS TIC mismatch")
        data = hdul[1].data
        legacy = is_legacy_qlp(set(data.names), Path(path).name)  # older QLP: SAP_FLUX only (reassess_v3)
        column = "SAP_FLUX" if legacy else native_flux_column(set(data.names))
        if column is None or not {"TIME", "SAP_FLUX", "QUALITY"} <= set(data.names):
            raise ValueError("No systematics-corrected flux (PDCSAP_FLUX, SYS_RM_FLUX) and no legacy QLP SAP_FLUX")
        time = np.array(data["TIME"], float)
        pdc = np.array(data[column], float)
        sap = np.array(data["SAP_FLUX"], float)
        keep = np.isfinite(time) & np.isfinite(pdc) & np.isfinite(sap) & (data["QUALITY"] == 0) & (pdc > 0) & (sap > 0)
        time, pdc, sap = time[keep], pdc[keep], sap[keep]
        order = np.argsort(time)
        time, pdc, sap = time[order], pdc[order] / np.median(pdc), sap[order] / np.median(sap)
        # only upward outliers (flares, cosmic rays) are removed; dips stay untouched
        sigma = _robust_sigma(pdc)
        keep = pdc - np.median(pdc) < 5 * sigma if np.isfinite(sigma) else np.ones(len(pdc), bool)
        product = {"time": time[keep], "flux": pdc[keep], "sector": int(hdul[0].header["SECTOR"]),
                   "product": Path(path).name, "provider": provider(Path(path).name),
                   "cadence_seconds": float(np.median(np.diff(time)) * 86400),
                   "crowdsap": _header_number(hdul[1].header, "CROWDSAP"),
                   "tessmag": _header_number(hdul[0].header, "TESSMAG"), "legacySapOnly": legacy}
        if not legacy:  # legacy QLP has one flux only: no SAP/PDC comparison
            product["sap"] = sap[keep]
        return product


def _header_number(header, key: str) -> float | None:
    try:
        value = float(header.get(key))
    except (TypeError, ValueError):
        return None
    return value if math.isfinite(value) else None


# [de] Warnungen für den ganzen Stern, die Einzelereignisse unzuverlässig machen: zu hell (gesättigt) oder
# Licht vieler Nachbarsterne in der Apertur.
def star_quality_flags(products: list[dict]) -> list[str]:
    """Star-level warnings that make single events unreliable (saturation, blended aperture)."""
    flags = []
    tmag = [p.get("tessmag") for p in products if p.get("tessmag") is not None]
    crowd = [p.get("crowdsap") for p in products if p.get("crowdsap") is not None]
    if tmag and min(tmag) < CONFIG["saturated_tmag"]:
        flags.append("SATURATED_STAR")
    if crowd and min(crowd) < CONFIG["blended_crowdsap"]:
        flags.append("BLENDED_APERTURE")
    return flags


# [de] Lädt alle Original-Lichtkurven eines Sterns, je Sektor nur eine Taktung.
def load_products(paths: Iterable[str], tic: int) -> tuple[list[dict], list[dict]]:
    """Native products (SPOC, TESS-SPOC, QLP), one per sector (same rule as reassess_v3)."""
    products, errors, chosen = [], [], {}
    for path in paths:
        try:
            product = load_product(path, tic)
        except Exception as exc:  # unreadable or foreign products are reported, not fatal
            errors.append({"product": Path(path).name, "error": str(exc)})
            continue
        if not len(product["time"]):  # e.g. a truncated download: reported like an unreadable product
            errors.append({"product": Path(path).name, "error": "no valid data points"})
            continue
        products.append(product)
    for product in products:
        rank = product_rank(product)
        if product["sector"] not in chosen or rank < chosen[product["sector"]][0]:
            chosen[product["sector"]] = (rank, product)
    return [value[1] for _, value in sorted(chosen.items())], errors


# [de] Lädt SPOC-Lichtkurven direkt von MAST herunter.
def fetch_spoc_products(tic: int, folder: Path) -> list[str]:
    """Download SPOC light-curve FITS from MAST (no lightkurve dependency)."""
    folder.mkdir(parents=True, exist_ok=True)

    def mast(request: dict) -> dict:
        data = urllib.parse.urlencode({"request": json.dumps(request)}).encode()
        with urllib.request.urlopen("https://mast.stsci.edu/api/v0/invoke", data=data, timeout=120) as response:
            return json.loads(response.read())

    observations = mast({"service": "Mast.Caom.Filtered", "format": "json", "params": {
        "columns": "obsid", "filters": [
            {"paramName": "target_name", "values": [str(tic)]},
            {"paramName": "obs_collection", "values": ["TESS"]},
            {"paramName": "provenance_name", "values": ["SPOC"]},
            {"paramName": "dataproduct_type", "values": ["timeseries"]}]}})["data"]
    paths = []
    for row in observations:
        files = mast({"service": "Mast.Caom.Products", "format": "json", "params": {"obsid": row["obsid"]}})["data"]
        for item in files:
            name = item.get("productFilename", "")
            if not name.endswith("_lc.fits"):
                continue
            target = folder / name
            if not target.is_file():
                url = "https://mast.stsci.edu/api/v0.1/Download/file?uri=" + urllib.parse.quote(item["dataURI"])
                urllib.request.urlretrieve(url, target)
            paths.append(str(target))
    return sorted(set(paths))


# ---------------------------------------------------------------- event search

def _robust_sigma(values: np.ndarray) -> float:
    values = values[np.isfinite(values)]
    if len(values) < 10:
        return float("nan")
    return float(1.4826 * np.median(np.abs(values - np.median(values))))


# [de] Schneller Box-Filter: an jeder Position Tiefe eines Kastens dieser Dauer gegen seine Umgebung, als SNR,
# kalibriert an der Streuung aller Positionen des Sektors.
def box_scan(time: np.ndarray, flux: np.ndarray, duration: float) -> dict[str, np.ndarray]:
    """Depth and sector-calibrated SNR of a box of this duration at every centre."""
    cadence = float(np.median(np.diff(time))) if len(time) > 1 else float("nan")
    centers = np.arange(time[0] + duration, time[-1] - duration, duration * CONFIG["center_step_fraction"])
    if not len(centers) or not np.isfinite(cadence) or cadence <= 0:
        return {"center": np.array([]), "depth": np.array([]), "snr": np.array([])}
    cumulative = np.concatenate(([0.0], np.cumsum(flux)))

    def window_mean(lo: np.ndarray, hi: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        a, b = np.searchsorted(time, lo), np.searchsorted(time, hi)
        n = b - a
        with np.errstate(invalid="ignore", divide="ignore"):
            return (cumulative[b] - cumulative[a]) / n, n

    expected = duration / cadence
    inside, n_in = window_mean(centers - duration / 2, centers + duration / 2)
    left, n_left = window_mean(centers - 3 * duration, centers - duration)
    right, n_right = window_mean(centers + duration, centers + 3 * duration)
    usable = (n_in >= CONFIG["min_fill"] * expected) & (n_left >= expected) & (n_right >= expected)
    depth = np.where(usable, (left + right) / 2 - inside, np.nan)
    sigma = _robust_sigma(depth)
    snr = (depth - np.nanmedian(depth)) / sigma if np.isfinite(sigma) and sigma > 0 else np.full_like(depth, np.nan)
    return {"center": centers, "depth": depth, "snr": snr}


# [de] Wie korreliert ist das Rauschen neben dem Ereignis? Werte über 3 deuten auf Systematik.
def out_of_transit_red_noise(time: np.ndarray, flux: np.ndarray, center: float, duration: float) -> float | None:
    """Scatter of duration-wide bins next to the event relative to white noise (1 = white).

    Measured outside the transit only, so a deep transit with a non-box shape cannot inflate it.
    """
    near = (np.abs(time - center) > duration) & (np.abs(time - center) < 6 * duration + 0.5)
    x, y = time[near] - center, flux[near]
    if len(x) < 30:
        return None
    y = y - np.polyval(np.polyfit(x, y, 2), x)
    bins = np.floor(x / duration).astype(int)
    counts = np.array([(bins == k).sum() for k in np.unique(bins)])
    means = np.array([y[bins == k].mean() for k in np.unique(bins)])
    full = counts >= 0.6 * counts.max()
    white = _robust_sigma(y) / math.sqrt(float(np.median(counts[full]))) if full.sum() >= 4 else float("nan")
    if not np.isfinite(white) or white <= 0:
        return None
    return float(_robust_sigma(means[full]) / white) if full.sum() >= 10 else float(np.std(means[full]) / white)


# [de] Liegt eine Datenlücke dicht neben dem Ereignis? Nach Lücken entstehen oft Rampen, die wie Einbrüche
# aussehen.
def near_gap(time: np.ndarray, center: float, duration: float) -> bool:
    """True if a data gap lies within two durations of the event (ramp after the gap)."""
    reach = 2 * duration + CONFIG["gap_days"]
    window = time[(time > center - reach) & (time < center + reach)]
    if len(window) < 2:
        return True
    edges = np.diff(window) > CONFIG["gap_days"]
    return bool(edges.any() or window[0] > center - reach + CONFIG["gap_days"] or window[-1] < center + reach - CONFIG["gap_days"])


# [de] Prüft für ein periodisches Signal jedes Ereignis mit Daten auf Nähe zu einer Datenlücke (dieselbe Regel
# `near_gap` wie bei Einzeltransits). Liegen alle Ereignisse an Lücken, ist das Signal sehr wahrscheinlich Systematik
# (Beispiel TIC 407544108, 18.12.2026). Ändert keine Evidenz.
def periodic_event_gaps(products: list[dict], signal: dict | None) -> dict | None:
    """Covered epochs of a periodic signal and how many of them lie near a data gap."""
    if not signal or not products:
        return None
    period, epoch, duration = float(signal["period"]), float(signal["epoch"]), float(signal["duration"])
    events = []
    for product in products:
        time = np.asarray(product["time"], float)
        time = time[np.isfinite(time)]
        if len(time) < 2:
            continue
        for n in range(int(np.floor((time.min() - epoch) / period)), int(np.ceil((time.max() - epoch) / period)) + 1):
            center = epoch + n * period
            if np.sum(np.abs(time - center) < duration / 2) < 5:  # the event needs data in transit
                continue
            events.append({"epoch": n, "time": round(center, 5), "sector": product.get("sector"),
                           "nearGap": near_gap(time, center, duration)})
    events.sort(key=lambda e: e["time"])
    return {"signal": signal, "coveredEvents": len(events), "nearGapEvents": sum(e["nearGap"] for e in events),
            "events": events}


# [de] Blendet die Transits eines bereits bekannten periodischen Signals aus.
def mask_signal(product: dict, mask: list[dict] | None) -> dict:
    """Copy of the product without the in-transit points of a known periodic signal."""
    if not mask:
        return product
    keep = np.ones(len(product["time"]), bool)
    for known in mask:
        phase = (product["time"] - known["epoch"] + known["period"] / 2) % known["period"] - known["period"] / 2
        keep &= np.abs(phase) > known["duration"]
    return {**product, **{key: product[key][keep] for key in ("time", "flux", "sap") if key in product}}


# [de] Findet Einzelereignisse: Kandidaten aus dem Box-Filter, je eines lokal angepasst (beste Dauer), mit
# Kennzeichen für SAP/PDCSAP-Widerspruch, Datenlücke und korreliertes Rauschen. Ereignisse ohne Kennzeichen
# gelten als sauber.
def find_events(products: list[dict], mask: list[dict] | None = None) -> list[dict]:
    """Transit-like single events, strongest first, confirmed by an independent local fit."""
    peaks = []
    products = [mask_signal(product, mask) for product in products]
    for product in products:
        time, flux = product["time"], product["flux"]
        if len(time) < 100:
            continue
        for duration in CONFIG["durations_days"]:
            scan = box_scan(time, flux, duration)
            hits = np.where(scan["snr"] >= CONFIG["filter_snr"])[0]
            peaks.extend((float(scan["snr"][i]), float(scan["center"][i]), duration, product) for i in hits)
    peaks.sort(key=lambda row: -row[0])

    accepted: list[dict] = []
    for snr, center, duration, product in peaks:
        if len(accepted) >= CONFIG["max_events"]:
            break
        if any(abs(center - other["time"]) < 1.5 * max(duration, other["durationDays"]) + 0.5 for other in accepted):
            continue
        fits = [(d, event(product["time"], product["flux"], center, d)) for d in CONFIG["durations_days"]]
        fits = [(d, f) for d, f in fits if f.get("status") == "MEASURED"]
        if not fits:
            continue
        duration, fit = max(fits, key=lambda item: item[1]["snr"])  # duration with the best local fit
        if fit["snr"] < CONFIG["event_snr"] or fit["depth"] > CONFIG["max_depth"]:
            continue
        record = {"time": center, "durationDays": duration, "depth": fit["depth"], "depthError": fit["error"],
                  "snr": fit["snr"], "filterSnr": snr, "redNoiseFactor": fit["red_noise_factor"],
                  "sector": product["sector"], "product": product.get("product"), "flags": []}
        if "sap" in product:
            sap_fit = event(product["time"], product["sap"], center, duration)
            if sap_fit.get("status") == "MEASURED":
                record["sapSnr"] = sap_fit["snr"]
                crowd = product.get("crowdsap")
                # in a blended aperture the SAP dip is diluted by CROWDSAP, so its SNR is lower by that factor
                if sap_fit["snr"] < CONFIG["sap_disagreement_ratio"] * fit["snr"] * (crowd if crowd and 0 < crowd < 1 else 1.0):
                    record["flags"].append("SAP_PDCSAP_DISAGREE")
                if crowd and crowd > 0 and sap_fit["depth"] > 0:
                    ratio = fit["depth"] / (sap_fit["depth"] / crowd)
                    record["pdcToExpectedDepth"] = ratio
                    low, high = CONFIG["depth_consistency_range"]
                    if not low <= ratio <= high:
                        record["flags"].append("SAP_PDCSAP_DEPTH_MISMATCH")
        if near_gap(product["time"], center, duration):
            record["flags"].append("NEAR_DATA_GAP")
        red = out_of_transit_red_noise(product["time"], product["flux"], center, duration)
        record["outOfTransitRedNoise"] = red
        if red is not None and red > CONFIG["max_red_noise_factor"]:
            record["flags"].append("CORRELATED_NOISE")
        accepted.append(record)
    return sorted(accepted, key=lambda row: row["time"])


# ---------------------------------------------------------------- period constraints

# [de] Liegt ein Zeitpunkt in ausreichend dichten Daten?
def _covered(products: list[dict], epochs: np.ndarray, duration: float) -> np.ndarray:
    """True where an epoch has at least min_fill of its in-transit points in the data."""
    covered = np.zeros(len(epochs), bool)
    for product in products:
        time = product["time"]
        cadence = float(np.median(np.diff(time))) if len(time) > 1 else float("nan")
        if not np.isfinite(cadence) or cadence <= 0:
            continue
        n = np.searchsorted(time, epochs + duration / 2) - np.searchsorted(time, epochs - duration / 2)
        covered |= n >= CONFIG["min_fill"] * duration / cadence
    return covered


def _data_span(products: list[dict]) -> tuple[float, float]:
    return (min(float(p["time"][0]) for p in products), max(float(p["time"][-1]) for p in products))


# [de] Bei einem einzigen Transit: Welche Perioden sind möglich? Nur solche, bei denen kein anderer Transit in
# vorhandene Daten gefallen wäre.
def single_transit_periods(products: list[dict], transit: dict) -> np.ndarray:
    """Period grid points allowed by the data: no other epoch may fall on covered data."""
    start, end = _data_span(products)
    grid = np.geomspace(CONFIG["min_period_days"], CONFIG["max_period_days"], CONFIG["period_grid_points"])
    allowed = np.ones(len(grid), bool)
    for i, period in enumerate(grid):
        k = np.arange(math.floor((start - transit["time"]) / period), math.ceil((end - transit["time"]) / period) + 1)
        k = k[k != 0]
        if len(k) and _covered(products, transit["time"] + k * period, transit["durationDays"]).any():
            allowed[i] = False
    return grid[allowed]


def _excluded_by_flat_data(products: list[dict], epoch: float, reference: dict) -> bool:
    for product in products:
        if not (product["time"][0] <= epoch <= product["time"][-1]):
            continue
        fit = event(product["time"], product["flux"], epoch, reference["durationDays"])
        if fit.get("status") == "MEASURED":
            return fit["depth"] < reference["depth"] - CONFIG["alias_exclusion_sigma"] * math.hypot(fit["error"], reference["depthError"])
    return False


# [de] Bei zwei oder mehr Ereignissen: Perioden P = Abstand / n, bei denen alle anderen vorhergesagten
# Transits in Lücken oder auf passende Einbrüche fallen.
def multi_transit_aliases(products: list[dict], events: list[dict]) -> list[dict]:
    """Periods P = spacing / n that put every other epoch on a gap or on a matching dip."""
    first, last = events[0], events[-1]
    spacing = last["time"] - first["time"]
    start, end = _data_span(products)
    aliases = []
    for n in range(1, CONFIG["max_alias_n"] + 1):
        period = spacing / n
        if period < CONFIG["min_period_days"]:
            break
        # every detected event has to sit on the period comb
        if any(abs(((e["time"] - first["time"]) / period) - round((e["time"] - first["time"]) / period)) * period
               > max(e["durationDays"], first["durationDays"]) / 2 for e in events):
            continue
        k = np.arange(math.floor((start - first["time"]) / period), math.ceil((end - first["time"]) / period) + 1)
        epochs = first["time"] + k * period
        epochs = [t for t in epochs if all(abs(t - e["time"]) > e["durationDays"] for e in events)]
        if any(_excluded_by_flat_data(products, t, first) for t in epochs):
            continue
        aliases.append({"n": n, "periodDays": period})
    return aliases


# [de] Größte Gruppe von Ereignissen mit passender Tiefe und Dauer (vermutlich derselbe Planet).
def consistent_group(events: list[dict]) -> list[dict]:
    """The largest group of events with matching depth and duration (same planet)."""
    best: list[dict] = []
    for anchor in sorted(events, key=lambda e: -e["snr"]):
        group = [e for e in events
                 if max(e["depth"], anchor["depth"]) / max(min(e["depth"], anchor["depth"]), 1e-12) <= CONFIG["pair_depth_ratio"]
                 and max(e["durationDays"], anchor["durationDays"]) / min(e["durationDays"], anchor["durationDays"])
                 <= CONFIG["pair_duration_ratio"]]
        if len(group) > len(best):
            best = group
    return sorted(best, key=lambda e: e["time"])


# ---------------------------------------------------------------- habitable zone

# [de] Welcher Anteil der möglichen Perioden liegt in der HZ (konservativ, optimistisch)? Gewichtet mit
# P^(-5/3), weil kürzere Perioden wahrscheinlicher transitieren.
def hz_weights(periods: Iterable[float], teff: float | None, rstar: float | None, mstar: float | None) -> dict[str, Any]:
    periods = np.asarray(list(periods), float)
    if not len(periods) or not all(v and v > 0 for v in (teff, rstar, mstar)):
        return {"optimistic": None, "conservative": None, "zones": {}}
    weights = periods ** (-5 / 3)
    zones: dict[str, float] = {}
    for period, weight in zip(periods, weights):
        zone = hz_zone(teff, insolation(teff, rstar, mstar, period))
        zones[zone] = zones.get(zone, 0.0) + weight
    total = float(weights.sum())
    zones = {zone: round(float(value / total), 3) for zone, value in zones.items()}
    return {"optimistic": round(sum(zones.get(z, 0) for z in ("OPT_HZ_INNEN", "KONSERVATIVE_HZ", "OPT_HZ_AUSSEN")), 3),
            "conservative": zones.get("KONSERVATIVE_HZ", 0.0), "zones": zones}


def _intervals(periods: np.ndarray) -> list[list[float]]:
    """Contiguous runs of the log-spaced grid as [lo, hi] intervals."""
    if not len(periods):
        return []
    ratio = (CONFIG["max_period_days"] / CONFIG["min_period_days"]) ** (1 / (CONFIG["period_grid_points"] - 1))
    runs, start = [], periods[0]
    for previous, current in zip(periods[:-1], periods[1:]):
        if current / previous > ratio * 1.001:
            runs.append([round(float(start), 2), round(float(previous), 2)])
            start = current
    runs.append([round(float(start), 2), round(float(periods[-1]), 2)])
    return runs


# ---------------------------------------------------------------- per star

# [de] Komplette Suche für einen Stern: Ereignisse finden, Status bestimmen (kein Ereignis, nur Systematik,
# Einzeltransit, Doppeltransit ...), mögliche Perioden und HZ-Gewichte.
def search_star(products: list[dict], *, tic: int, teff: float | None = None, rstar: float | None = None,
                mstar: float | None = None, mask: list[dict] | None = None) -> dict[str, Any]:
    record: dict[str, Any] = {"tic": int(tic), "version": VERSION, "status": "NO_EVENT", "events": [],
                              "period": None, "hz": None, "flags": [], "evidencePoints": 0, "method": METHOD,
                              "sectors": sorted({p["sector"] for p in products}),
                              "stellar": {"teff": teff, "rstar": rstar, "mstar": mstar}}
    if not products:
        record["status"] = "NO_DATA"
        return record
    record["flags"] = star_quality_flags(products)
    events = find_events(products, mask)
    for item in events:
        item["planetRadiusEarth"] = planet_radius(item["depth"], rstar)
        item["periodFromDurationDays"] = period_from_duration(item["durationDays"], rstar, mstar)
    record["events"] = [{k: (round(v, 6) if isinstance(v, float) else v) for k, v in e.items()} for e in events]
    if not events:
        return record

    clean = [e for e in events if not e["flags"]]
    if not clean:  # every dip is explained better by systematics than by a transit
        record["status"] = "SYSTEMATICS_ONLY"
        return record
    group = consistent_group(clean)
    lead = max(group, key=lambda e: e["snr"])
    p_duration = lead["periodFromDurationDays"]
    lo_factor, hi_factor = CONFIG["duration_period_range"]
    if (lead["planetRadiusEarth"] or 0) > CONFIG["planet_radius_limit_earth"]:
        record["flags"].append("TOO_LARGE_FOR_PLANET")

    if len(group) == 1:
        record["status"] = "SINGLE_TRANSIT"
        allowed = single_transit_periods(products, lead)
        both = allowed[(allowed >= p_duration * lo_factor) & (allowed <= p_duration * hi_factor)] if p_duration else allowed
        if p_duration and not len(both):
            record["flags"].append("DURATION_INCONSISTENT_WITH_GAPS")
        chosen = both if len(both) else allowed
        record["period"] = {
            "minAllowedDays": round(float(allowed.min()), 2) if len(allowed) else None,
            "fromDurationDays": round(p_duration, 1) if p_duration else None,
            "allowedRanges": _intervals(chosen)[:12],
            "lowDays": round(float(chosen.min()), 2) if len(chosen) else None,
            "highDays": round(float(chosen.max()), 2) if len(chosen) else None,
        }
        record["hz"] = hz_weights(chosen, teff, rstar, mstar)
    else:
        aliases = multi_transit_aliases(products, group)
        consistent = [a for a in aliases if not p_duration or lo_factor * p_duration <= a["periodDays"] <= hi_factor * p_duration]
        chosen = consistent or aliases
        record["status"] = "DUO_TRANSIT" if len(group) == 2 else "MULTI_TRANSIT"
        if not aliases:
            record["flags"].append("NO_CONSISTENT_PERIOD")
        if aliases and not consistent:
            record["flags"].append("DURATION_INCONSISTENT_WITH_ALIASES")
        for alias in chosen:
            s = insolation(teff, rstar, mstar, alias["periodDays"]) if all((teff, rstar, mstar)) else None
            alias["periodDays"] = round(alias["periodDays"], 4)
            alias["insolationEarth"] = round(s, 3) if s is not None else None
            alias["hzZone"] = hz_zone(teff, s) if s is not None else None
        record["period"] = {"fromDurationDays": round(p_duration, 1) if p_duration else None,
                            "spacingDays": round(group[-1]["time"] - group[0]["time"], 4),
                            "aliases": chosen[:20], "eventTimes": [round(e["time"], 4) for e in group],
                            "lowDays": min(a["periodDays"] for a in chosen) if chosen else None,
                            "highDays": max(a["periodDays"] for a in chosen) if chosen else None}
        record["hz"] = hz_weights([a["periodDays"] for a in chosen], teff, rstar, mstar)
    lead_out = {k: (round(v, 6) if isinstance(v, float) else v) for k, v in lead.items()}
    record["leadEvent"] = lead_out
    return record


# ---------------------------------------------------------------- targets and CLI

# [de] Sterne der veröffentlichten Kandidaten mit Sternparametern und ihrem bekannten Signal.
def dashboard_targets(dashboard: Path) -> list[dict]:
    """Stars of the published candidates with stellar parameters and their known periodic signal."""
    from rv_feasibility import load_stellar_catalogue
    catalogue = load_stellar_catalogue()
    summary = json.loads((dashboard / "candidates-summary.json").read_text(encoding="utf-8"))["candidates"]
    targets = []
    for candidate in summary:
        detail_path = dashboard / str(candidate.get("detailsPath") or "")
        detail = json.loads(detail_path.read_text(encoding="utf-8")) if detail_path.is_file() else {}
        tic = int(candidate["tic"])
        native = detail.get("nativeLightcurve") or {}
        mask = None
        # A periodic signal with several visible transits is removed so that its events do not hide a
        # long-period planet. Weak or single-event signals are not masked: that event is the target.
        if (int(candidate.get("visibleTransits") or 0) >= CONFIG["mask_min_visible_transits"]
                and all(native.get(key) for key in ("period", "epoch", "duration"))):
            mask = [{"period": float(native["period"]), "epoch": float(native["epoch"]),
                     "duration": float(native["duration"])}]
        signal = ({"period": float(native["period"]), "epoch": float(native["epoch"]), "duration": float(native["duration"])}
                  if all(native.get(key) for key in ("period", "epoch", "duration")) else None)
        targets.append({"tic": tic, "teff": detail.get("teff"), "rstar": detail.get("starRadius"),
                        "mstar": catalogue.get(tic, {}).get("mstar"), "mask": mask, "signal": signal})
    return targets


# [de] Kommandozeile: Suche für alle Sterne des Inventars, Ergebnisse speichern.
def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--inventory", type=Path, help="JSON: TIC -> list of SPOC light-curve FITS paths")
    parser.add_argument("--fetch", type=Path, help="Download SPOC light curves from MAST into this folder")
    parser.add_argument("--tic", type=int, nargs="*", help="Only these TICs")
    parser.add_argument("--dashboard", type=Path, default=ROOT / "dashboard")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--limit", type=int)
    args = parser.parse_args(argv)
    if not args.inventory and not args.fetch:
        parser.error("--inventory or --fetch is required")

    targets = dashboard_targets(args.dashboard)
    known = {t["tic"]: t for t in targets}
    if args.tic:
        targets = [known.get(tic, {"tic": tic, "teff": None, "rstar": None, "mstar": None}) for tic in args.tic]
    inventory = json.loads(args.inventory.read_text()) if args.inventory else {}
    if args.inventory and not args.tic:
        targets = [t for t in targets if str(t["tic"]) in inventory]
    targets = targets[: args.limit] if args.limit else targets

    previous = json.loads(args.output.read_text()) if args.output.is_file() else {}
    results = {int(k): v for k, v in previous.get("stars", {}).items()}
    for number, target in enumerate(targets, 1):
        tic = target["tic"]
        paths = inventory.get(str(tic)) or (fetch_spoc_products(tic, args.fetch / f"TIC_{tic}") if args.fetch else [])
        names = sorted(Path(path).name for path in paths)
        old = results.get(tic)
        if old and old.get("version") == VERSION and old.get("productNames") == names and old.get("maskedSignal") == target.get("mask"):
            if target.get("signal") and (old.get("periodicEventGaps") or {}).get("signal") != target["signal"]:
                old["periodicEventGaps"] = periodic_event_gaps(load_products(paths, tic)[0], target["signal"])
            print(f"{number}/{len(targets)} TIC {tic}: unchanged ({old['status']})", flush=True)
            continue
        products, errors = load_products(paths, tic)
        record = search_star(products, tic=tic, teff=target.get("teff"), rstar=target.get("rstar"),
                             mstar=target.get("mstar"), mask=target.get("mask"))
        record["maskedSignal"] = target.get("mask")
        record["periodicEventGaps"] = periodic_event_gaps(products, target.get("signal"))
        record["productErrors"] = errors
        record["productNames"] = names
        results[tic] = record
        print(f"{number}/{len(targets)} TIC {tic}: {record['status']} ({len(record['events'])} events)", flush=True)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    payload = {"schema": 1, "version": VERSION, "config": CONFIG,
               "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
               "stars": {str(k): v for k, v in sorted(results.items())}}
    args.output.write_text(json.dumps(payload, ensure_ascii=False, indent=1, allow_nan=False, default=float) + "\n",
                           encoding="utf-8")
    counts: dict[str, int] = {}
    for record in results.values():
        counts[record["status"]] = counts.get(record["status"], 0) + 1
    print("Single-transit search:", ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
