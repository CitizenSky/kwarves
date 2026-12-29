"""Delta runs take over earlier results without ever changing the earlier run (2026-12-29)."""
import json
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "main"))
sys.path.insert(0, str(ROOT / "special"))
import reassess_v3 as R  # noqa: E402
import run_all_gaia_astrometry as G  # noqa: E402


def make_run(path, tics, complete=True):
    path.mkdir()
    for tic in tics:
        d = path / f"TIC_{tic}"; d.mkdir()
        (d / "reassessment.json").write_text(json.dumps({"TIC": tic, "status": "COMPLETE"}))
        (d / "events.csv").write_text("epoch\n1\n")
        (d / "lightcurve.csv").write_text("time,flux\n1,1\n")
    if complete:
        (path / "complete.json").write_text("{}")
    return path


def test_seed_copies_results_and_links_curves_without_touching_the_old_run(tmp_path):
    old = make_run(tmp_path / "old", [1, 2])
    new = tmp_path / "new"; new.mkdir()
    assert R.seed_from(old, new, [{"TIC": 1}, {"TIC": 2}, {"TIC": 3}]) == 2
    assert (new / "TIC_1" / "reassessment.json").read_text() == (old / "TIC_1" / "reassessment.json").read_text()
    assert os.stat(new / "TIC_1" / "reassessment.json").st_ino != os.stat(old / "TIC_1" / "reassessment.json").st_ino
    assert os.stat(new / "TIC_1" / "lightcurve.csv").st_ino == os.stat(old / "TIC_1" / "lightcurve.csv").st_ino
    # a recomputation unlinks before writing, so the old run keeps its curve
    curve = new / "TIC_1" / "lightcurve.csv"; curve.unlink(); curve.write_text("time,flux\n9,9\n")
    assert (old / "TIC_1" / "lightcurve.csv").read_text() == "time,flux\n1,1\n"
    assert not (new / "TIC_3").exists()
    assert json.loads((new / "reused_from.json").read_text())["candidates_offered"] == 2


def test_seed_refuses_an_incomplete_run(tmp_path):
    old = make_run(tmp_path / "old", [1], complete=False)
    new = tmp_path / "new"; new.mkdir()
    with pytest.raises(ValueError):
        R.seed_from(old, new, [{"TIC": 1}])


def gaia_run(path, rows, status="SUCCESS"):
    path.mkdir()
    (path / "complete.json").write_text("{}")
    (path / "targets.json").write_text(json.dumps([{"tic": t, "candidate": {"gaia_id": g}} for t, g in rows]))
    for t, g in rows:
        b = path / "batch_00000" / f"TIC_{t}"; b.mkdir(parents=True)
        (b / "gaia_queries_final.json").write_text(json.dumps({"tables": {"gaia_source": {"status": status}}}))
        (path / f"TIC_{t}").mkdir()
        (path / f"TIC_{t}" / "gaia_astrometry_review.json").write_text(json.dumps({"TIC": t, "source_id": g}))
    return path


def test_gaia_takes_over_only_unchanged_ids_with_complete_queries(tmp_path):
    old = gaia_run(tmp_path / "old", [(1, "11"), (2, "22")])
    new = tmp_path / "new"; new.mkdir()
    targets = [{"tic": 1, "candidate": {"gaia_id": "11"}}, {"tic": 2, "candidate": {"gaia_id": "99"}},
               {"tic": 3, "candidate": {"gaia_id": "33"}}]
    assert G.take_over(old, new, targets) == {1}
    assert (new / "batch_reused" / "TIC_1" / "gaia_queries_final.json").exists()
    failed = gaia_run(tmp_path / "failed", [(1, "11")], status="FAILED")
    other = tmp_path / "other"; other.mkdir()
    assert G.take_over(failed, other, targets[:1]) == set()
