#!/usr/bin/env python3
"""Evidence changes of one pipeline stage: which candidates were re-ranked, with old and new evidence.

  python3 main/evidence_changes.py --before SUMMARY_BEFORE.json --after dashboard/candidates-summary.json \
      --stage 2026-12-28_1152 [--out dashboard/evidence-changes.js] [--keep 20]

Compares the published candidates-summary.json from before the stage with the one the stage produced. Lists every
candidate whose evidence changed by at least MIN_DELTA points (TIC, old -> new, difference, colour and rank before
and after, new sectors), new candidates and candidates that left the list. The newest KEEP stages are kept in
dashboard/evidence-changes.js (window.ASTRO_EVIDENCE_CHANGES, read by the notification panel). Read only on the
data: nothing in the summary, the matrix or the scores is changed.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

MIN_DELTA = 0.1
VAR = "window.ASTRO_EVIDENCE_CHANGES"


def candidates(summary: dict) -> dict[int, dict]:
    rows = summary["candidates"] if isinstance(summary, dict) else summary
    return {int(c["tic"]): c for c in rows if c.get("tic") is not None}


def number(value) -> float | None:
    try:
        return None if value is None else round(float(value), 1)
    except (TypeError, ValueError):
        return None


def view(c: dict) -> dict:
    return dict(evidence=number(c.get("evidenceScore")), color=c.get("matrixColor") or c.get("color"), rank=c.get("rank"),
                status=c.get("investigationStatus") or c.get("status"))


def compare(before: dict, after: dict, stage: str) -> dict:
    old, new = candidates(before), candidates(after)
    changed, added, removed = [], [], []
    for tic, c in new.items():
        if tic not in old:
            added.append(dict(tic=tic, after=view(c)["evidence"], colorAfter=view(c)["color"], rankAfter=c.get("rank")))
            continue
        a, b = view(old[tic]), view(c)
        delta = None if a["evidence"] is None or b["evidence"] is None else round(b["evidence"] - a["evidence"], 1)
        if (delta is not None and abs(delta) >= MIN_DELTA) or a["color"] != b["color"] or a["status"] != b["status"]:
            changed.append(dict(tic=tic, before=a["evidence"], after=b["evidence"], delta=delta,
                                colorBefore=a["color"], colorAfter=b["color"], rankBefore=a["rank"], rankAfter=b["rank"],
                                statusBefore=a["status"], statusAfter=b["status"],
                                newSectors=c.get("newSectors") or []))
    for tic in old.keys() - new.keys():
        removed.append(dict(tic=tic, before=view(old[tic])["evidence"], colorBefore=view(old[tic])["color"]))
    for r in changed:
        r["categoryChanged"] = r["colorBefore"] != r["colorAfter"]
    # category changes (e.g. orange -> violet) first, then by size of the evidence change
    changed.sort(key=lambda r: (not r["categoryChanged"], -(abs(r["delta"]) if r["delta"] is not None else 0), r["tic"]))
    transitions = Counter(f'{r["colorBefore"]}->{r["colorAfter"]}' for r in changed if r["categoryChanged"])
    added.sort(key=lambda r: (-(r["after"] or 0), r["tic"]))
    return dict(stage=stage, generatedAt=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                candidatesBefore=len(old), candidatesAfter=len(new),
                counts=dict(changed=len(changed), categoryChanged=sum(transitions.values()),
                            up=sum(1 for r in changed if (r["delta"] or 0) > 0),
                            down=sum(1 for r in changed if (r["delta"] or 0) < 0), added=len(added), removed=len(removed)),
                categoryTransitions=dict(transitions.most_common()),
                changed=changed, added=added, removed=sorted(removed, key=lambda r: r["tic"]))


def load_history(path: Path) -> list[dict]:
    if not path.exists():
        return []
    text = path.read_text(encoding="utf-8")
    try:
        return json.loads(text[text.index("{"): text.rindex("}") + 1]).get("stages", [])
    except ValueError:
        return []


def write(path: Path, stages: list[dict]) -> None:
    payload = dict(schema=1, minDelta=MIN_DELTA, stages=stages)
    path.write_text(f"{VAR} = {json.dumps(payload, ensure_ascii=False, separators=(',', ':'))};\n", encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--before", type=Path, required=True)
    ap.add_argument("--after", type=Path, required=True)
    ap.add_argument("--stage", required=True)
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parents[1] / "dashboard/evidence-changes.js")
    ap.add_argument("--keep", type=int, default=20)
    a = ap.parse_args()
    result = compare(json.loads(a.before.read_text()), json.loads(a.after.read_text()), a.stage)
    stages = [s for s in load_history(a.out) if s.get("stage") != a.stage]
    write(a.out, [result, *stages][: a.keep])
    c = result["counts"]
    print(f"Evidenz-Änderungen {a.stage}: {c['changed']} geändert ({c['up']} höher, {c['down']} niedriger), "
          f"{c['categoryChanged']} mit anderer Kategorie {result['categoryTransitions']}, "
          f"{c['added']} neu, {c['removed']} entfernt")
    for r in result["changed"][:40]:
        print(f"  TIC {r['tic']:>10}: {r['before']} -> {r['after']} ({r['delta']:+}) "
              f"{r['colorBefore']}->{r['colorAfter']} Rang {r['rankBefore']}->{r['rankAfter']}"
              if r["delta"] is not None else f"  TIC {r['tic']:>10}: {r['before']} -> {r['after']}")


if __name__ == "__main__":
    main()
