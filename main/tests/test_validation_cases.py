"""The published HZ pre-vetting must reproduce the hand-checked cases (special/deep_validation/validation_cases.json)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CASES = json.loads((ROOT / "special/deep_validation/validation_cases.json").read_text(encoding="utf-8"))["cases"]
RESULTS = ROOT / "dashboard/data/hz-deep-search/batch-vetting.json"


def rows():
    return {r["tic"]: r for r in json.loads(RESULTS.read_text(encoding="utf-8"))["candidates"]}


def test_cases_are_well_formed():
    tics = [c["tic"] for c in CASES]
    assert len(tics) == len(set(tics))
    for c in CASES:
        assert c["expectedPrevet"] in (None, "SAUBER", "PRUEFEN", "AUFFAELLIG", "NICHT_AUFFAELLIG", "NICHT_SAUBER")
        assert c["expectedHzTier"] in (None, "S", "A", "B", "C", "D")
        assert c["reason"] and c["source"]


def test_prevetting_reproduces_hand_checked_cases():
    published = rows()
    failures = []
    for c in CASES:
        row = published.get(c["tic"])
        if c["expectedPrevet"] is None and c["expectedHzTier"] is None:
            continue
        if row is None:
            failures.append(f"TIC {c['tic']}: missing from batch-vetting.json")
            continue
        exp = c["expectedPrevet"]
        wrong = (exp == "NICHT_AUFFAELLIG" and row["status"] == "AUFFAELLIG"
                 or exp == "NICHT_SAUBER" and row["status"] == "SAUBER"
                 or exp not in (None, "NICHT_AUFFAELLIG", "NICHT_SAUBER") and row["status"] != exp)
        if wrong:
            failures.append(f"TIC {c['tic']}: pre-vetting {row['status']}, expected {exp} ({c['reason']})")
        if c["expectedHzTier"] and row.get("hzTier") != c["expectedHzTier"]:
            failures.append(f"TIC {c['tic']}: HZ tier {row.get('hzTier')}, expected {c['expectedHzTier']} ({c['reason']})")
    assert not failures, "\n".join(failures)
