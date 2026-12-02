"""Earth similarity ranks candidates for display; it must never add evidence for a planet."""
from pathlib import Path
import json, sys, unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from earth_similarity import (EARTH_SIMILARITY_STATUSES, earth_similarity_record, equilibrium_temperature, esi,
                              hz_zone, insolation)

DASHBOARD = Path(__file__).resolve().parents[2] / 'dashboard'


class EarthSimilarityTest(unittest.TestCase):
    def record(self, **overrides):
        # K dwarf, 0.65 R_sun, 0.64 M_sun: S about 0.83 at 104 d (conservative HZ)
        values = dict(period=104.08, rp=1.2, teff=4112.0, rstar=0.67, mstar=0.64, visible_transits=2,
                      false_positive=False)
        values.update(overrides)
        return earth_similarity_record(**values)

    def test_earth_around_the_sun(self):
        s = insolation(5772.0, 1.0, 1.0, 365.25)
        self.assertAlmostEqual(s, 1.0, places=6)
        self.assertAlmostEqual(esi(1.0, s), 1.0, places=6)
        self.assertAlmostEqual(equilibrium_temperature(1.0), 254.8, places=1)
        self.assertEqual(hz_zone(5772.0, 1.0), 'KONSERVATIVE_HZ')

    def test_classes(self):
        self.assertEqual(self.record()['status'], 'EARTH_LIKE_CONSERVATIVE')
        self.assertEqual(self.record(period=75.0)['status'], 'EARTH_LIKE_OPTIMISTIC')
        self.assertEqual(self.record(period=250.0)['status'], 'EARTH_LIKE_OPTIMISTIC')
        self.assertEqual(self.record(period=5.0)['reason'], 'TOO_HOT')
        self.assertEqual(self.record(period=400.0)['reason'], 'TOO_COLD')
        self.assertEqual(self.record(rp=2.5)['reason'], 'TOO_LARGE')
        self.assertEqual(self.record(rp=0.5)['reason'], 'TOO_SMALL')

    def test_missing_values_stay_unknown(self):
        self.assertEqual(self.record(rp=0.0)['reason'], 'NO_PLANET_RADIUS')
        self.assertEqual(self.record(mstar=None)['reason'], 'NO_STELLAR_MASS')
        self.assertIsNone(self.record(mstar=None)['insolationEarth'])
        self.assertEqual(self.record(teff=None)['reason'], 'NO_STELLAR_PARAMETERS')

    def test_single_transit_leaves_period_unconstrained(self):
        self.assertTrue(self.record()['periodConstrained'])
        self.assertFalse(self.record(visible_transits=1)['periodConstrained'])
        self.assertFalse(self.record(visible_transits=None)['periodConstrained'])

    def test_never_awards_evidence_points(self):
        for record in (self.record(), self.record(rp=3.0), self.record(false_positive=True)):
            self.assertEqual(record['evidencePoints'], 0)
        self.assertEqual(self.record(false_positive=True)['status'], 'NOT_APPLICABLE')

    @unittest.skipUnless((DASHBOARD / 'candidates-summary.json').is_file(), 'dashboard data not available')
    def test_published_candidates(self):
        candidates = json.loads((DASHBOARD / 'candidates-summary.json').read_text())['candidates']
        for candidate in candidates:
            if 'earthSimilarity' not in candidate:
                continue
            self.assertIn(candidate['earthSimilarityStatus'], EARTH_SIMILARITY_STATUSES)
            self.assertEqual(candidate['earthSimilarity']['evidencePoints'], 0)


if __name__ == '__main__':
    unittest.main()
