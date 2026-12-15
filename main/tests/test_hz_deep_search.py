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


class PixelCentroidReviewTest(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, str(SCRIPTS / "special" / "hz_deep_search"))
        import pixel_centroid_review as pcr
        self.pcr = pcr

    def test_psf_is_normalised_and_centred(self):
        import numpy as np
        img = self.pcr.psf((21, 21), 10.3, 9.6, 0.9)
        self.assertAlmostEqual(float(img.sum()), 1.0, places=4)
        yy, xx = np.indices(img.shape)
        self.assertAlmostEqual(float((img * xx).sum()), 10.3, places=2)
        self.assertAlmostEqual(float((img * yy).sum()), 9.6, places=2)

    def test_box_fit_recovers_depth_on_curved_baseline(self):
        import numpy as np
        t = np.linspace(-1, 1, 400)
        inside = np.abs(t) <= 0.15
        series = 1 + 0.002 * t - 0.001 * t * t - 8e-4 * inside
        self.assertAlmostEqual(float(self.pcr.box_fit(t, series[:, None], inside)[0]), 8e-4, places=6)

    def test_gap_or_pointing_overrides_a_large_aperture_dip(self):
        res = {"flags": ["ADJACENT_TO_GAP"], "apertures": {"r2.5": {"snr": 9.0}}, "pixelVerdict": "ON_TARGET_COMPATIBLE"}
        self.assertEqual(self.pcr.final_verdict(res)["verdict"], "SYSTEMATIC_SUSPECT")
        res = {"flags": [], "apertures": {"r2.5": {"snr": 1.2}}, "pixelVerdict": "ON_TARGET_COMPATIBLE"}
        self.assertEqual(self.pcr.final_verdict(res)["verdict"], "NOT_DETECTED_IN_FFI")
        res = {"flags": [], "apertures": {"r2.5": {"snr": 6.0}}, "pixelVerdict": "ON_TARGET_COMPATIBLE"}
        self.assertEqual(self.pcr.final_verdict(res)["verdict"], "ON_TARGET_COMPATIBLE")

    def test_published_result_covers_the_check_list(self):
        payload = json.loads((SCRIPTS / "dashboard" / "data" / "hz-deep-search" / "pixel_centroid_review.json").read_text())
        self.assertTrue(payload["experimental"])
        self.assertEqual(sorted(s["tic"] for s in payload["stars"]), sorted(self.pcr.CHECKLIST))
        for star in payload["stars"]:
            main = next(e for e in star["events"] if e.get("main"))
            self.assertIn(main["verdict"], self.pcr.STAR_ORDER)


class ProductionGapRuleTest(unittest.TestCase):
    """The HZ review and the recount scripts use the production gap test (single_transit_search.near_gap)."""

    def setUp(self):
        sys.path.insert(0, str(SCRIPTS / "special" / "hz_deep_search"))
        sys.path.insert(0, str(SCRIPTS / "main"))
        import gap_recount as gr
        import single_transit_review as st
        from single_transit_search import near_gap
        self.gr, self.st, self.near_gap = gr, st, near_gap

    def test_review_uses_the_production_function(self):
        self.assertIs(self.st.near_gap, self.near_gap)

    def test_momentum_dump_gap_next_to_event(self):
        import numpy as np
        t = np.arange(0, 10, 1 / 144)
        t = t[(t < 5.0) | (t > 5.2)]                         # 4.8-h gap
        self.assertTrue(self.near_gap(t, 4.75, 0.4))
        self.assertTrue(self.near_gap(t, 5.5, 0.4))
        self.assertFalse(self.near_gap(t, 3.0, 0.4))

    def test_gap_table_rule_matches_production_on_light_curves(self):
        import numpy as np
        rng = np.random.default_rng(3)
        for _ in range(200):
            t = np.arange(0, 20, 1 / 144)
            cuts = []
            for _ in range(rng.integers(0, 4)):
                a = rng.uniform(1, 19)
                cuts.append((a, a + rng.uniform(0.02, 0.4)))
            for a, b in cuts:
                t = t[(t < a) | (t > b)]
            idx = np.where(np.diff(t) > 1 / 24)[0]
            table = [[t[0] - 1, t[0]]] + [[t[i], t[i + 1]] for i in idx] + [[t[-1], t[-1] + 1]]
            mid, dur = rng.uniform(1, 19), rng.uniform(0.1, 0.5)
            # the two may differ only within one cadence of the 0.1-d limit
            prod, table_rule = self.near_gap(t, mid, dur), self.gr.touches_gap(table, mid, dur)
            if prod != table_rule:
                reach = 2 * dur + 0.1
                lengths = [min(b, mid + reach) - max(a, mid - reach) for a, b in table]
                self.assertLess(min(abs(x - 0.1) for x in lengths), 2 / 144)

class CoincidenceCheckTest(unittest.TestCase):
    """Simultaneous dips in other stars: grouping, statistics and verdict levels."""

    def setUp(self):
        sys.path.insert(0, str(SCRIPTS / "special" / "hz_deep_search"))
        sys.path.insert(0, str(SCRIPTS / "main"))
        import coincidence_check as cc
        self.cc = cc

    def test_catalogue_groups_need_two_stars(self):
        stars = [{"tic": 1, "events": [{"time": 100.0, "snrRed": 8, "flags": []}, {"time": 100.1, "snrRed": 5, "flags": []}]},
                 {"tic": 2, "events": [{"time": 100.2, "snrRed": 6, "flags": []}, {"time": 150.0, "snrRed": 6, "flags": []}]}]
        groups = self.cc.catalogue_groups(stars, 0.3)
        self.assertEqual(len(groups), 1)
        self.assertEqual(groups[0]["stars"], 2)

    def test_epoch_stats_and_p_value(self):
        stats = self.cc.epoch_stats([0.1, 3.5, 6.0, 12.0, -1.0])
        self.assertEqual((stats["n"], stats["dipped"], stats["strong"]), (5, 3, 2))
        self.assertAlmostEqual(self.cc.p_value(2, [0] * 59), 1 / 60, places=4)
        self.assertAlmostEqual(self.cc.p_value(0, [0] * 59), 1.0)

    def test_verdict_levels(self):
        v = self.cc.verdict
        self.assertEqual(v(3, 0.01, 9000.0), "COMMON_MODE")
        self.assertEqual(v(3, 0.2, 9000.0), "SHARED_SEVERAL")
        self.assertEqual(v(1, 0.02, 30.0), "SHARED_NEIGHBOUR")
        self.assertEqual(v(1, 0.02, None), "SHARED_ONE")
        self.assertEqual(v(0, 1.0, None), "STAR_ONLY")

    def test_separation(self):
        self.assertAlmostEqual(self.cc.separation_arcsec((10.0, 0.0), (10.0, 1.0)), 3600.0, places=3)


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


class KpcdTest(unittest.TestCase):
    def test_recovers_three_weak_transits_with_gaps_and_rejects_noise(self):
        import numpy as np
        from hz_deep_search import kpcd
        rng = np.random.default_rng(5)
        # four 27-day "sectors" spread over two years, 2-min cadence, 1000 ppm white noise
        t = np.concatenate([np.arange(s, s + 27, 2 / 1440) for s in (0, 200, 400, 600)])
        f = rng.normal(1, 1e-3, len(t))
        period, epoch, rstar, mstar = 200.0, 10.0, 0.72, 0.75
        duration = float(kpcd.durations_for(period, rstar, mstar)[0])
        for k in range(4):
            inside = np.abs(t - (epoch + k * period)) < duration / 2
            f[inside] -= 600e-6  # each transit alone has SNR ~ 4.6: below any single-event threshold
        found = kpcd.search(t, f, rstar, mstar, (140.0, 350.0))
        best = found["best"][0]
        self.assertAlmostEqual(best["period"], period, delta=1.0)
        self.assertGreater(best["statistic"], 7)
        null = kpcd.search(t, rng.normal(1, 1e-3, len(t)), rstar, mstar, (140.0, 350.0))
        self.assertLess(null["statistic"], best["statistic"] - 3)


class SingleTransitReviewTest(unittest.TestCase):
    def setUp(self):
        import numpy as np
        from hz_deep_search import kpcd, single_transit_review as str_
        self.np, self.kpcd, self.str = np, kpcd, str_

    def synthetic(self, depth=900e-6, period=300.0, rstar=0.72, mstar=0.75, mid=40.0):
        np = self.np
        rng = np.random.default_rng(7)
        t = np.concatenate([np.arange(s, s + 26, 2 / 1440) for s in (0, 30, 400, 430)])
        f = rng.normal(1, 3e-4, len(t))
        duration = float(self.kpcd.durations_for(period, rstar, mstar)[0])
        f[np.abs(t - mid) < duration / 2] -= depth
        return self.kpcd.LightCurve(t, f), duration

    def test_hz_durations_cover_inner_to_outer_edge(self):
        d = self.str.hz_durations(0.72, 0.75, 120.0, 330.0)
        self.assertEqual(len(d), self.str.PARAMS["duration_grid"])
        self.assertTrue(all(a < b for a, b in zip(d, d[1:])))
        self.assertGreater(d[-1] * 24, 8)  # HZ transits of K dwarfs last many hours

    def test_single_event_found_and_period_is_a_distribution(self):
        lc, duration = self.synthetic()
        events = self.str.find_events(lc, self.str.hz_durations(0.72, 0.75, 120.0, 330.0))
        clean = [e for e in events if not e["flags"]]
        self.assertTrue(clean and abs(clean[0]["time"] - 40.0) < duration)
        self.assertGreater(clean[0]["snrRed"], 10)
        p = self.str.period_distribution(clean[0], lc, 0.72, 0.75, None, self.np.random.default_rng(1))
        self.assertEqual(p["status"], "DISTRIBUTION")
        self.assertLess(p["p16"], p["p50"])
        self.assertLess(p["p50"], p["p84"])
        self.assertLess(p["p16"], 300.0 * 1.5)  # the true period lies within a broad, honest range
        self.assertGreater(p["p84"], 300.0 * 0.5)

    def test_clustered_dips_are_flagged(self):
        np = self.np
        lc, duration = self.synthetic()
        f = lc.f.copy()
        for mid in (44.0, 47.0):
            f[np.abs(lc.t - mid) < duration / 2] -= 900e-6
        lc2 = self.kpcd.LightCurve(lc.t, f)
        events = self.str.find_events(lc2, self.str.hz_durations(0.72, 0.75, 120.0, 330.0))
        self.assertTrue(any("CLUSTERED" in e["flags"] for e in events))

    def test_consistent_pair(self):
        a = {"durationDays": 0.4, "depthPpm": 500, "depthErrorPpm": 60}
        self.assertTrue(self.str.consistent_pair([a, {**a, "depthPpm": 560}]))
        self.assertFalse(self.str.consistent_pair([a, {**a, "depthPpm": 900}]))
