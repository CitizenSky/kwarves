"""Regression checks for stale inputs encountered during a full reassessment."""

import csv
import os
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace
import numpy as np
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_candidate_matrix as matrix
import check_new_tess_sectors as inventory
import run_level5_green_purple_batch as level5
import vet_green_candidate_plots as green_review


class ReassessmentSourcesTest(unittest.TestCase):
    def test_legacy_array_adapter_preserves_negative_transits(self):
        from masterscript_v2 import prepare_arrays_with_aux
        t=np.arange(1000,dtype=float);f=np.ones(1000);f[200:220]=.98;f[900]=1.3
        x,y,_,_=prepare_arrays_with_aux(t,f)
        self.assertEqual(sum((x>=200)&(x<220)),20)
        self.assertLess(float(y[(x>=200)&(x<220)].mean()),.99)
        self.assertNotIn(900,x)

    def test_odd_even_points_keep_ingress_and_egress_in_the_same_epoch(self):
        candidate = SimpleNamespace(period=2., t0=0., duration=.2)
        times, fluxes = [], []
        for epoch in range(6):
            depth = .03 if epoch % 2 else .01
            for offset in [-.5, -.3, -.08, -.04, 0., .04, .08, .3, .5]:
                times.append(epoch * 2 + offset)
                fluxes.append(1. - depth if abs(offset) < .1 else 1.)
        result = level5.analyze_odd_even(candidate, np.array(times), np.array(fluxes), [])
        self.assertAlmostEqual(result['odd_even_ratio_points'], 3.)
        self.assertEqual(result['odd_n_points'], 15)
        self.assertEqual(result['even_n_points'], 15)
        # Moving the epoch by a whole period swaps parity and inverts the ratio.
        candidate.t0 = 2.
        swapped = level5.analyze_odd_even(candidate, np.array(times), np.array(fluxes), [])
        self.assertAlmostEqual(swapped['odd_even_ratio_points'], 1/3)

    def test_green_review_uses_newest_rank_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            old = root / "single" / "01_TIC_123" / "TIC_123_odd_even_level5.json"
            fresh = root / "single" / "99_TIC_123" / old.name
            for path, stamp in ((old, 100), (fresh, 200)):
                path.parent.mkdir(parents=True)
                path.write_text("{}")
                os.utime(path, (stamp, stamp))
            with patch.object(green_review, "LEVEL5_ROOT", root):
                self.assertEqual(green_review.first_glob("**/TIC_123_odd_even_level5.json"), fresh)
            green_review.level5_file_index.cache_clear()

    def test_plot_overview_omits_empty_gaps_and_keeps_weak_observed_events(self):
        candidate = SimpleNamespace(duration=0.05)
        events = [{"expected_time": value, "visible": False} for value in range(200)]
        original = list(events)
        selected = level5.select_plot_events(candidate, np.array([0., 100., 199.]), events)
        self.assertEqual([event["expected_time"] for event in selected], [0, 100, 199])
        selected = level5.select_plot_events(candidate, np.arange(200.), events)
        self.assertEqual(len(selected), 60)
        self.assertEqual(selected[0]["expected_time"], 0)
        self.assertEqual(selected[-1]["expected_time"], 199)
        self.assertEqual(events, original)

    def test_failed_new_signal_search_cannot_reuse_old_metrics_for_green_status(self):
        metrics = {
            "n_transits": 10, "n_sectors": 3, "odd_even_result": "OK",
            "secondary_eclipse": "NO", "transit_shape": "U_SHAPE",
            "sap_pdcsap_match": "OK", "depth_stability": "STABLE",
            "data_gap_risk": "LOW", "sector_edge_risk": "LOW",
            "planet_radius_re": 1.5, "snr": 30,
        }
        self.assertEqual(matrix.decide(metrics, {"score": 100})[:2], ("SPC", "GREEN"))
        metrics["reassessment_no_signal"] = True
        result = matrix.decide(metrics, {"score": 100})
        self.assertEqual(result[:2], ("SPC_ART", "YELLOW"))
        self.assertEqual(result[2], "SPC_ART")
        self.assertIn("ohne Signal", result[-1])

    def test_level5_discards_missing_flux_instead_of_aborting_target(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "curve.csv"
            path.write_text("time,flux\n3,1.01\n2,\n1,0.99\n")
            time, flux = level5.load_lightcurve(path)
            self.assertEqual(time.tolist(), [1.0, 3.0])
            self.assertEqual(flux.tolist(), [0.99, 1.01])

    def test_latest_summary_replaces_old_recheck_without_retaining_old_metrics(self):
        with tempfile.TemporaryDirectory() as directory:
            fresh = Path(directory) / "green_purple_A_level5_summary.csv"
            old = Path(directory) / "level5_recheck_summary.csv"
            for path, row in (
                (fresh, {"tic": 123, "status": "HOLD_RECHECK", "robust_transits": 2}),
                (old, {"tic": 123, "status": "PASS_LEVEL5_LOCAL", "odd_even_ratio": 1}),
            ):
                with path.open("w", newline="") as handle:
                    writer = csv.DictWriter(handle, fieldnames=list(row))
                    writer.writeheader()
                    writer.writerow(row)
            os.utime(old, (100, 100))
            os.utime(fresh, (200, 200))
            with patch.object(matrix, "LEVEL5_SUMMARIES", [fresh, old]):
                result = matrix.load_level5_rows()[123]
            self.assertEqual(result["status"], "HOLD_RECHECK")
            self.assertEqual(result["robust_transits"], "2")
            self.assertNotIn("odd_even_ratio", result)

    def test_empty_archive_response_preserves_sectors_and_detects_next_addition(self):
        with sqlite3.connect(":memory:") as connection:
            inventory.ensure_table(connection)
            inventory.save_inventory(connection, 123, "SPC", {14, 15}, mark=False)
            changed, _ = inventory.save_inventory(connection, 123, "SPC", set(), mark=False)
            self.assertFalse(changed)
            self.assertEqual(connection.execute(
                "SELECT sectors_text FROM tess_sector_inventory WHERE TIC=123"
            ).fetchone()[0], "14,15")
            changed, added = inventory.save_inventory(connection, 123, "SPC", {16}, mark=False)
            self.assertTrue(changed)
            self.assertEqual(added, "16")
            self.assertEqual(connection.execute(
                "SELECT sectors_text FROM tess_sector_inventory WHERE TIC=123"
            ).fetchone()[0], "14,15,16")


if __name__ == "__main__":
    unittest.main()
