"""HZ Deep Search stays separate: it reads production data and never changes it."""
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SCRIPTS / "special"))
from hz_deep_search import build_targets  # noqa: E402

PRODUCTION = [SCRIPTS / "dashboard" / "candidates-summary.json",
              SCRIPTS / "dashboard" / "candidate-details" / "TIC_243277719.json",
              SCRIPTS.parent / "database" / "planet_hunter.db",
              SCRIPTS / "special" / "catalogue" / "tic_stellar_parameters.json"]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else "missing"


class HzDeepSearchSeparationTest(unittest.TestCase):
    def test_build_writes_only_its_own_folder(self):
        before = {p: digest(p) for p in PRODUCTION}
        with tempfile.TemporaryDirectory() as out:
            self.assertEqual(build_targets.main(["--out", out]), 0)
            self.assertEqual(sorted(p.name for p in Path(out).iterdir()), ["targets.json"])
            payload = json.loads((Path(out) / "targets.json").read_text())
        self.assertEqual({p: digest(p) for p in PRODUCTION}, before)
        self.assertEqual(payload["mode"], "HZ_DEEP_SEARCH")
        self.assertTrue(payload["experimental"])
        target = payload["targets"][0]
        self.assertEqual(target["tic"], 243277719)
        self.assertEqual(target["hz"]["class"], "KONSERVATIVE_HZ")
        # undetectable is stated as such, never as evidence against a planet
        self.assertTrue(all(m["rv"] == "NOT_MEASURABLE" and m["astrometry"] == "NOT_MEASURABLE" for m in target["physics"]["masses"]))

    def test_physics_matches_hand_calculation(self):
        ph = json.loads((SCRIPTS / "dashboard" / "data" / "hz-deep-search" / "targets.json").read_text())["targets"][0]["physics"]
        self.assertAlmostEqual(ph["expectedDepthPpm"], round((1.99 * 0.0091577 / 0.719) ** 2 * 1e6), delta=2)
        self.assertGreater(ph["centralDurationHours"], ph["measuredDurationHours"])  # grazing or eccentric if circular
        five = next(m for m in ph["masses"] if m["massEarth"] == 5.0)
        self.assertAlmostEqual(five["rvSemiAmplitudeMs"], 0.64, delta=0.05)


if __name__ == "__main__":
    unittest.main()


class CalibrationToolsTest(unittest.TestCase):
    def setUp(self):
        import numpy as np
        from hz_deep_search import calibration
        self.np, self.cal = np, calibration
        t = np.arange(0, 100, 0.01)
        self.s = {"time": t, "flux": np.ones_like(t), "mstar": 0.75, "rstar": 0.72, "hzPeriods": (140.0, 350.0)}

    def test_injected_transit_has_the_planet_depth(self):
        planet = {"period": 50.0, "epoch": 20.0, "durationDays": 0.3, "depth": 6e-4, "ingressFraction": 0.1}
        flux, mids = self.cal.inject(self.s, planet)
        self.assertEqual([round(m, 6) for m in mids], [20.0, 70.0])
        self.assertAlmostEqual(1 - flux.min(), 6e-4, places=8)

    def test_controls_keep_the_noise_but_remove_transits(self):
        noise = self.np.random.default_rng(0).normal(1, 1e-3, len(self.s["time"]))
        s = {**self.s, "flux": noise}
        self.assertAlmostEqual(float(self.np.std(self.cal.mirrored(s))), float(self.np.std(noise)), places=12)
        shifted = self.cal.shifted(s, self.np.random.default_rng(1))
        self.assertEqual(sorted(shifted.tolist()), sorted(noise.tolist()))

    def test_drawn_planets_stay_in_the_hz_and_size_range(self):
        rng = self.np.random.default_rng(2)
        for _ in range(50):
            p = self.cal.draw_planet(self.s, rng)
            self.assertTrue(140 <= p["period"] <= 350 and 0.5 <= p["radiusEarth"] <= 2.0 and 0 < p["durationDays"] < 1)

    def test_production_threshold_is_restored(self):
        before = dict(self.cal.sts.CONFIG)
        with self.cal.search_threshold(5.0):
            self.assertEqual(self.cal.sts.CONFIG["event_snr"], 5.0)
        self.assertEqual(self.cal.sts.CONFIG, before)


class ShiftedControlTest(unittest.TestCase):
    def test_shift_junction_becomes_a_gap(self):
        import numpy as np
        from hz_deep_search import calibration as cal
        t = np.arange(0, 20, 0.01)
        s = {"time": t, "flux": np.linspace(1.0, 1.001, len(t))}
        out = cal.shifted_star(s, np.random.default_rng(3))
        self.assertLess(len(out["time"]), len(t))
        self.assertGreaterEqual(float(np.max(np.diff(out["time"]))), cal.JUNCTION_GAP_DAYS - 0.02)
