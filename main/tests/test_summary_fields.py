"""Reduced candidateAssessment in candidates-summary.json (main/summary_fields.py)."""
from pathlib import Path
import sys, unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from summary_fields import ASSESSMENT_DETAIL_ONLY, summary_assessment, summary_row  # noqa: E402


class SummaryFields(unittest.TestCase):
    def test_keeps_score_status_and_basis_and_drops_the_long_parts(self):
        full = {"score": 42, "status": "ACTIVE", "basis": "NATIVE", "version": 3, "localSignalScore": 50,
                "archivedLocalAssessment": {"score": 64}, **{k: "x" for k in ASSESSMENT_DETAIL_ONLY}}
        slim = summary_assessment(full)
        self.assertEqual(slim, {"score": 42, "status": "ACTIVE", "basis": "NATIVE", "version": 3, "localSignalScore": 50,
                                "archivedLocalAssessment": {"score": 64}})
        self.assertEqual(summary_assessment(slim), slim)            # idempotent
        self.assertIn("validations", full)                           # the input is not changed

    def test_rows_without_assessment_stay_unchanged(self):
        self.assertEqual(summary_row({"tic": 1}), {"tic": 1})
        self.assertIsNone(summary_assessment(None))
        self.assertEqual(summary_row({"tic": 1, "candidateAssessment": {"score": 1, "interpretation": "t"}}),
                         {"tic": 1, "candidateAssessment": {"score": 1}})


if __name__ == "__main__":
    unittest.main()
