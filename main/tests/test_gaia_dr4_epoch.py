"""Epoch astrometry: gaiasupdate reproduces the single-star fit, the residual periodogram finds orbits."""
from pathlib import Path
import logging, sys, unittest
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'special'))
try:
    import pandas as pd
    import gaiasupdate  # noqa: F401
    from gaia_dr4_astrometry import epoch_analysis
except ImportError:  # the CI quality environment has neither pandas nor gaiasupdate
    pd = None


def synthetic(orbit_mas=0.0, period=400.0, noise=0.15, seed=1):
    """Archive-format DR4 epoch astrometry: 70 field-of-view transits with 8 CCDs each over 5.4 years."""
    rng = np.random.default_rng(seed)
    t_fov = np.sort(rng.uniform(0, 5.4 * 365.25, 70))
    theta_fov = rng.uniform(0, 360, 70)
    t = np.repeat(t_fov, 8) + np.tile(np.arange(8) * 4.4 / 86400, 70)
    theta = np.deg2rad(np.repeat(theta_fov, 8))
    years = (2014.6 - 2017.5) + t / 365.25
    parallax_factor = np.sin(2 * np.pi * years + theta)
    position = (0.3 * np.sin(theta) - 0.2 * np.cos(theta) + 20 * parallax_factor
                + 5 * years * np.sin(theta) - 3 * years * np.cos(theta))
    phase = 2 * np.pi * t / period
    position += orbit_mas * (np.cos(phase) * np.sin(theta) + np.sin(phase) * np.cos(theta))
    position += rng.normal(0, noise, len(t))
    n = len(t)
    return pd.DataFrame({'source_id': 123, 'obs_time_bary_corr': np.zeros(n), 'centroid_pos_al': position,
                         'centroid_pos_error_al': np.full(n, noise), 'scan_pos_angle': np.rad2deg(theta),
                         'parallax_factor_al': parallax_factor, 'colour_factor_al': np.zeros(n),
                         'obs_time_tcb': (((2014.6 - 2010.0) * 365.25 + t) * 86400e9).astype('int64'),
                         'used_by_agis_al': True, 'agis_source_excess_noise': 0.0, 'ccd_proc_flags': 0,
                         'ipd_error_al': 0.0, 'nu_eff_used_in_astrometry': 1.5})


@unittest.skipIf(pd is None, 'pandas/gaiasupdate not installed')
class EpochAnalysisTest(unittest.TestCase):
    def setUp(self):
        logging.disable(logging.WARNING)

    def test_single_star_has_no_orbit_signal(self):
        result = epoch_analysis(synthetic(), 123)
        self.assertEqual(result['status'], 'NO_SIGNIFICANT_ORBIT_SIGNAL')
        self.assertAlmostEqual(result['unit_weight_error'], 1.0, delta=0.15)
        self.assertEqual(result['evidence_points'], 0)

    def test_photocentre_orbit_is_recovered(self):
        result = epoch_analysis(synthetic(orbit_mas=0.5), 123)
        self.assertEqual(result['status'], 'ORBIT_SIGNAL_REVIEW')
        self.assertAlmostEqual(result['best_period_days'], 400.0, delta=10.0)
        self.assertAlmostEqual(result['photocentre_amplitude_mas'], 0.5, delta=0.1)


if __name__ == '__main__':
    unittest.main()
