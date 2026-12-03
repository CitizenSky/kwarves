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


class RefreshHzClassesTest(unittest.TestCase):
    def test_refresh_writes_only_hz_columns_with_tic_mass(self):
        edges = hzmod.hz_periods(4600.0, 0.72, tic=TIC)
        period = (edges["opt_inner_d"] + edges["cons_inner_d"]) / 2
        with tempfile.TemporaryDirectory() as directory:
            db = Path(directory) / "test.db"
            with sqlite3.connect(db) as conn:
                conn.execute("CREATE TABLE candidates_v2 (id INTEGER, TIC INTEGER, teff REAL, stellar_radius REAL, "
                             "best_period REAL, hz_status TEXT, hz_class TEXT, notes TEXT)")
                conn.executemany("INSERT INTO candidates_v2 VALUES (?,?,?,?,?,?,?,?)", [
                    (1, TIC, 4600.0, 0.72, period, "ZU_HEISS", "ZU_HEISS", "keep"),
                    (2, 5, None, 0.7, 30.0, "KONSERVATIVE_HZ", "KONSERVATIVE_HZ", "keep"),
                ])
            self.assertEqual(refresh_hz_classes.main(["--db", str(db), "--dry-run"]), 0)
            with sqlite3.connect(db) as conn:
                self.assertEqual(conn.execute("SELECT hz_class FROM candidates_v2 WHERE id=1").fetchone()[0], "ZU_HEISS")
            self.assertEqual(refresh_hz_classes.main(["--db", str(db)]), 0)
            with sqlite3.connect(db) as conn:
                rows = conn.execute("SELECT id, hz_status, hz_class, notes FROM candidates_v2 ORDER BY id").fetchall()
        self.assertEqual(rows, [(1, "OPT_HZ_INNEN", "OPT_HZ_INNEN", "keep"),
                                (2, "KONSERVATIVE_HZ", "KONSERVATIVE_HZ", "keep")])


if __name__ == "__main__":
    unittest.main()
