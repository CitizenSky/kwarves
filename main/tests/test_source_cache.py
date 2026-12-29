"""load_sources with the per-run index gives exactly the same result as reading every file (2026-12-29)."""
import importlib
import json
import os
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def write(path, data, mtime):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data))
    os.utime(path, (mtime, mtime))


def build(root):
    gaia = root / "reports" / "gaia_all_candidates"
    for run, tics, mtime in (("r1", (1, 2, 3), 1000), ("r2", (2, 3), 2000), ("r3", (3,), 2000)):  # r3 ties with r2
        for tic in tics:
            write(gaia / run / f"TIC_{tic}" / "gaia_astrometry_review.json", {"TIC": tic, "run": run}, mtime)
        (gaia / run / "complete.json").write_text("{}")
    write(gaia / "open" / "TIC_9" / "gaia_astrometry_review.json", {"TIC": 9}, 3000)   # not complete: ignored
    v3 = root / "reports" / "reassessment_v3" / "a"
    write(v3 / "TIC_1" / "reassessment.json", {"TIC": 1, "x": 1}, 1500)
    (v3 / "published.json").write_text("{}")


def load(root, off, cache_dir, monkeypatch):
    monkeypatch.setenv("KWARVES_SOURCE_CACHE_OFF", "1" if off else "0")
    monkeypatch.setenv("KWARVES_SOURCE_CACHE", str(cache_dir))
    import merge_candidate_analyses as M
    M = importlib.reload(M)
    return M.load_sources(sqlite3.connect(":memory:"), root)


def test_cached_and_plain_load_are_identical_including_ties(tmp_path, monkeypatch):
    root = tmp_path / "root"; build(root)
    plain = load(root, True, tmp_path / "cache", monkeypatch)
    first = load(root, False, tmp_path / "cache", monkeypatch)      # builds the index
    second = load(root, False, tmp_path / "cache", monkeypatch)     # reads the index
    assert plain == first == second
    assert 9 not in plain and plain[1]["native_v3"]["data"] == {"TIC": 1, "x": 1}
    assert len(list((tmp_path / "cache").glob("*.json.gz"))) == 4


def test_a_changed_run_is_indexed_again(tmp_path, monkeypatch):
    root = tmp_path / "root"; build(root)
    load(root, False, tmp_path / "cache", monkeypatch)
    run = root / "reports" / "gaia_all_candidates" / "r2"
    write(run / "TIC_5" / "gaia_astrometry_review.json", {"TIC": 5, "run": "r2"}, 2500)
    (run / "complete.json").write_text('{"again": 1}')
    assert load(root, False, tmp_path / "cache", monkeypatch) == load(root, True, tmp_path / "cache", monkeypatch)


def test_module_defaults_after_the_tests(monkeypatch):
    monkeypatch.delenv("KWARVES_SOURCE_CACHE_OFF", raising=False)
    import merge_candidate_analyses as M
    M = importlib.reload(M)
    assert M.SOURCE_CACHE_OFF is False
