#!/usr/bin/env python3
"""Add Earth similarity (insolation, Teq, HZ zone, ESI) to the published dashboard data.

Writes ``earthSimilarity`` / ``earthSimilarityStatus`` to candidates-summary.json and every
candidate-details file. Evidence scores, matrix colours, method flags and the stored ``hz``
label are left untouched (see earth_similarity.py).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from earth_similarity import earth_similarity_record
from publish_rv_feasibility import DASHBOARD, UNCHANGED_FIELDS
from rv_feasibility import is_false_positive, load_stellar_catalogue, summary_view

PROTECTED_FIELDS = UNCHANGED_FIELDS + ("hz",)


def enrich(candidate: dict[str, Any], detail: dict[str, Any], stellar: dict[str, float | None]) -> None:
    record = earth_similarity_record(
        period=candidate.get("period"),
        rp=detail.get("radius", candidate.get("radius")),
        teff=detail.get("teff"),
        rstar=detail.get("starRadius"),
        mstar=stellar.get("mstar"),
        visible_transits=candidate.get("visibleTransits"),
        false_positive=is_false_positive(candidate),
    )
    detail["earthSimilarity"] = record
    candidate["earthSimilarity"] = summary_view("earthSimilarity", record)
    for target in (candidate, detail):
        target["earthSimilarityStatus"] = record["status"]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dashboard", type=Path, default=DASHBOARD)
    args = parser.parse_args(argv)

    summary_path = args.dashboard / "candidates-summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    candidates = summary["candidates"]
    catalogue = load_stellar_catalogue()

    before = [{field: c.get(field) for field in PROTECTED_FIELDS} for c in candidates]
    counts: dict[str, int] = {}
    for candidate in candidates:
        detail_path = args.dashboard / str(candidate.get("detailsPath") or f"candidate-details/TIC_{candidate['tic']}.json")
        detail = json.loads(detail_path.read_text(encoding="utf-8")) if detail_path.is_file() else {}
        enrich(candidate, detail, catalogue.get(int(candidate["tic"]), {}))
        counts[candidate["earthSimilarityStatus"]] = counts.get(candidate["earthSimilarityStatus"], 0) + 1
        if detail_path.is_file():
            detail_path.write_text(json.dumps(detail, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    after = [{field: c.get(field) for field in PROTECTED_FIELDS} for c in candidates]
    if before != after:
        raise SystemExit("Earth similarity must not change evidence scores, matrix fields or the hz label.")

    summary.setdefault("summary", {})["earthSimilarity"] = counts
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print("Earth similarity:", ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
