#!/usr/bin/env python3
"""Gaia DR4 next to Gaia DR3: catalogue summary, release comparison and epoch astrometry.

DR3 stays the reference that is already published (gaia_dr3_astrometry.py is unchanged). DR4 is a
second, separate layer:

- ``summarize_release``: catalogue indicators (RUWE, excess noise, non-single-star tables) of one
  release, with the same status vocabulary as DR3. Table and column names of DR4 are discovered from
  the archive schema (``discover_schema``) instead of being assumed.
- ``compare_releases``: one consensus status per star from the DR3 and DR4 summaries.
- ``epoch_analysis``: DR4 epoch astrometry (along-scan CCD measurements). ESA's gaiasupdate reproduces
  the DR4 single-star solution; a linear Thiele-Innes periodogram of the residuals then tests for a
  circular photocentre orbit.

Nothing here confirms a planet or adds evidence points. A K dwarf within 500 ly cannot show the
astrometric wobble of an Earth-mass planet (about 0.1 micro-arcsec); Gaia constrains stellar,
brown-dwarf and giant-planet companions.
"""
from __future__ import annotations

import math
from typing import Any, Iterable

import numpy as np

RELEASE_SCHEMAS = {'DR3': 'gaiadr3', 'DR4': 'gaiadr4'}
DR3_NSS_TABLES = ('nss_two_body_orbit', 'nss_acceleration_astro', 'nss_non_linear_spectro', 'nss_vim_fl')
# Companion solutions in DR4 (checked against the gaiadr4 schema at Gaia@AIP on 2026-12-02); only the
# tables present in the discovered schema are queried.
DR4_COMPANION_TABLES = ('nss_two_body_orbit', 'nss_acceleration_astro', 'nss_non_linear_spectro', 'nss_vim_fl',
                        'nss_multiple_orbits', 'nss_resolved_pair', 'rvs_two_body_orbit', 'rv_combined_orbital_solutions')
DR4_PLANET_TABLE = 'gaia_exoplanet_candidates'
DR4_CONTEXT_TABLES = ('nss_masses', 'vari_eclipsing_binary', 'vari_planetary_transit', 'vari_rotation_modulation')
RUWE_LIMIT = 1.4
EXCESS_NOISE_SIGNIFICANCE_LIMIT = 2.0
PERIOD_MATCH_FRACTION = 0.1          # two solutions describe the same companion if periods agree within 10 %
PERIODOGRAM_FAP_LIMIT = 1e-3
CLEAN = {'NO_STRONG_CATALOGUE_INDICATOR'}
SOLUTION = {'NSS_SOLUTION_REPORTED', 'EXOPLANET_CANDIDATE_REPORTED'}
ANOMALY = {'ASTROMETRY_NEEDS_REVIEW', 'EXCESS_NOISE_WITHOUT_NSS_SOLUTION'}
COMPARISON_STATUSES = {
    'CONSISTENT_NO_COMPANION_INDICATOR', 'COMPANION_CONFIRMED_BY_BOTH', 'SOLUTIONS_DISAGREE',
    'NEW_DR4_COMPANION_SOLUTION', 'DR3_SOLUTION_NOT_IN_DR4', 'NEW_DR4_ASTROMETRIC_ANOMALY',
    'DR3_ANOMALY_NOT_CONFIRMED', 'PERSISTENT_ASTROMETRIC_ANOMALY', 'DR4_NOT_AVAILABLE', 'INCOMPLETE'}
REVIEW_COMPARISONS = {'SOLUTIONS_DISAGREE', 'NEW_DR4_COMPANION_SOLUTION', 'DR3_SOLUTION_NOT_IN_DR4',
                      'NEW_DR4_ASTROMETRIC_ANOMALY', 'PERSISTENT_ASTROMETRIC_ANOMALY'}
COMPANION_COMPARISONS = {'COMPANION_CONFIRMED_BY_BOTH', 'NEW_DR4_COMPANION_SOLUTION', 'SOLUTIONS_DISAGREE',
                         'DR3_SOLUTION_NOT_IN_DR4'}


def number(row: dict, key: str) -> float | None:
    try:
        value = float(row.get(key, ''))
        return value if math.isfinite(value) else None
    except (TypeError, ValueError):
        return None


# ---------------------------------------------------------------- schema discovery

def classify_tables(table_names: Iterable[str]) -> dict[str, Any]:
    """Pick the DR4 tables we need from a schema listing; missing tables are reported, not assumed."""
    names = sorted({name.split('.')[-1] for name in table_names})
    return {'tables': names, 'main': 'gaia_source' if 'gaia_source' in names else None,
            'nss_tables': [n for n in DR4_COMPANION_TABLES if n in names],
            'planet_table': DR4_PLANET_TABLE if DR4_PLANET_TABLE in names else None,
            'context_tables': [n for n in DR4_CONTEXT_TABLES if n in names],
            'missing': [n for n in (*DR4_COMPANION_TABLES, DR4_PLANET_TABLE, *DR4_CONTEXT_TABLES, 'dr3_neighbourhood')
                        if n not in names],
            'dr3_neighbourhood': 'dr3_neighbourhood' if 'dr3_neighbourhood' in names else None}


# ---------------------------------------------------------------- catalogue summary

def _context(tables: dict) -> dict[str, Any]:
    """Gaia variability and mass context: eclipsing binary, Gaia's own transit, rotation, companion mass."""
    def rows(name):
        table = tables.get(name, {})
        return table.get('data', []) if table.get('status') == 'SUCCESS' else None
    eb, transit, rotation, masses = (rows('vari_eclipsing_binary'), rows('vari_planetary_transit'),
                                     rows('vari_rotation_modulation'), rows('nss_masses'))
    out: dict[str, Any] = {}
    if eb is not None:
        out['eclipsing_binary'] = [{'period_days': (1 / number(r, 'frequency')) if number(r, 'frequency') else None,
                                    'primary_depth': number(r, 'derived_primary_ecl_depth'),
                                    'secondary_depth': number(r, 'derived_secondary_ecl_depth'),
                                    'global_ranking': number(r, 'global_ranking')} for r in eb]
    if transit is not None:
        out['gaia_transit'] = [{'period_days': number(r, 'transit_period'), 'depth': number(r, 'transit_depth'),
                                'duration_hours': number(r, 'transit_duration'), 'epoch': number(r, 'transit_reference_time'),
                                'n_in_transit': number(r, 'num_in_transit')} for r in transit]
    if rotation is not None:
        out['rotation_period_days'] = [number(r, 'best_rotation_period') for r in rotation]
    if masses is not None:
        out['companion_masses'] = [{'m1_solar': number(r, 'm1'), 'm2_solar': number(r, 'm2'),
                                    'm2_lower_solar': number(r, 'm2_lower'), 'm2_upper_solar': number(r, 'm2_upper'),
                                    'exoplanet_probability': number(r, 'exoplanet_candidate_hrd_proba')} for r in masses]
    return out


def summarize_release(query_result: dict, source_id: str, release: str, nss_tables: Iterable[str],
                      planet_table: str | None = None) -> dict[str, Any]:
    """Catalogue indicators of one release; same status vocabulary as gaia_dr3_astrometry.summarize."""
    nss_tables = tuple(nss_tables)
    tables = query_result['tables']
    main = tables.get('gaia_source', {})
    if main.get('status') != 'SUCCESS' or len(main.get('data', [])) != 1:
        raise ValueError(f'Exactly one successful Gaia {release} main-source row is required')
    row = main['data'][0]
    if str(row.get('source_id')) != str(source_id):
        raise ValueError('Gaia source identity mismatch')
    checked = nss_tables + ((planet_table,) if planet_table else ())
    counts = {name: (tables[name]['rows'] if tables.get(name, {}).get('status') == 'SUCCESS' else None) for name in checked}
    complete = bool(nss_tables) and all(value is not None for value in counts.values())
    solutions = [dict(table=name, solution_type=r.get('nss_solution_type') or r.get('solution_type'),
                      period_days=number(r, 'period') or number(r, 'period1'),
                      period_error_days=number(r, 'period_error'), eccentricity=number(r, 'eccentricity'),
                      significance=number(r, 'significance'), goodness_of_fit=number(r, 'goodness_of_fit') or number(r, 'gof'),
                      planet_candidate=False)
                 for name in nss_tables for r in tables.get(name, {}).get('data', [])]
    planets = [dict(table=planet_table, solution_type=r.get('solution_type'), candidate_id=r.get('gaia_candidate_id'),
                    confirmed_id=r.get('gaia_confirmed_id'), known_system=r.get('known_system'), origin=r.get('origin'),
                    comments=r.get('comments'), planet_candidate=True)
               for r in (tables.get(planet_table, {}).get('data', []) if planet_table else [])]
    ruwe = number(row, 'ruwe')
    noise = number(row, 'astrometric_excess_noise')
    significance = number(row, 'astrometric_excess_noise_sig')
    if not complete:
        status = 'INCOMPLETE_NSS_CHECK'
    elif planets:
        status = 'EXOPLANET_CANDIDATE_REPORTED'
    elif solutions:
        status = 'NSS_SOLUTION_REPORTED'
    elif ruwe is not None and ruwe > RUWE_LIMIT:
        status = 'ASTROMETRY_NEEDS_REVIEW'
    elif noise is not None and noise > 0 and significance is not None and significance > EXCESS_NOISE_SIGNIFICANCE_LIMIT:
        status = 'EXCESS_NOISE_WITHOUT_NSS_SOLUTION'
    else:
        status = 'NO_STRONG_CATALOGUE_INDICATOR'
    return dict(release=release, status=status, source_id=str(source_id), ruwe=ruwe,
                astrometric_excess_noise_mas=noise, astrometric_excess_noise_significance=significance,
                nss_query_complete=complete, nss_rows=counts, nss_solutions=solutions, planet_candidates=planets,
                context=_context(tables),
                non_single_star=number(row, 'non_single_star'),
                ipd_frac_multi_peak=number(row, 'ipd_frac_multi_peak'),
                visibility_periods_used=number(row, 'visibility_periods_used'),
                parallax_mas=number(row, 'parallax'), parallax_error_mas=number(row, 'parallax_error'),
                pmra_masyr=number(row, 'pmra'), pmdec_masyr=number(row, 'pmdec'),
                reference_epoch=number(row, 'ref_epoch'),
                retrieved_at_utc=query_result.get('retrieved_at_utc'),
                evidence_points=0)


# ---------------------------------------------------------------- release comparison

def _category(summary: dict | None) -> str:
    status = (summary or {}).get('status')
    if status in CLEAN:
        return 'CLEAN'
    if status in SOLUTION:
        return 'SOLUTION'
    if status in ANOMALY:
        return 'ANOMALY'
    return 'UNKNOWN'


def _periods(summary: dict) -> list[float]:
    return [s['period_days'] for s in summary.get('nss_solutions') or [] if s.get('period_days')]


def period_match(period: float | None, others: Iterable[float | None], tolerance: float = 0.01) -> dict | None:
    """Match of a transit period to another period, also at factor 2 (an eclipsing binary often shows
    up at twice or half the transit period)."""
    if not period:
        return None
    for other in others:
        if not other:
            continue
        for factor in (1.0, 2.0, 0.5):
            if abs(other - factor * period) <= tolerance * factor * period:
                return {'period_days': other, 'factor': factor}
    return None


def compare_releases(dr3: dict | None, dr4: dict | None, transit_period: float | None = None) -> dict[str, Any]:
    """One consensus per star. DR4 weighs more (5.5 instead of 3 years), but no release silently wins."""
    a, b = _category(dr3), _category(dr4)
    notes: list[str] = []
    if dr4 is None or (dr4 or {}).get('status') in {None, 'DR4_NOT_AVAILABLE', 'GAIA_SOURCE_UNRESOLVED'}:
        status = 'DR4_NOT_AVAILABLE'
    elif a == 'UNKNOWN' or b == 'UNKNOWN':
        status = 'INCOMPLETE'
    elif a == 'CLEAN' and b == 'CLEAN':
        status = 'CONSISTENT_NO_COMPANION_INDICATOR'
    elif a == 'SOLUTION' and b == 'SOLUTION':
        matches = [(p3, p4) for p3 in _periods(dr3) for p4 in _periods(dr4)
                   if abs(p3 - p4) <= PERIOD_MATCH_FRACTION * max(p3, p4)]
        status = 'COMPANION_CONFIRMED_BY_BOTH' if matches or not (_periods(dr3) and _periods(dr4)) else 'SOLUTIONS_DISAGREE'
        if matches:
            notes.append(f'period DR3 {matches[0][0]:.2f} d / DR4 {matches[0][1]:.2f} d')
    elif b == 'SOLUTION':
        status = 'NEW_DR4_COMPANION_SOLUTION'
    elif a == 'SOLUTION':
        status = 'DR3_SOLUTION_NOT_IN_DR4'
    elif a == 'CLEAN' and b == 'ANOMALY':
        status = 'NEW_DR4_ASTROMETRIC_ANOMALY'
    elif a == 'ANOMALY' and b == 'CLEAN':
        status = 'DR3_ANOMALY_NOT_CONFIRMED'
    else:
        status = 'PERSISTENT_ASTROMETRIC_ANOMALY'
    context = (dr4 or {}).get('context') or {}
    eclipsing = context.get('eclipsing_binary') or []
    gaia_transits = context.get('gaia_transit') or []
    eb_match = period_match(transit_period, [e.get('period_days') for e in eclipsing])
    transit_match = period_match(transit_period, [t.get('period_days') for t in gaia_transits])
    # a Gaia companion orbit at the transit period (or twice/half of it) points to a binary star
    orbit_match = period_match(transit_period, _periods(dr4 or {}))
    return {'status': status, 'dr3Status': (dr3 or {}).get('status'), 'dr4Status': (dr4 or {}).get('status'),
            'reviewRequired': status in REVIEW_COMPARISONS or bool(eclipsing) or bool(orbit_match),
            'companionOrbitPeriodMatch': orbit_match,
            'companionIndicated': status in COMPANION_COMPARISONS,
            'dr4PlanetCandidate': (dr4 or {}).get('status') == 'EXOPLANET_CANDIDATE_REPORTED',
            'gaiaEclipsingBinary': bool(eclipsing), 'eclipsingBinaryPeriodMatch': eb_match,
            'gaiaTransitDetected': bool(gaia_transits), 'gaiaTransitPeriodMatch': transit_match,
            'notes': notes, 'evidencePoints': 0}


# ---------------------------------------------------------------- epoch astrometry

def _design(epoch_df, source_id: int):
    """Design parameters of the 5-parameter single-star model from archive-format epoch data."""
    from gaiasupdate.epoch_astrometry import GaiaSourceEpochAstrometryArchive
    ea = GaiaSourceEpochAstrometryArchive.from_dataframe(epoch_df, source_id)
    params = ea.get_design_parameters(filter_on_used_by_agis=True, model='5p_single_source')
    return params


def thiele_innes_periodogram(time_years: np.ndarray, sin_theta: np.ndarray, cos_theta: np.ndarray,
                             base: np.ndarray, residual: np.ndarray, sigma: np.ndarray,
                             periods_days: np.ndarray) -> dict[str, Any]:
    """Delta chi^2 of a circular photocentre orbit (4 linear Thiele-Innes terms) over a period grid.

    The single-star design ``base`` is refitted together with the orbit, so the orbit cannot absorb
    parallax or proper motion. Along-scan displacement: (A X + F Y) sin(theta) + (B X + G Y) cos(theta).
    """
    w = 1 / sigma
    base_w = base * w[:, None]
    y = residual * w
    coef0, *_ = np.linalg.lstsq(base_w, y, rcond=None)
    chi0 = float(np.sum((y - base_w @ coef0) ** 2))
    delta = np.empty(len(periods_days))
    amplitude = np.empty(len(periods_days))
    for i, period in enumerate(periods_days):
        phase = 2 * np.pi * time_years * 365.25 / period
        x, s = np.cos(phase), np.sin(phase)
        orbit = np.column_stack((x * sin_theta, s * sin_theta, x * cos_theta, s * cos_theta))
        matrix = np.column_stack((base_w, orbit * w[:, None]))
        coef, *_ = np.linalg.lstsq(matrix, y, rcond=None)
        delta[i] = chi0 - float(np.sum((y - matrix @ coef) ** 2))
        a_, f_, b_, g_ = coef[-4:]
        amplitude[i] = math.sqrt(max((a_ ** 2 + b_ ** 2 + f_ ** 2 + g_ ** 2) / 2, 0.0))
    best = int(np.argmax(delta))
    dof = max(len(residual) - base.shape[1], 1)
    # chi^2 with 4 degrees of freedom per trial, Bonferroni over independent frequencies
    span = (time_years.max() - time_years.min()) * 365.25
    trials = max(1.0, span * (1 / periods_days.min() - 1 / periods_days.max()))
    p_single = math.exp(-delta[best] / 2) * (1 + delta[best] / 2)
    fap = min(1.0, p_single * trials)
    return {'best_period_days': float(periods_days[best]), 'delta_chi2': float(delta[best]),
            'false_alarm_probability': float(fap), 'photocentre_amplitude_mas': float(amplitude[best]),
            'chi2_single_star': chi0, 'reduced_chi2_single_star': chi0 / dof, 'n_trials': float(trials)}


def epoch_analysis(epoch_df, source_id: int, periods_days: np.ndarray | None = None) -> dict[str, Any]:
    """Reproduce the DR4 single-star solution and search the residuals for a photocentre orbit."""
    from gaiasupdate.epoch_astrometry import GaiaEpochAstrometryArchive
    solution = GaiaEpochAstrometryArchive.supdate(epoch_df.copy(), int(source_id))
    params = _design(epoch_df.copy(), int(source_id))
    columns = list(params['normal_matrix_column_names'])
    base = np.asarray(params['design_matrix_coefficients'], float)
    y = np.asarray(params['dependent_variable'], float)
    sigma = np.asarray(params['dependent_variable_error'], float)
    excess = float(solution.get('excess_noise') or 0.0)
    sigma = np.sqrt(sigma ** 2 + excess ** 2)
    times = params['timestamps']
    t_years = np.asarray(times[times.columns[-1]], float)
    sin_col = next(i for i, c in enumerate(columns) if 'sin' in c.lower())
    cos_col = next(i for i, c in enumerate(columns) if 'cos' in c.lower())
    span_days = (t_years.max() - t_years.min()) * 365.25
    if periods_days is None:
        periods_days = 1 / np.linspace(1 / max(span_days, 60.0), 1 / 10.0, 4000)
    periodogram = thiele_innes_periodogram(t_years, base[:, sin_col], base[:, cos_col], base, y, sigma, np.sort(periods_days))
    n = int(solution.get('n_measurements') or len(y))
    residuals = np.asarray(solution.get('residuals', []), float)
    variance = np.asarray(solution.get('measurement_variance', []), float)
    uwe = float(np.sqrt(np.sum(residuals ** 2 / variance) / max(n - int(solution.get('n_parameters') or 6), 1))) \
        if len(residuals) and len(variance) == len(residuals) else None
    status = 'ORBIT_SIGNAL_REVIEW' if periodogram['false_alarm_probability'] < PERIODOGRAM_FAP_LIMIT else 'NO_SIGNIFICANT_ORBIT_SIGNAL'
    return {'status': status, 'n_measurements': n, 'n_outliers': int(solution.get('n_outliers') or 0),
            'excess_noise_mas': excess, 'excess_noise_significance': float(solution.get('significance') or 0.0),
            'unit_weight_error': uwe, 'time_span_days': float(span_days), **periodogram,
            'model': 'gaiasupdate 6p_constrained_colour + circular Thiele-Innes periodogram', 'evidence_points': 0}
