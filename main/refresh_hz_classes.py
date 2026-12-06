#!/usr/bin/env python3
"""Recompute hz_status / hz_class and the HZ edge periods of all candidates (Kopparapu 2014, TIC mass).

Brings the stored HZ classes and the columns hz_opt_inner_d, hz_cons_inner_d, hz_cons_outer_d,
hz_opt_outer_d onto the shared definition in habitable_zone.py (individual Teff, radius, TIC mass).
Only these HZ columns are written; a candidate without Teff, radius or period keeps its stored class.
"""

# ---- Überblick (deutsch) ------------------------------------------------------------
# Rechnet die HZ-Klasse aller Kandidaten in der Datenbank neu (Tabelle candidates_v2) und schreibt sie
# zusammen mit den vier HZ-Rand-Perioden zurück. Läuft in jeder Neubewertung und nach der Gaia-Astrometrie in
# der Pipeline, weil sich Perioden ändern können. Mit --dry-run wird nur angezeigt, was sich ändern würde.
# --------------------------------------------------------------------------------------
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
EDGE_COLUMNS = ("opt_inner_d", "cons_inner_d", "cons_outer_d", "opt_outer_d")


# [de] Geht alle Kandidaten durch und sammelt, wo sich die Klasse oder die gespeicherten Rand-Perioden von der
# aktuellen Rechnung unterscheiden. Kandidaten ohne Teff, Radius oder Periode bleiben, wie sie sind.
def plan(rows: list[dict]) -> tuple[list[dict], Counter]:
    changes, sources = [], Counter()
    for row in rows:
        new = hz_class(row["teff"], row["stellar_radius"], row["best_period"], tic=row["TIC"])
        if new == "UNKNOWN":
            continue
        edges = hz_periods(row["teff"], row["stellar_radius"], tic=row["TIC"])
        sources[edges["mass_source"]] += 1
        old = (row.get("hz_class") or row.get("hz_status") or "").strip().upper()
        stored = [row.get(f"hz_{key}") for key in EDGE_COLUMNS]
        fresh = [round(edges[key], 3) for key in EDGE_COLUMNS]
        stale_edges = any(v is None or abs(float(v) - f) > 1e-3 for v, f in zip(stored, fresh))
        if new != old or (row.get("hz_status") or "").strip().upper() != new or stale_edges:
            changes.append({"id": row["id"], "tic": row["TIC"], "old": old or None, "new": new,
                            "edges": dict(zip(EDGE_COLUMNS, fresh))})
    return changes, sources


# [de] Liest die Kandidaten, plant die Änderungen, schreibt sie (außer bei --dry-run) und gibt eine
# Zusammenfassung aus: wie viele Klassen sich geändert haben und von welcher in welche Klasse.
def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--dry-run", action="store_true", help="only report the changes")
    parser.add_argument("--report", type=Path, default=None, help="write the changes as JSON")
    args = parser.parse_args(argv)

    with sqlite3.connect(args.db, timeout=60) as db:
        db.row_factory = sqlite3.Row
        rows = [dict(r) for r in db.execute(
            "SELECT id, TIC, teff, stellar_radius, best_period, hz_status, hz_class, hz_opt_inner_d, "
            "hz_cons_inner_d, hz_cons_outer_d, hz_opt_outer_d FROM candidates_v2")]
        changes, sources = plan(rows)
        if not args.dry_run:
            db.executemany("UPDATE candidates_v2 SET hz_status=?, hz_class=?, hz_opt_inner_d=?, hz_cons_inner_d=?, "
                           "hz_cons_outer_d=?, hz_opt_outer_d=? WHERE id=? AND TIC=?",
                           [(c["new"], c["new"], *c["edges"].values(), c["id"], c["tic"]) for c in changes])
            db.commit()
    moves = Counter(f"{c['old']} -> {c['new']}" for c in changes if c["old"] != c["new"])
    print(f"HZ classes: {len(rows)} candidates, mass source {dict(sources)}, {sum(moves.values())} classes changed, "
          f"{len(changes)} rows updated"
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
