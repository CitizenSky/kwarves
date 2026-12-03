#!/usr/bin/env python3
"""Recompute hz_status / hz_class of all candidates with the TIC stellar mass.

Earlier runs converted the HZ edges into periods with a rough mass estimate (0.95 R^0.8), while
Earth similarity and the survey used the TIC mass. This step brings the stored HZ classes onto the
shared definition in habitable_zone.py. Only the two HZ columns are written; a candidate without
Teff, radius or period keeps its stored class.
"""
from __future__ import annotations

import argparse
import json
import sqlite3
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from habitable_zone import hz_class, hz_periods

SCRIPTS = Path(__file__).resolve().parents[1]
ROOT = SCRIPTS.parent
DEFAULT_DB = ROOT / "database" / "planet_hunter.db"


def plan(rows: list[dict]) -> tuple[list[dict], Counter]:
    changes, sources = [], Counter()
    for row in rows:
        new = hz_class(row["teff"], row["stellar_radius"], row["best_period"], tic=row["TIC"])
        if new == "UNKNOWN":
            continue
        sources[hz_periods(row["teff"], row["stellar_radius"], tic=row["TIC"])["mass_source"]] += 1
        old = (row.get("hz_class") or row.get("hz_status") or "").strip().upper()
        if new != old or (row.get("hz_status") or "").strip().upper() != new:
            changes.append({"id": row["id"], "tic": row["TIC"], "old": old or None, "new": new})
    return changes, sources


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--dry-run", action="store_true", help="only report the changes")
    parser.add_argument("--report", type=Path, default=None, help="write the changes as JSON")
    args = parser.parse_args(argv)

    with sqlite3.connect(args.db, timeout=60) as db:
        db.row_factory = sqlite3.Row
        rows = [dict(r) for r in db.execute(
            "SELECT id, TIC, teff, stellar_radius, best_period, hz_status, hz_class FROM candidates_v2")]
        changes, sources = plan(rows)
        if not args.dry_run:
            db.executemany("UPDATE candidates_v2 SET hz_status=?, hz_class=? WHERE id=? AND TIC=?",
                           [(c["new"], c["new"], c["id"], c["tic"]) for c in changes])
            db.commit()
    moves = Counter(f"{c['old']} -> {c['new']}" for c in changes)
    print(f"HZ classes: {len(rows)} candidates, mass source {dict(sources)}, {len(changes)} changed"
          + (" (dry run)" if args.dry_run else ""))
    for move, count in sorted(moves.items()):
        print(f"  {move}: {count}")
    if args.report:
        args.report.write_text(json.dumps({"checkedAtUtc": datetime.now(timezone.utc).isoformat(),
                                           "dryRun": args.dry_run, "massSources": dict(sources),
                                           "changes": changes}, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
