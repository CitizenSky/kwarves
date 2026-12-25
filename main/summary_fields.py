"""Which parts of a candidate record stay out of dashboard/candidates-summary.json (2026-12-25).

The summary is loaded in full by the dashboard and must stay below GitHub's 100 MB file limit. Parts that the
dashboard only shows in the candidate card (which loads candidate-details/TIC_<tic>.json first) and that are
long or the same for every star are kept in the detail file only. The detail file always holds the full record;
quality control compares the summary with summary_assessment(detail).
"""
from __future__ import annotations

from typing import Any

# candidateAssessment parts kept only in the detail file: per-validation results, the long interpretation text,
# screened components, review flags, the policy hash and external checks. Score, status, basis, version, the
# point totals and the archived local assessment stay in the summary.
ASSESSMENT_DETAIL_ONLY = ("validations", "interpretation", "screenedComponents", "reviewFlags", "policySha256",
                          "externalChecks")


def summary_assessment(assessment: Any) -> Any:
    """candidateAssessment as stored in the summary (the detail file keeps the full record)."""
    if not isinstance(assessment, dict):
        return assessment
    return {key: value for key, value in assessment.items() if key not in ASSESSMENT_DETAIL_ONLY}


def summary_row(row: dict[str, Any]) -> dict[str, Any]:
    """A summary row with candidateAssessment reduced; other fields unchanged."""
    if isinstance(row.get("candidateAssessment"), dict):
        return {**row, "candidateAssessment": summary_assessment(row["candidateAssessment"])}
    return row
