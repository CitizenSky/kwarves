#!/usr/bin/env python3
"""Run the scientific reassessment stages with backups and a persistent log."""

from __future__ import annotations

import json
import os
import shutil
import sqlite3
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from check_new_tess_sectors import connect_db, ensure_table, save_inventory
from watch_astro_data import fetch_gaia_release, fetch_tess_sectors


ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"
RUN = ROOT / "reports" / "project_reassessment" / datetime.now().strftime("%Y%m%d_%H%M%S")


def save(state: dict) -> None:
    temporary = RUN / "status.tmp"
    temporary.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    temporary.replace(RUN / "status.json")


def stage(state: dict, name: str, command: list[str], accepted: tuple[int, ...] = (0,)) -> None:
    record = {"stage": name, "command": command, "started": datetime.now().isoformat(), "status": "running"}
    state["stages"].append(record)
    save(state)
    print(f"START {name}", flush=True)
    with (RUN / f"{len(state['stages']):02d}_{name}.log").open("w", encoding="utf-8") as log:
        result = subprocess.run(command, cwd=SCRIPTS, stdout=log, stderr=subprocess.STDOUT)
    record.update(status="complete" if result.returncode in accepted else "failed", exit_code=result.returncode, finished=datetime.now().isoformat())
    save(state)
    print(f"END {name}: {record['status']} ({result.returncode})", flush=True)
    if result.returncode not in accepted:
        raise RuntimeError(f"Stage {name} failed with exit code {result.returncode}; inspect {RUN}")


def main() -> int:
    RUN.mkdir(parents=True)
    state = {"started": datetime.now().isoformat(), "run": str(RUN), "stages": [], "status": "running"}
    save(state)
    print(f"RUN {RUN}", flush=True)
    backup = RUN / "backup"
    backup.mkdir()
    with sqlite3.connect(f"file:{ROOT}/database/planet_hunter.db?mode=ro", uri=True) as source, sqlite3.connect(backup / "planet_hunter.db") as destination:
        source.backup(destination)
    for folder in ("level1_rohkandidaten", "level2_planetencheck", "level3_externe_katalogpruefung", "level3_neue_planetenkandidaten", "level4_TTV_analyse", "level5_detailvalidierung", "candidate_matrix", "evidence_vetting", "advanced_bayesian_vetting", "batch_vetting_pipeline", "vetting_reports"):
        if (ROOT / folder).exists():
            shutil.copytree(ROOT / folder, backup / folder, symlinks=True)
    for folder in ("candidate-details", "lightcurves"):
        shutil.copytree(SCRIPTS / "dashboard" / folder, backup / "dashboard" / folder, symlinks=True)
    for filename in ("candidates-summary.json", "dashboard-notifications.js", "gaia_coordinates_cache.csv"):
        shutil.copy2(SCRIPTS / "dashboard" / filename, backup / "dashboard" / filename)
    print("Backup complete", flush=True)

    try:
        with sqlite3.connect(f"file:{ROOT}/database/planet_hunter.db?mode=ro", uri=True) as db:
            tics = [int(row[0]) for row in db.execute("SELECT DISTINCT TIC FROM candidates_v2 ORDER BY TIC")]
        available = fetch_tess_sectors(tics)
        public = json.loads((SCRIPTS / "dashboard" / "candidates-summary.json").read_text())
        public_sectors = {int(item["tic"]): set(item.get("observedSectors") or []) for item in public["candidates"]}
        with connect_db() as db:
            ensure_table(db)
            for tic in tics:
                status, path = db.execute("SELECT status,lightcurve_dir FROM candidates_v2 WHERE TIC=?", (tic,)).fetchone()
                save_inventory(db, tic, status, available[tic] | public_sectors.get(tic, set()), mark=True)
                latest, = db.execute("SELECT last_new_sector_at FROM tess_sector_inventory WHERE TIC=?", (tic,)).fetchone()
                curve = Path(path or ROOT / "lightcurves" / f"TIC_{tic}" / f"TIC_{tic}_lightcurve.csv")
                if latest and curve.is_file() and curve.stat().st_mtime < datetime.fromisoformat(latest).timestamp():
                    target = backup / "refreshed_lightcurves" / curve.parent.name / curve.name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(curve, target)
        state["mast_checked"] = len(tics)
        try:
            state["gaia_release"] = fetch_gaia_release()
        except RuntimeError as exc:
            state["gaia_error"] = str(exc)
        save(state)
        print(f"Archive inventory refreshed for {len(tics)} TICs", flush=True)

        python = sys.executable
        stages = [
            ("transit_scan", [python, "main/masterscript_v2.py", "--reevaluate-existing"]),
            ("reference_plots", [python, "main/export_all_reference_combined_plots.py"]),
            ("level0_plots", [python, "main/fill_level0_combined_pngs.py", "--refresh-existing"]),
            ("level2", [python, "main/level2_planet_check.py", "--source", "all"]),
            ("external_catalogs", [python, "main/external_catalog_crossmatch.py", "--refresh"]),
            ("shortlist", [python, "main/make_new_candidate_shortlist.py"]),
            ("level4", [python, "main/level4_candidate_filter.py", "--include-fp", "--refresh-catalogs", "--overwrite"]),
            ("evidence", [python, "main/evidence_vetting.py", "--source", "all"]),
            ("advanced", [python, "main/advanced_bayesian_vetting.py"]),
            ("level5_ttv", [python, "main/run_batch_vetting_pipeline.py", "--all-candidates", "--overwrite", "--offline-cache", "--skip-no-lightcurve", "--no-dashboard-rebuild"]),
            ("ttv_graphics", [python, "main/ttv_make_graphics.py"]),
            ("matrix", [python, "main/build_candidate_matrix.py", "--no-color-index"]),
            ("dashboard_hz_inputs", [python, "dashboard/build_dashboard_data.py", "--no-auto-update", "--require-complete"]),
            ("hz_followup", [python, "special/run_hz_followup.py", "--deep-review", "--rebuild-dashboard"]),
            ("hz_review", [python, "main/build_green_purple_hz_review.py"]),
            ("level5_priority", [python, "main/build_level5_spc_followup_priority.py"]),
            ("green_review", [python, "main/vet_green_candidate_plots.py"]),
            ("dashboard", [python, "dashboard/build_dashboard_data.py", "--no-auto-update", "--require-complete"]),
        ]
        for name, command in stages:
            stage(state, name, command)
        state["status"] = "complete"
        state["finished"] = datetime.now().isoformat()
        save(state)
        print("Reassessment completed", flush=True)
        return 0
    except Exception as exc:
        state.update(status="failed", error=f"{type(exc).__name__}: {exc}")
        save(state)
        raise


if __name__ == "__main__":
    os.environ.setdefault("MPLCONFIGDIR", "/private/tmp/astro-reassessment-mpl")
    os.environ.setdefault("PROGRESS_BARS", "0")
    os.environ.setdefault("BLS_WORKERS", "6")
    os.environ.setdefault("DOWNLOAD_WORKERS", "4")
    os.environ.setdefault("MAX_LIGHTCURVES_PER_TARGET", "0")
    os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    raise SystemExit(main())
