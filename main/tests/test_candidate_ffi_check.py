"""FFI transit check: confirms, finds drifted ephemerides, contradicts only when the data exclude the dip."""
from pathlib import Path
import sys, unittest
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ffi_lightcurves import transit_check  # noqa: E402

RNG = np.random.default_rng(3)
PERIOD, EPOCH, DURATION, DEPTH = 3.7, 1000.0, 0.12, 2e-3


def product(true_epoch=EPOCH, depth=DEPTH, noise=6e-4):
    time = np.arange(4100.0, 4127.0, 200 / 86400)
    flux = 1 + RNG.normal(0, noise, len(time))
    phase = (time - true_epoch + PERIOD / 2) % PERIOD - PERIOD / 2
    flux[np.abs(phase) < DURATION / 2] -= depth
    return {'time': time, 'flux': flux, 'sap': flux.copy(), 'sector': 104, 'provider': 'QLP'}


class FfiCheckTest(unittest.TestCase):
    def test_transit_at_the_predicted_times_confirms(self):
        result = transit_check([product()], PERIOD, EPOCH, DURATION, DEPTH)
        self.assertEqual(result['verdict'], 'CONFIRMS')
        self.assertAlmostEqual(result['depthRatio'], 1.0, delta=0.2)
        self.assertEqual(result['evidencePoints'], 0)

    def test_drifted_ephemeris_is_found_by_the_timing_search(self):
        result = transit_check([product(true_epoch=EPOCH + 0.3)], PERIOD, EPOCH, DURATION, DEPTH)
        self.assertEqual(result['verdict'], 'CONFIRMS_SHIFTED')
        self.assertAlmostEqual(result['timingSearch']['shiftDays'], 0.3, delta=0.05)

    def test_one_missing_epoch_is_not_a_contradiction(self):
        long_period = 20.0  # only one predicted transit falls into the sector
        flat = product(depth=0.0)
        result = transit_check([flat], long_period, 4110.0, DURATION, DEPTH)
        self.assertEqual(result['verdict'], 'INCONCLUSIVE')
        self.assertIn('NOT_SEEN_AT_PREDICTED_TIME', result['flags'])

    def test_flat_data_contradict_a_deep_transit(self):
        result = transit_check([product(depth=0.0)], PERIOD, EPOCH, DURATION, DEPTH)
        self.assertEqual(result['verdict'], 'CONTRADICTS')

    def test_much_shallower_dip_is_not_a_confirmation(self):
        result = transit_check([product(depth=DEPTH / 5)], PERIOD, EPOCH, DURATION, DEPTH)
        self.assertEqual(result['verdict'], 'INCONCLUSIVE')

    def test_without_products(self):
        self.assertEqual(transit_check([], PERIOD, EPOCH, DURATION, DEPTH)['verdict'], 'NO_FFI_PRODUCT')


if __name__ == '__main__':
    unittest.main()
