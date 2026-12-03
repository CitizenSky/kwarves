"""RV feasibility is a follow-up aid; it must never add evidence for a planet."""
from pathlib import Path
import json, sys, unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import rv_feasibility as R  # noqa: E402
from rv_feasibility import (RV_FEASIBILITY_STATUSES, RV_MEASUREMENT_STATUSES, rv_feasibility_record,
                            rv_measurement_record, semi_amplitude)

DASHBOARD = Path(__file__).resolve().parents[2] / 'dashboard'


class RvFeasibilityTest(unittest.TestCase):
    def record(self, **overrides):
        values = dict(period=2.0, rp=2.5, mstar=0.7, vmag=10.0, false_positive=False)  # K about 4.1 m/s
        values.update(overrides)
        return rv_feasibility_record(**values)

    def test_earth_sun_amplitude(self):
        self.assertAlmostEqual(semi_amplitude(1.0, 1.0, 365.25), 0.0895, places=6)

    def test_colours(self):
        self.assertEqual(self.record()['status'], 'GREEN')
        self.assertEqual(self.record(vmag=13.5)['reason'], 'STAR_TOO_FAINT')
        self.assertEqual(self.record(vmag=13.5)['status'], 'ORANGE')
        self.assertEqual(self.record(period=10.0)['reason'], 'MARGINAL_AMPLITUDE')  # K about 2.4 m/s
        self.assertEqual(self.record(period=200.0, rp=1.6)['status'], 'RED')  # K about 0.6 m/s

    def test_missing_or_invalid_inputs_are_unknown(self):
        self.assertEqual(self.record(rp=0.0)['reason'], 'NO_PLANET_RADIUS')
        self.assertEqual(self.record(rp=6.0)['reason'], 'OUTSIDE_MASS_RELATION')
        self.assertIsNone(self.record(rp=6.0)['kMs'])
        self.assertEqual(self.record(mstar=None)['reason'], 'NO_STELLAR_MASS')

    def test_false_positive_has_no_amplitude(self):
        record = self.record(false_positive=True)
        self.assertEqual(record['status'], 'NOT_APPLICABLE')
        self.assertIsNone(record['kMs'])

    def test_spectrograph_visibility_from_declination(self):
        north = R.instrument_visibility(60.0)        # Cassiopeia: only from La Palma
        self.assertEqual(north["HARPS-N"]["visibility"], "GOOD")
        self.assertEqual(north["HARPS"]["visibility"], "NOT_OBSERVABLE")
        south = R.instrument_visibility(-60.0)
        self.assertEqual((south["HARPS-N"]["visibility"], south["HARPS"]["visibility"]), ("NOT_OBSERVABLE", "GOOD"))
        equator = R.instrument_visibility(0.0)
        self.assertEqual({v["visibility"] for v in equator.values()}, {"GOOD"})
        self.assertEqual(R.instrument_visibility(-31.0)["HARPS-N"]["visibility"], "POSSIBLE")   # altitude 30.2 deg
        self.assertIsNone(R.instrument_visibility(None))
        record = R.rv_feasibility_record(period=10, rp=2, mstar=0.7, vmag=10, dec=60.0)
        self.assertEqual(record["observableWith"], ["HARPS-N"])
        self.assertEqual(record["status"], R.rv_feasibility_record(period=10, rp=2, mstar=0.7, vmag=10)["status"])

    def test_never_awards_evidence_points(self):
        for record in (self.record(), self.record(vmag=13.5), self.record(rp=6.0), self.record(false_positive=True)):
            self.assertEqual(record['evidencePoints'], 0)
        measured = rv_measurement_record({'harpsMeasurementCount': 45}, {})
        self.assertEqual(measured['status'], 'MEASUREMENTS_WITHOUT_ORBIT_FIT')
        self.assertEqual(measured['evidencePoints'], 0)
        self.assertEqual(rv_measurement_record({}, {})['status'], 'NOT_MEASURED')

    @unittest.skipUnless((DASHBOARD / 'candidates-summary.json').is_file(), 'dashboard data not available')
    def test_published_candidates_carry_rv_fields_without_evidence(self):
        candidates = json.loads((DASHBOARD / 'candidates-summary.json').read_text())['candidates']
        for candidate in candidates:
            if 'rvFeasibility' not in candidate:
                continue
            self.assertIn(candidate['rvFeasibilityStatus'], RV_FEASIBILITY_STATUSES)
            self.assertIn(candidate['rvMeasurementStatus'], RV_MEASUREMENT_STATUSES)
            self.assertEqual(candidate['rvFeasibility']['evidencePoints'], 0)
            self.assertEqual(candidate['rvMeasurement']['evidencePoints'], 0)


if __name__ == '__main__':
    unittest.main()
