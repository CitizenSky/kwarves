import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import evidence_changes as E  # noqa: E402


def summary(rows):
    return {"candidates": rows}


def test_changed_added_removed_and_order(tmp_path):
    before = summary([{"tic": 1, "evidenceScore": 19.2, "rank": 7}, {"tic": 2, "evidenceScore": 50.0, "rank": 1},
                      {"tic": 3, "evidenceScore": 10.0}, {"tic": 4, "evidenceScore": 30.0, "matrixColor": "YELLOW"}])
    after = summary([{"tic": 1, "evidenceScore": 16.2, "rank": 9}, {"tic": 2, "evidenceScore": 50.04, "rank": 1},
                     {"tic": 4, "evidenceScore": 30.0, "matrixColor": "GREEN"}, {"tic": 5, "evidenceScore": 40.0}])
    r = E.compare(before, after, "2026-12-28_1152")
    assert [c["tic"] for c in r["changed"]] == [1, 4]            # 2: below 0.1, unchanged colour
    assert r["changed"][0] == {**r["changed"][0], "before": 19.2, "after": 16.2, "delta": -3.0, "rankBefore": 7, "rankAfter": 9}
    assert r["changed"][1]["colorBefore"] == "YELLOW" and r["changed"][1]["colorAfter"] == "GREEN"
    assert [a["tic"] for a in r["added"]] == [5] and [x["tic"] for x in r["removed"]] == [3]
    assert r["counts"] == {"changed": 2, "up": 0, "down": 1, "added": 1, "removed": 1}


def test_history_keeps_newest_first_and_replaces_same_stage(tmp_path):
    out = tmp_path / "evidence-changes.js"
    for stage in ("a", "b", "a"):
        stages = [s for s in E.load_history(out) if s["stage"] != stage]
        E.write(out, [E.compare(summary([]), summary([]), stage), *stages][:20])
    assert [s["stage"] for s in E.load_history(out)] == ["a", "b"]
    assert out.read_text().startswith("window.ASTRO_EVIDENCE_CHANGES = ")
