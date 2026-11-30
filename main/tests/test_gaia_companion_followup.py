import copy
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'special'))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from gaia_companion_followup import mass_assessment, rv_assessment, period_comparison
from merge_candidate_analyses import integrate, analysis_sources_fingerprint


class GaiaCompanionFollowupTest(unittest.TestCase):
    def test_small_lower_bound_without_upper_bound_is_not_planet_mass(self):
        for upper in ['', '.68']:
            result, _ = mass_assessment([{'m2_lower': '.0044', 'm2_upper': upper}], ['Orbital'], '123')
            self.assertEqual(result, 'MASS_RANGE_DOES_NOT_ISOLATE_PLANET')

    def test_sb1_type_is_not_automatically_stellar_but_sb2_is_double_lined(self):
        self.assertEqual(mass_assessment([], ['SB1'], '123')[0], 'COMPANION_MASS_NOT_PUBLISHED')
        self.assertEqual(mass_assessment([{'m2_upper': '.001'}], ['SB2', 'OrbitalTargetedSearch'], '123')[0], 'DOUBLE_LINED_STELLAR_BINARY')

    def test_model_ranges_quality_flags_and_known_invalid_orbits(self):
        self.assertEqual(mass_assessment([{'m2_lower': '.1'}], ['SB1'], '123')[0], 'STELLAR_MASS_SCALE_IN_CATALOGUE_MODEL')
        self.assertEqual(mass_assessment([{'m2_lower': '.001', 'm2_upper': '.01'}], ['Orbital'], '123')[0], 'BELOW_13_MJUP_IN_CATALOGUE_MODEL')
        for row in [{'m2_lower': '.1', 'flag': 'A'}, {'m2_lower': '.1', 'm2_upper': '.01'}, {'m2_lower': '.1', 'fluxratio_upper': '-.001'}, {'m2': '.09', 'm2_lower': '.1'}]:
            self.assertEqual(mass_assessment([row], ['Orbital'], '123')[0], 'MASS_MODEL_QUALITY_REVIEW')
        self.assertEqual(mass_assessment([], ['Orbital'], '4698424845771339520')[0], 'KNOWN_DR3_ORBIT_FALSE_POSITIVE')

    def test_rv_scatter_requires_exact_gaia_alias_identity_and_distinct_exposures(self):
        review = {'status': 'MEASUREMENTS_AVAILABLE', 'matched_stars': [{'main_id_simbad': 'HD  40503'}]}
        identities = {'status': 'SUCCESS', 'rows': [{'gaia_identifier': 'Gaia DR3 123', 'main_id': 'HD 40503', 'ids': 'HIP 99|HD 40503'}]}
        rows = [{'main_id_simbad': 'HD  40503', 'raw_dpid': str(i), 'drs_bjd': str(2450000+i), 'drs_ccf_rvc': str(v), 'drs_mask': 'K5', 'drs_version_number': '3.5'} for i, v in enumerate([8., 8.03])]
        result = rv_assessment('123', review, [*rows, rows[0]], identities)
        self.assertEqual(result['valid_rv_count'], 2)
        self.assertAlmostEqual(result['rv_peak_to_peak_kms'], .03)
        self.assertFalse(result['orbit_fit_performed'])
        self.assertIsNone(rv_assessment('123', review, rows[:1], identities)['rv_peak_to_peak_kms'])
        self.assertNotIn('rv_peak_to_peak_kms', rv_assessment('124', review, rows, identities))
        altered = copy.deepcopy(rows); altered.append({**rows[0], 'drs_ccf_rvc': '9'})
        self.assertEqual(rv_assessment('123', review, altered, identities)['identity_status'], 'DUPLICATE_REDUCTION_REVIEW')

    def test_similar_periods_do_not_establish_same_signal(self):
        result = period_comparison(10, [{'period_days': 20, 'solution_type': 'SB1'}])[0]
        self.assertEqual(result['coarse_period_relation'], 'DOUBLE')
        self.assertFalse(result['association_established'])

    def test_joint_review_is_invalidated_by_parent_or_ephemeris_changes(self):
        candidate = {'id': 1, 'TIC': 123, 'gaia_id': '123', 'best_period': 10.}
        base = {'status': 'NEEDS_MORE_DATA', 'status_color': 'PURPLE', 'extended_class': 'SPC_WEAK_DATA', 'evidence_score': 57, 'decision_reason': '', 'next_step': ''}
        prior = json.loads(integrate(base, candidate, {})['analysis_sources_json'])['sources']
        data = {'input_gaia_id': '123', 'period': 10., 'parent_sources_fingerprint': analysis_sources_fingerprint(prior), 'summary': {'status': 'COMPANION_MASS_NOT_PUBLISHED', 'new_planet_confirmed': False}}
        record = {'data': data, 'path': 'report.json', 'timestamp': '2026-11-29T22:00:00'}
        def result(c=candidate):
            return json.loads(integrate(base, c, {'gaia_companion': record})['analysis_sources_json'])['sources']['gaia_companion']
        self.assertEqual(result()['status'], 'CURRENT')
        self.assertEqual(result()['effect'], 'SUPPLEMENTARY_ONLY')
        self.assertEqual(result({**candidate, 'best_period': 11.})['status'], 'STALE')
        data['parent_sources_fingerprint'] = 'changed'
        self.assertIn('PARENT_ANALYSES_CHANGED', result()['flags'])


if __name__ == '__main__':
    unittest.main()
