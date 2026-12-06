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
