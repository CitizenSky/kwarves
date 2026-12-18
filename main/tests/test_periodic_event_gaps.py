"""Events of a periodic signal near data gaps (single_transit_search.periodic_event_gaps, 2026-12-18)."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import single_transit_search as S  # noqa: E402


def product(start, end, gaps=(), sector=1):
    t = np.arange(start, end, 200 / 86400)
    for a, b in gaps:
        t = t[(t < a) | (t > b)]
    return {"time": t, "sector": sector}


class PeriodicEventGaps(unittest.TestCase):
    signal = {"period": 10.0, "epoch": 5.0, "duration": 0.3}

    def test_counts_covered_events_and_those_near_a_gap(self):
        # events at 5, 15, 25; a 5-hour gap starts 0.2 d after the event at 15
        r = S.periodic_event_gaps([product(0, 30, gaps=[(15.2, 15.42)])], self.signal)
        self.assertEqual(r["coveredEvents"], 3)
        self.assertEqual(r["nearGapEvents"], 1)
        self.assertEqual([e["nearGap"] for e in r["events"]], [False, True, False])

    def test_event_inside_a_gap_is_not_covered(self):
        r = S.periodic_event_gaps([product(0, 30, gaps=[(14.8, 15.2)])], self.signal)
        self.assertEqual(r["coveredEvents"], 2)

    def test_without_signal_or_data(self):
        self.assertIsNone(S.periodic_event_gaps([product(0, 30)], None))
        self.assertIsNone(S.periodic_event_gaps([], self.signal))


if __name__ == "__main__":
    unittest.main()
