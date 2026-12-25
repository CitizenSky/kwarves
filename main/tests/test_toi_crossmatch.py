"""Own measured transits of single-transit TOIs (special/catalogue/toi_crossmatch.py)."""
from pathlib import Path
import json, sys, unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "special/catalogue"))
import toi_crossmatch as X  # noqa: E402


class OwnTransits(unittest.TestCase):
    def test_counts_measured_dips_from_the_deep_check(self):
        self.assertEqual(X.own_transits(123664207), (3, 0))      # TOI-2493.01: three transits, none missing
        self.assertEqual(X.own_transits(5966772), (1, 2))        # TOI-6698.01: one dip, two epochs without
        self.assertEqual(X.own_transits(1), (None, None))        # no deep check

    def test_published_single_transit_tois_carry_the_counts(self):
        data = json.load(open(ROOT / "dashboard/data/toi-crossmatch.json"))
        singles = {t: m for t, m in data.items() if m["relation"] == "SAME_SINGLE"}
        self.assertTrue(singles)
        for tic, m in singles.items():
            self.assertEqual((m["ownDips"], m["epochsWithoutDip"]), X.own_transits(int(tic)))


if __name__ == "__main__":
    unittest.main()
