"""The measurement run stops after the star that exhausts its budget and still writes its results (2026-12-29)."""
import json
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "main"))
sys.path.insert(0, str(ROOT / "survey"))
import validation_checks as V  # noqa: E402


def test_budget_is_checked_per_star_and_partial_results_are_written(tmp_path, monkeypatch):
    stars = [{"tic": t, "hypothesis": {"period": 1.0}, "sectors": [1], "depth": 0.001} for t in range(10)]
    monkeypatch.setattr(V, "targets", lambda path: stars)
    import inventory as I
    monkeypatch.setattr(I, "inventory_batch", lambda tics: {t: [] for t in tics})
    clock = {"t": 0.0}
    def fake_measure(target, observations, work):
        clock["t"] += 60.0                      # every star takes one minute
        return {"tic": target["tic"], "status": "COMPLETE", "version": V.MEASUREMENT_VERSION}
    monkeypatch.setattr(V, "measure", fake_measure)
    monkeypatch.setattr(V.time, "monotonic", lambda: clock["t"])
    out = tmp_path / "part.json"
    args = types.SimpleNamespace(shard="0/1", previous=tmp_path / "none.json", summary=None, minutes=3.5,
                                 work=tmp_path / "work", output=out)
    assert V.run(args) == 0
    payload = json.loads(out.read_text())
    assert payload["measured"] == 4 and payload["deferred"] == 6       # stops inside the batch of 150
    assert sorted(int(k) for k in payload["checks"]) == [0, 1, 2, 3]
