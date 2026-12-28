import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "dashboard"))
import build_dashboard_data as B  # noqa: E402

ROWS = [{"sector": 111, "start": "2026-11-26", "end": "2026-12-22", "arrangement": "x"},
        {"sector": 112, "start": "2026-12-22", "end": "2027-01-17", "arrangement": "y"},
        {"sector": 113, "start": "2027-01-17", "end": "2027-02-13", "arrangement": "z"}]


def test_phases_come_from_the_given_schedule():
    state = B.build_tess_state(date(2026, 12, 28), ROWS)
    assert [s["phase"] for s in state["sectors"]] == ["completed", "running", "planned"]
    assert state["currentSector"]["sector"] == 112 and state["nextSector"]["sector"] == 113


def test_no_schedule_means_no_guessed_sectors():
    state = B.build_tess_state(date(2026, 12, 28), [])
    assert state["sectors"] == [] and state["currentSector"] is None


def test_hand_kept_table_is_gone_and_tess_point_schedule_is_used():
    assert not hasattr(B, "TESS_SECTOR_SCHEDULE")
    rows = B.tess_sector_schedule()
    if rows:   # tess-point installed
        assert rows[0]["sector"] == 97 and max(r["sector"] for r in rows) >= 121
