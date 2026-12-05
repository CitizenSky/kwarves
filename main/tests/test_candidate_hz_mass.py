import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import habitable_zone as hzmod  # noqa: E402
import refresh_hz_classes  # noqa: E402
from earth_similarity import hz_zone, insolation  # noqa: E402
from stellar_mass import estimated_mass, hz_mass, tic_mass  # noqa: E402

TIC = 404393507  # dashboard target with TIC mass 0.68 M_sun


class TicMassTest(unittest.TestCase):
    def test_tic_mass_is_used_before_the_estimate(self):
        self.assertAlmostEqual(tic_mass(TIC), 0.68)
        self.assertEqual(hz_mass(4500.0, 0.7, tic=TIC), (0.68, "TIC"))
        self.assertEqual(hz_mass(4500.0, 0.7, mass=0.6, tic=TIC), (0.6, "TIC"))
        self.assertEqual(hz_mass(4500.0, 0.7, tic=1), (estimated_mass(4500.0, 0.7), "ESTIMATE"))
        self.assertEqual(hz_mass(4500.0, 0.7, mass=0, tic=None)[1], "ESTIMATE")

    def test_period_classes_agree_with_insolation_zones(self):
        # matrix (periods) and Earth similarity (insolation) give the same zone with the same mass
        for teff, radius, mass in ((4200.0, 0.65, 0.66), (5000.0, 0.8, 0.82), (5250.0, 0.88, 0.9)):
            edges = hzmod.hz_periods(teff, radius, mass=mass)
            for period in (5.0, edges["opt_inner_d"] * 1.01, edges["cons_inner_d"] * 1.05,
                           edges["cons_outer_d"] * 1.03, edges["opt_outer_d"] * 1.2):
                self.assertEqual(hzmod.hz_class(teff, radius, period, mass=mass),
                                 hz_zone(teff, insolation(teff, radius, mass, period)))

    def test_hz_class_handles_missing_values(self):
        self.assertEqual(hzmod.hz_class(None, 0.7, 50.0), "UNKNOWN")
        self.assertEqual(hzmod.hz_class(4500.0, 0.7, None), "UNKNOWN")
        self.assertEqual(hzmod.hz_class(4500.0, 0.7, 0), "UNKNOWN")


class HzBorderlineTest(unittest.TestCase):
    def test_insolation_within_15_percent_of_an_edge_is_a_borderline_case(self):
        teff = 4400.0
        inner = hzmod.hz_edge(teff, "RECENT_VENUS")
        near_hot = hzmod.hz_borderline(teff, inner * 1.10)
        self.assertEqual(near_hot["hzZoneRange"], ["ZU_HEISS", "OPT_HZ_INNEN"])
        self.assertTrue(near_hot["hzBorderline"] and near_hot["hzPossible"])
        far_hot = hzmod.hz_borderline(teff, inner * 1.30)
        self.assertFalse(far_hot["hzBorderline"] or far_hot["hzPossible"])
        middle = hzmod.hz_borderline(teff, (hzmod.hz_edge(teff, "RUNAWAY_GREENHOUSE") + hzmod.hz_edge(teff, "MAXIMUM_GREENHOUSE")) / 2)
        self.assertFalse(middle["hzBorderline"])
        self.assertTrue(middle["hzPossible"])
        self.assertFalse(hzmod.hz_borderline(teff, None)["hzPossible"])

    def test_insolation_for_period_matches_earth_similarity(self):
        s = hzmod.insolation_for_period(4600.0, 0.72, 80.0, mass=0.7)
        self.assertAlmostEqual(s, insolation(4600.0, 0.72, 0.7, 80.0), places=10)


class Kopparapu2014Test(unittest.TestCase):
    def test_edges_match_kopparapu_2014_table_1(self):
        # Sun-like star: S_eff equals S0 of Table 1 (1 Earth mass)
        self.assertEqual([round(hzmod.hz_edge(5780.0, e), 3) for e in hzmod.KOPPARAPU],
                         [1.776, 1.107, 0.356, 0.320])
        # K dwarf: inner conservative edge of Kopparapu 2014, not 2013 (1.0385 + ...)
        self.assertAlmostEqual(hzmod.hz_edge(4500.0, "RUNAWAY_GREENHOUSE"), 0.9746, places=4)

    def test_semi_major_axis_and_insolation_from_individual_star(self):
        a = hzmod.semi_major_axis_au(365.25, 1.0)
        self.assertAlmostEqual(a, 1.0)
        s = hzmod.insolation_for_period(5772.0, 1.0, 365.25, mass=1.0)
        self.assertAlmostEqual(s, 1.0)
        # same period, lighter star: smaller orbit (Kepler III)
        self.assertLess(hzmod.semi_major_axis_au(100.0, 0.6), hzmod.semi_major_axis_au(100.0, 0.8))

    def test_no_flat_period_limit(self):
        # 100 d is HZ around a cool K dwarf but too hot around a warm K dwarf
        self.assertEqual(hzmod.hz_class(3950.0, 0.58, 100.0, mass=0.6), "KONSERVATIVE_HZ")
        self.assertEqual(hzmod.hz_class(5100.0, 0.80, 100.0, mass=0.82), "ZU_HEISS")


class HzAssessmentTest(unittest.TestCase):
    ERR = {"teff_err": 120.0, "rad_err": 0.03, "mass_err": 0.06, "lumclass": "DWARF"}

    def test_record_has_distance_luminosity_edges_and_priority(self):
        edges = hzmod.hz_periods(4200.0, 0.65, mass=0.66)
        period = (edges["cons_inner_d"] + edges["cons_outer_d"]) / 2
        rec = hzmod.hz_assessment(4200.0, 0.65, period, mass=0.66, errors=self.ERR, sectors=20)
        self.assertEqual(rec["class"], "KONSERVATIVE_HZ")
        self.assertTrue(rec["classCertain"])
        self.assertEqual(rec["parameterStatus"], "SICHER")
        self.assertAlmostEqual(rec["semiMajorAxisAu"], hzmod.semi_major_axis_au(period, 0.66), places=4)
        self.assertLess(rec["consInnerAu"], rec["semiMajorAxisAu"])
        self.assertLess(rec["semiMajorAxisAu"], rec["consOuterAu"])
        self.assertEqual(rec["priority"], {"score": 100.0, "lateK": True, "sectors": 20,
                                           "expectedTransits": round(20 * 27.4 / period, 1)})

    def test_priority_prefers_late_k_with_more_sectors(self):
        def score(teff, radius, mass, sectors):
            e = hzmod.hz_periods(teff, radius, mass=mass)
            p = (e["cons_inner_d"] + e["cons_outer_d"]) / 2
            return hzmod.hz_assessment(teff, radius, p, mass=mass, errors=self.ERR, sectors=sectors)["priority"]["score"]
        self.assertGreater(score(4200.0, 0.65, 0.66, 4), score(5000.0, 0.8, 0.82, 4))
        self.assertGreater(score(4200.0, 0.65, 0.66, 12), score(4200.0, 0.65, 0.66, 2))

    def test_no_priority_outside_filter_classes(self):
        e = hzmod.hz_periods(4200.0, 0.65, mass=0.66)
        for period in (5.0, e["opt_outer_d"] * 0.99):
            rec = hzmod.hz_assessment(4200.0, 0.65, period, mass=0.66, errors=self.ERR, sectors=20)
            self.assertIn(rec["class"], ("ZU_HEISS", "OPT_HZ_AUSSEN"))
            self.assertIsNone(rec["priority"])

    def test_class_range_near_an_edge_is_flagged_uncertain(self):
        e = hzmod.hz_periods(4200.0, 0.65, mass=0.66)
        rec = hzmod.hz_assessment(4200.0, 0.65, e["cons_inner_d"] * 1.01, mass=0.66, errors=self.ERR)
        self.assertEqual(rec["classRange"], ["OPT_HZ_INNEN", "KONSERVATIVE_HZ"])
        self.assertIn("HZ_KLASSE_UNSICHER", rec["parameterFlags"])

    def test_missing_and_uncertain_parameters_are_flagged(self):
        self.assertEqual(hzmod.hz_assessment(None, 0.7, 50.0)["parameterFlags"], ["TEFF_FEHLT"])
        self.assertEqual(hzmod.hz_assessment(None, 0.7, 50.0)["parameterStatus"], "FEHLEND")
        rec = hzmod.hz_assessment(4200.0, 0.65, 80.0, tic=1, errors={})
        self.assertIn("MASSE_GESCHAETZT", rec["parameterFlags"])
        self.assertIn("STERNFEHLER_UNBEKANNT", rec["parameterFlags"])
        self.assertEqual(rec["parameterStatus"], "FEHLEND")
        rec = hzmod.hz_assessment(4200.0, 0.65, 80.0, mass=0.66,
                                  errors={"teff_err": 300.0, "rad_err": 0.2, "mass_err": None, "lumclass": "DWARF"})
        self.assertTrue({"TEFF_UNSICHER", "RADIUS_UNSICHER", "MASSE_FEHLER_FEHLT"} <= set(rec["parameterFlags"]))
        rec = hzmod.hz_assessment(2400.0, 0.2, 10.0, mass=0.1, errors=self.ERR)
        self.assertIn("TEFF_AUSSERHALB_KOPPARAPU", rec["parameterFlags"])

    def test_filter_classes_exclude_outer_edge_and_too_hot(self):
        self.assertEqual(hzmod.HZ_FILTER_CLASSES, ("KONSERVATIVE_HZ", "OPT_HZ_INNEN"))


class RefreshHzClassesTest(unittest.TestCase):
    def test_refresh_writes_only_hz_columns_with_tic_mass(self):
        edges = hzmod.hz_periods(4600.0, 0.72, tic=TIC)
        period = (edges["opt_inner_d"] + edges["cons_inner_d"]) / 2
        with tempfile.TemporaryDirectory() as directory:
            db = Path(directory) / "test.db"
            with sqlite3.connect(db) as conn:
                conn.execute("CREATE TABLE candidates_v2 (id INTEGER, TIC INTEGER, teff REAL, stellar_radius REAL, "
                             "best_period REAL, hz_status TEXT, hz_class TEXT, notes TEXT, hz_opt_inner_d REAL, "
                             "hz_cons_inner_d REAL, hz_cons_outer_d REAL, hz_opt_outer_d REAL)")
                conn.executemany("INSERT INTO candidates_v2 VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", [
                    (1, TIC, 4600.0, 0.72, period, "ZU_HEISS", "ZU_HEISS", "keep", None, 1.0, None, None),
                    (2, 5, None, 0.7, 30.0, "KONSERVATIVE_HZ", "KONSERVATIVE_HZ", "keep", None, None, None, None),
                ])
            self.assertEqual(refresh_hz_classes.main(["--db", str(db), "--dry-run"]), 0)
            with sqlite3.connect(db) as conn:
                self.assertEqual(conn.execute("SELECT hz_class FROM candidates_v2 WHERE id=1").fetchone()[0], "ZU_HEISS")
            self.assertEqual(refresh_hz_classes.main(["--db", str(db)]), 0)
            with sqlite3.connect(db) as conn:
                rows = conn.execute("SELECT id, hz_status, hz_class, notes FROM candidates_v2 ORDER BY id").fetchall()
            with sqlite3.connect(db) as conn:
                stored = conn.execute("SELECT hz_opt_inner_d, hz_cons_inner_d, hz_cons_outer_d, hz_opt_outer_d "
                                      "FROM candidates_v2 WHERE id=1").fetchone()
        self.assertEqual(rows, [(1, "OPT_HZ_INNEN", "OPT_HZ_INNEN", "keep"),
                                (2, "KONSERVATIVE_HZ", "KONSERVATIVE_HZ", "keep")])
        self.assertEqual(stored, tuple(round(edges[k], 3) for k in refresh_hz_classes.EDGE_COLUMNS))


if __name__ == "__main__":
    unittest.main()
