"""TESS recheck planning: footprint-based statuses, FFI-only sectors and special pointings."""
from datetime import date
from pathlib import Path
import sys, unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tess_schedule import recheck_model, special_sectors  # noqa: E402

SCHEDULE = {'sectors': [{'sector': 106, 'start': '2026-07-11', 'end': '2026-08-09'},
                        {'sector': 107, 'start': '2026-08-09', 'end': '2026-09-06'},
                        {'sector': 110, 'start': '2026-10-31', 'end': '2026-11-26'},
                        {'sector': 111, 'start': '2026-11-26', 'end': '2026-12-22'},
                        {'sector': 114, 'start': '2027-02-13', 'end': '2027-03-13'}],
            'special': [{'sector': 1751, 'mid': '2026-01-18', 'label': '3I/ATLAS campaign'}]}
TODAY = date(2026, 12, 2)


class TessScheduleTest(unittest.TestCase):
    def status(self, observed, covering):
        return recheck_model(observed, covering, SCHEDULE, TODAY)

    def test_statuses_in_order_of_urgency(self):
        self.assertEqual(self.status([], [111, 114])['recheckStatus'], 'LIVE_NOW')
        self.assertEqual(self.status([], [110, 114])['recheckStatus'], 'WAITING_DATA')  # ended 26 Nov, lag 21 d
        ffi = self.status([], [106, 114])
        self.assertEqual(ffi['recheckStatus'], 'FFI_DATA_AVAILABLE')
        self.assertEqual(ffi['ffiOnlySectors'], [106])
        self.assertEqual(ffi['nextPlannedSector'], 114)
        self.assertEqual(self.status([106], [106, 114])['recheckStatus'], 'UPCOMING')
        self.assertEqual(self.status([106], [106])['recheckStatus'], 'NO_PLANNED_RECHECK')

    def test_special_pointing_is_labelled(self):
        self.assertEqual(special_sectors([44, 1751], SCHEDULE), [{'sector': 1751, 'label': '3I/ATLAS campaign', 'mid': '2026-01-18'}])

    def test_real_schedule_when_tess_point_is_installed(self):
        try:
            from tess_schedule import build_schedule
            schedule = build_schedule()
        except ImportError:
            self.skipTest('tess-point not installed')
        sectors = {row['sector']: row for row in schedule['sectors']}
        self.assertIn(121, sectors)
        self.assertLessEqual(abs(date.fromisoformat(sectors[108]['start']).toordinal() - date(2026, 9, 7).toordinal()), 2)
        self.assertIn(1751, [row['sector'] for row in schedule['special']])


if __name__ == '__main__':
    unittest.main()
