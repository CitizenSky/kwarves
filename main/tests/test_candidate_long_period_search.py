"""Long periods: the BLS grid reaches the outer HZ, and the single-transit search finds lone events."""
from pathlib import Path
import importlib, sys, types, unittest
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import single_transit_search as sts  # noqa: E402


def import_masterscript():
    """masterscript_v2 imports pandas/lightkurve/astroquery at module level; the period-grid and BLS code
    under test uses none of them, so they are stubbed where not installed (e.g. the CI quality job)."""
    for name, attrs in (("pandas", ()), ("lightkurve", ("LightCurveCollection", "search_lightcurve", "search_tesscut")),
                        ("astroquery", ()), ("astroquery.mast", ("Catalogs", "Observations"))):
        try:
            importlib.import_module(name)
        except ImportError:
            module = types.ModuleType(name)
            for attr in attrs:
                setattr(module, attr, None)
            sys.modules[name] = module
    return importlib.import_module("masterscript_v2")


RNG = np.random.default_rng(7)


def light_curve(start, transits=(), depth=4e-4, duration=0.35, noise=3e-4, days=27.0, cadence=2 / 1440, variability=1e-3):
    time = np.arange(start, start + days, cadence)
    time = time[~((time > start + 13) & (time < start + 14))]  # mid-sector downlink gap
    flux = 1 + RNG.normal(0, noise, len(time)) + variability * np.sin(time / 3)
    for center in transits:
        flux -= depth * np.clip((duration / 2 - np.abs(time - center)) / 0.03, 0, 1)
    return time, flux / np.median(flux)


class LongPeriodGridTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ms = import_masterscript()

    def test_grid_reaches_outer_hz_with_fine_steps(self):
        time = np.array([0.0, 1500.0])
        long = self.ms.build_long_period_grid(time, 5200.0, 0.85)
        hz = self.ms.compute_hz(5200.0, 0.85)
        self.assertGreater(long.max(), 120.0)
        self.assertAlmostEqual(long.max(), min(self.ms.MAX_HZ_PERIOD, hz.opt_outer_d * self.ms.HZ_PERIOD_BUFFER), places=3)
        step = np.diff(long) / long[:-1]
        # at the point cap the phase error of the second transit stays below the shortest duration
        self.assertLess(step.max(), self.ms.LONG_PERIOD_DURATIONS.min() / 1500.0 * 1.05)
        self.assertLessEqual(self.ms.build_coarse_period_grid(time, 5200.0, 0.85).max(), self.ms.MAX_PERIOD)

    def test_hz_class_keeps_the_outer_optimistic_zone(self):
        hz = self.ms.compute_hz(5000.0, 0.8)
        outer = (hz.cons_outer_d + hz.opt_outer_d) / 2
        self.assertEqual(self.ms.compute_hz_class(5000.0, 0.8, outer), "OPT_HZ_AUSSEN")
        self.assertEqual(self.ms.compute_hz_class(5000.0, 0.8, hz.opt_outer_d * 1.1), "ZU_KALT")
        self.assertEqual(self.ms.normalize_hz_class("opt_hz_aussen"), "OPT_HZ_AUSSEN")
        self.assertIn("OPT_HZ_AUSSEN", self.ms.REVISIT_HZ_CLASSES)

    def test_short_baseline_has_no_long_grid(self):
        self.assertEqual(len(self.ms.build_long_period_grid(np.array([0.0, 54.0]), 4500.0, 0.7)), 0)

    def test_bls_recovers_two_transits_a_year_apart(self):
        period, first = 182.0, 1010.0
        # the masterscript searches detrended flux, so no stellar variability here
        parts = [light_curve(1000, [first], variability=0), light_curve(1000 + 2 * period - 10, [first + 2 * period], variability=0)]
        time = np.concatenate([p[0] for p in parts]); flux = np.concatenate([p[1] for p in parts])
        result, index = self.ms.run_bls_search(time, flux, 4300.0, 0.7)
        found = float(result.period[index])
        self.assertTrue(any(abs(found - period * 2 / n) < 0.5 for n in range(1, 8)), found)


class SingleTransitSearchTest(unittest.TestCase):
    STAR = dict(teff=4100.0, rstar=0.65, mstar=0.64)

    def product(self, start, sector, transits=()):
        time, flux = light_curve(start, transits)
        return sts.products_from_arrays(time, flux, sector)

    def test_single_event_gives_period_range_and_hz_weights(self):
        record = sts.search_star([self.product(1000, 1, [1010.3]), self.product(1027, 2)], tic=1, **self.STAR)
        self.assertEqual(record["status"], "SINGLE_TRANSIT")
        self.assertAlmostEqual(record["events"][0]["time"], 1010.3, delta=0.1)
        self.assertGreater(record["period"]["minAllowedDays"], 25.0)  # second sector excludes short periods
        self.assertAlmostEqual(sum(record["hz"]["zones"].values()), 1.0, places=2)
        self.assertEqual(record["evidencePoints"], 0)

    def test_two_events_give_aliases_including_the_true_period(self):
        products = [self.product(1000, 1, [1010.3]), self.product(1027, 2),
                    self.product(1365, 14, [1010.3 + 2 * 180.5]), self.product(1392, 15)]
        record = sts.search_star(products, tic=2, **self.STAR)
        self.assertEqual(record["status"], "DUO_TRANSIT")
        periods = [alias["periodDays"] for alias in record["period"]["aliases"]]
        self.assertTrue(any(abs(p - 180.5) < 0.2 for p in periods), periods)

    def test_empty_product_does_not_stop_the_search(self):
        # a sector with no usable cadences (QLP, TIC 90668946 sector 85) once crashed the period window
        empty = {**self.product(1100, 5), "time": np.array([]), "flux": np.array([]), "sap": np.array([])}
        record = sts.search_star([self.product(1000, 1, [1010.3]), self.product(1027, 2), empty], tic=4, **self.STAR)
        self.assertEqual(record["status"], "SINGLE_TRANSIT")

    def test_load_products_reports_empty_sectors(self):
        full = {**self.product(1000, 1), "cadence_seconds": 120.0}
        empty = {**full, "sector": 2, "time": np.array([])}
        original = sts.load_product
        sts.load_product = lambda path, tic: full if path == "a.fits" else empty
        try:
            products, errors = sts.load_products(["a.fits", "b.fits"], 1)
        finally:
            sts.load_product = original
        self.assertEqual([p["sector"] for p in products], [1])
        self.assertEqual(errors, [{"product": "b.fits", "error": "no usable cadences after quality filtering"}])

    def test_pure_noise_has_no_event(self):
        record = sts.search_star([self.product(1000, 1), self.product(1027, 2)], tic=3, **self.STAR)
        self.assertEqual(record["status"], "NO_EVENT")

    def test_ramp_after_a_gap_is_systematics(self):
        time, flux = light_curve(1000)
        after = (time > 1014) & (time < 1014.4)
        flux[after] -= 8e-4 * np.exp(-(time[after] - 1014) / 0.1)  # PDC ramp after the downlink gap
        record = sts.search_star([sts.products_from_arrays(time, flux, 1)], tic=4, **self.STAR)
        self.assertIn(record["status"], {"NO_EVENT", "SYSTEMATICS_ONLY"})

    def blended_product(self, sap_depth):
        time, flux = light_curve(1000, [1010.3], depth=4e-4)
        sap = light_curve(1000, [1010.3], depth=sap_depth)[1]
        product = sts.products_from_arrays(time, flux, 1, sap=sap)
        product.update(crowdsap=0.63, tessmag=4.1)
        return product

    def test_pdc_depth_must_match_the_crowding_corrected_sap_depth(self):
        # 61 Cyg A: PDC kept only about a third of the dilution-corrected SAP dip -> systematics
        record = sts.search_star([self.blended_product(9.5e-4), self.product(1027, 2)], tic=5, **self.STAR)
        self.assertEqual(record['status'], 'SYSTEMATICS_ONLY')
        self.assertIn('SAP_PDCSAP_DEPTH_MISMATCH', record['events'][0]['flags'])
        self.assertEqual(record['flags'], ['SATURATED_STAR', 'BLENDED_APERTURE'])
        # consistent dilution (SAP depth = PDC depth x CROWDSAP) keeps the event
        record = sts.search_star([self.blended_product(4e-4 * 0.63), self.product(1027, 2)], tic=6, **self.STAR)
        self.assertEqual(record['status'], 'SINGLE_TRANSIT')
        self.assertAlmostEqual(record['events'][0]['pdcToExpectedDepth'], 1.0, delta=0.3)

    def test_period_from_duration_matches_earth(self):
        self.assertAlmostEqual(sts.period_from_duration(0.5406, 1.0, 1.0), 365.25, delta=2.0)


if __name__ == "__main__":
    unittest.main()
