#!/usr/bin/env python3
"""PLATO Input Catalogue (PIC) context for our candidates: field membership, cameras, noise, flags.

Source: LOPS2PIC2.2.0.1 (PLATO ArXiv, table pic_go.pic_target_go), the target catalogue of the first
long-pointing field LOPS2, matched through the Gaia DR3 source_id (PIC column StarName = 'Gaia DR3 <id>').
Bit masks follow the LOPS2PIC2.2.0.1 Data Definition Document (issue 1, 02.02.2026).

This is catalogue data and a forecast, not a PLATO observation: PLATO launches in 2027 and public light
curves are expected about nine months after the first observing quarter. No evidence points.
"""
from __future__ import annotations

import math
from typing import Any

PIC_RELEASE = 'LOPS2PIC2.2.0.1'
PAX_TAP = 'https://pax.esac.esa.int/tap/tap/sync'
TARGET_TABLE = 'pic_go.pic_target_go'
LOPS2_CENTRE_DEG = (95.310417, -47.886944)  # ESA: RA 06:21:14.5, Dec -47:53:13 (ICRS)
EARTH_TRANSIT_HOURS = 30.0                  # three transits of about 10 h (K-dwarf HZ)
DETECTION_SNR = 7.1

COLUMNS = ('PICname', 'StarName', 'Teff', 'Radius', 'Mass', 'distance', 'PlatoMagNCAM', 'VmagCalculated',
           'BOLnCameraObsNCAM_T', 'BOLnCameraSatNCAM_T', 'BOLrandomNSRNCAM_T', 'BOLrandomSysNSRNCAM_T',
           'PICmainSourceFlagBOL', 'tPICsourceFlagNCAM_BOL', 'tPICplanetFlag', 'NSSFlag', 'qualityFlag',
           'fgPICcPICvariabilityFlag', 'tPICscientificRanking', 'scientificPriority', 'scheduledTarget')

MAIN_SOURCE_BITS = {1: 'PRIME_SAMPLE', 2: 'PROPRIETARY_SAMPLE', 4: 'tPIC', 8: 'fgPIC', 16: 'cPIC', 32: 'scvPIC',
                    64: 'COLOR_SAMPLE'}
TPIC_BITS = {1: 'P1', 2: 'P2', 4: 'P5', 8: 'P4', 16: 'PLANET_HOST', 32: 'PRIME_SAMPLE', 64: 'PROPRIETARY_SAMPLE'}
NSS_BITS = {1: 'NSS', 2: 'WIDE_BINARY', 4: 'ECLIPSING_BINARY', 8: 'ASTROMETRIC_BINARY', 16: 'SPECTROSCOPIC_BINARY'}
QUALITY_BITS = {1: 'RUWE_GT_3_6', 2: 'EXCESS_NOISE', 4: 'IPD_MULTI_PEAK', 8: 'IPD_GOF_HARMONIC', 16: 'IPD_ODD_WINDOW',
                32: 'BLEND_BETA', 64: 'BP_RP_EXCESS', 128: 'SATURATION_CORRECTED', 256: 'FAINT_CORRECTION',
                512: 'NO_GAIA_ISSUES'}
PLANET_BITS = {1: 'CONFIRMED_TRANSIT', 2: 'CANDIDATE_TRANSIT', 4: 'CONFIRMED_RV', 8: 'CANDIDATE_RV',
               16: 'CONFIRMED_IMAGING', 32: 'CANDIDATE_IMAGING', 64: 'CONFIRMED_ASTROMETRY',
               128: 'CANDIDATE_ASTROMETRY', 256: 'CONFIRMED_TIMING', 512: 'CANDIDATE_TIMING',
               1024: 'CONFIRMED_KINEMATICS', 2048: 'CANDIDATE_KINEMATICS'}
BINARY_NSS = {'WIDE_BINARY', 'ECLIPSING_BINARY', 'ASTROMETRIC_BINARY', 'SPECTROSCOPIC_BINARY'}
PLATO_STATUSES = {'OBSERVED_IN_LOPS2', 'IN_PIC_CAMERA_GAP', 'NOT_IN_PIC'}


def number(value: Any) -> float | None:
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def decode(value: Any, bits: dict[int, str]) -> list[str]:
    flag = number(value)
    if flag is None:
        return []
    return [name for bit, name in bits.items() if int(flag) & bit]


def separation_deg(ra: float | None, dec: float | None, centre: tuple[float, float] = LOPS2_CENTRE_DEG) -> float | None:
    if ra is None or dec is None:
        return None
    a, d, a0, d0 = map(math.radians, (ra, dec, *centre))
    cosine = math.sin(d) * math.sin(d0) + math.cos(d) * math.cos(d0) * math.cos(a - a0)
    return math.degrees(math.acos(max(-1.0, min(1.0, cosine))))


def earth_transit_snr(radius_sun: float | None, nsr_ppm_sqrt_hour: float | None,
                      hours: float = EARTH_TRANSIT_HOURS) -> float | None:
    """SNR of an Earth-size transit: depth / NSR * sqrt(in-transit hours).

    The PIC NSR is the system-level value for the cameras that actually observe the star (Data Definition
    Note 7), so it is not rescaled by the camera count.
    """
    if not radius_sun or not nsr_ppm_sqrt_hour or radius_sun <= 0 or nsr_ppm_sqrt_hour <= 0:
        return None
    depth_ppm = (1.0 / (radius_sun * 109.1)) ** 2 * 1e6
    return depth_ppm / nsr_ppm_sqrt_hour * math.sqrt(hours)


def plato_record(row: dict | None, *, ra: float | None = None, dec: float | None = None) -> dict[str, Any]:
    """PLATO context of one star from its PIC row (None if the star is not a LOPS2 PIC target)."""
    base = {'release': PIC_RELEASE, 'separationFromLops2CentreDeg': round(separation_deg(ra, dec), 2)
            if separation_deg(ra, dec) is not None else None, 'evidencePoints': 0}
    if not row:
        return {**base, 'status': 'NOT_IN_PIC'}
    cameras = number(row.get('BOLnCameraObsNCAM_T'))
    nsr = number(row.get('BOLrandomSysNSRNCAM_T')) or number(row.get('BOLrandomNSRNCAM_T'))
    radius = number(row.get('Radius'))
    snr = earth_transit_snr(radius, nsr) if cameras else None
    nss = decode(row.get('NSSFlag'), NSS_BITS)
    return {**base,
            'status': 'OBSERVED_IN_LOPS2' if cameras else 'IN_PIC_CAMERA_GAP',
            'picName': row.get('PICname'), 'starName': row.get('StarName'),
            'cameras': int(cameras) if cameras is not None else None,
            'saturatedCameras': int(number(row.get('BOLnCameraSatNCAM_T')) or 0),
            'platoMag': number(row.get('PlatoMagNCAM')), 'vmag': number(row.get('VmagCalculated')),
            'nsrPpmSqrtHour': nsr,
            'earthTransitSnr': round(snr, 1) if snr is not None else None,
            'earthDetectable': bool(snr is not None and snr >= DETECTION_SNR),
            'teff': number(row.get('Teff')), 'radiusSun': radius, 'massSun': number(row.get('Mass')),
            'samples': sorted(set(decode(row.get('PICmainSourceFlagBOL'), MAIN_SOURCE_BITS))
                              | set(decode(row.get('tPICsourceFlagNCAM_BOL'), TPIC_BITS))),
            'knownPlanets': decode(row.get('tPICplanetFlag'), PLANET_BITS),
            'nss': nss, 'binaryFlag': bool(BINARY_NSS & set(nss)),
            'gaiaQuality': decode(row.get('qualityFlag'), QUALITY_BITS),
            'variable': number(row.get('fgPICcPICvariabilityFlag')) == 1,
            'scientificRanking': number(row.get('tPICscientificRanking')),
            'scheduled': row.get('scheduledTarget') or None}
