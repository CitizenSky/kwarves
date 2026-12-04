"""Gaia DR3 and DR4 run side by side: DR4 summaries and the per-star comparison never add evidence."""
from pathlib import Path
import sys, unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'special'))
from gaia_dr4_astrometry import (DR4_COMPANION_TABLES, classify_tables, compare_releases, period_match,  # noqa: E402
                                 summarize_release)


def query(main_row=None, **tables):
    result = {'gaia_source': {'status': 'SUCCESS', 'rows': 1, 'data': [main_row or {'source_id': '42', 'ruwe': '1.0'}]}}
    for name in (*DR4_COMPANION_TABLES, 'gaia_exoplanet_candidates', 'vari_eclipsing_binary', 'vari_planetary_transit'):
        rows = tables.get(name, [])
        result[name] = {'status': 'SUCCESS', 'rows': len(rows), 'data': rows}
    return {'retrieved_at_utc': 'now', 'tables': result}


def dr4(q):
    return summarize_release(q, '42', 'DR4', DR4_COMPANION_TABLES, 'gaia_exoplanet_candidates')


class GaiaReleaseTest(unittest.TestCase):
    def test_schema_classification_reports_missing_tables(self):
        schema = classify_tables(['gaiadr4.gaia_source', 'gaiadr4.dr3_neighbourhood', 'gaiadr4.nss_two_body_orbit'])
        self.assertEqual(schema['nss_tables'], ['nss_two_body_orbit'])
        self.assertIn('gaia_exoplanet_candidates', schema['missing'])
        self.assertEqual(schema['dr3_neighbourhood'], 'dr3_neighbourhood')

    def test_dr4_status_vocabulary(self):
        self.assertEqual(dr4(query())['status'], 'NO_STRONG_CATALOGUE_INDICATOR')
        self.assertEqual(dr4(query({'source_id': '42', 'ruwe': '2.1'}))['status'], 'ASTROMETRY_NEEDS_REVIEW')
        orbit = dr4(query(nss_two_body_orbit=[{'source_id': '42', 'period': '410.0'}]))
        self.assertEqual(orbit['status'], 'NSS_SOLUTION_REPORTED')
        self.assertEqual(orbit['nss_solutions'][0]['period_days'], 410.0)
        planet = dr4(query(gaia_exoplanet_candidates=[{'source_id': '42', 'gaia_candidate_id': 'Gaia-X b'}]))
        self.assertEqual(planet['status'], 'EXOPLANET_CANDIDATE_REPORTED')

    def test_failed_table_is_incomplete_not_clean(self):
        q = query()
        q['tables']['nss_two_body_orbit'] = {'status': 'ERROR', 'data': []}
        self.assertEqual(dr4(q)['status'], 'INCOMPLETE_NSS_CHECK')

    def test_comparison_table(self):
        clean = {'status': 'NO_STRONG_CATALOGUE_INDICATOR'}
        review = {'status': 'ASTROMETRY_NEEDS_REVIEW'}
        orbit3 = {'status': 'NSS_SOLUTION_REPORTED', 'nss_solutions': [{'period_days': 400.0}]}
        orbit4 = {'status': 'NSS_SOLUTION_REPORTED', 'nss_solutions': [{'period_days': 412.0}]}
        other4 = {'status': 'NSS_SOLUTION_REPORTED', 'nss_solutions': [{'period_days': 90.0}]}
        cases = [(clean, clean, 'CONSISTENT_NO_COMPANION_INDICATOR'), (clean, orbit4, 'NEW_DR4_COMPANION_SOLUTION'),
                 (orbit3, clean, 'DR3_SOLUTION_NOT_IN_DR4'), (orbit3, orbit4, 'COMPANION_CONFIRMED_BY_BOTH'),
                 (orbit3, other4, 'SOLUTIONS_DISAGREE'), (clean, review, 'NEW_DR4_ASTROMETRIC_ANOMALY'),
                 (review, clean, 'DR3_ANOMALY_NOT_CONFIRMED'), (review, review, 'PERSISTENT_ASTROMETRIC_ANOMALY'),
                 (clean, None, 'DR4_NOT_AVAILABLE'), ({'status': 'INCOMPLETE_NSS_CHECK'}, clean, 'INCOMPLETE')]
        for dr3, dr4_summary, expected in cases:
            result = compare_releases(dr3, dr4_summary)
            self.assertEqual(result['status'], expected, (dr3, dr4_summary))
            self.assertEqual(result['evidencePoints'], 0)
        self.assertTrue(compare_releases(clean, orbit4)['reviewRequired'])
        self.assertFalse(compare_releases(clean, clean)['reviewRequired'])

    def test_gaia_eclipsing_binary_and_transit_periods(self):
        context = {'status': 'NO_STRONG_CATALOGUE_INDICATOR',
                   'context': {'eclipsing_binary': [{'period_days': 6.0}], 'gaia_transit': [{'period_days': 3.0005}]}}
        result = compare_releases({'status': 'NO_STRONG_CATALOGUE_INDICATOR'}, context, transit_period=3.0)
        self.assertTrue(result['gaiaEclipsingBinary'])
        self.assertTrue(result['reviewRequired'])
        self.assertEqual(result['eclipsingBinaryPeriodMatch']['factor'], 2.0)
        self.assertEqual(result['gaiaTransitPeriodMatch']['factor'], 1.0)
        self.assertIsNone(period_match(3.0, [3.5]))

    def test_companion_orbit_at_the_transit_period_points_to_a_binary(self):
        orbit = {'status': 'NSS_SOLUTION_REPORTED', 'nss_solutions': [{'period_days': 2.1305}]}
        result = compare_releases(None, orbit, transit_period=2.130514)
        self.assertEqual(result['companionOrbitPeriodMatch']['factor'], 1.0)
        self.assertTrue(result['reviewRequired'])
        self.assertIsNone(compare_releases(None, orbit, transit_period=1.19)['companionOrbitPeriodMatch'])


if __name__ == '__main__':
    unittest.main()
