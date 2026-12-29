"""Join analysis provenance and review gates without averaging unrelated scores."""

# ---- Überblick (deutsch) ------------------------------------------------------------
# Führt alle Zusatzanalysen eines Kandidaten zur Endentscheidung zusammen (Analyse-Integration): native
# Neubewertung, Gaia-Astrometrie und -Begleiter, Pixelanalysen, Katalogabgleich, RV, Einzeltransits, manuelle
# Entscheidungen usw. Grundsatz: Punktzahlen verschiedener Analysen werden nicht gemittelt. Ungünstige Befunde
# einer Zusatzanalyse blockieren Grün, gute Punktzahlen löschen keine Risiken. Jede Quelle hat einen Status
# (CURRENT, STALE = veraltet, NOT_COMPUTED) über Fingerabdrücke ihrer Eingangsdaten.
# --------------------------------------------------------------------------------------
from __future__ import annotations

import csv
import gzip
import json
import os
import hashlib
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from catalogue_identity import load_catalogue_sources, identify_catalogue

from candidate_assessment import assess_candidate, policy_hash
from validation_checks import assess_with_checks, blend_activity_resolved, checks_for, failure_text, raw_record
from validation_checks import policy_hash as validation_policy_hash
from manual_verdicts import decision as manual_decision, find as find_manual_verdict, record as manual_record

from candidate_lifecycle import COMPLETED_FALSE_POSITIVE, completed_assessment, false_positive_assessment

VERSION = 11
SOURCE_NAMES = ("level2", "level4", "level5", "evidence", "gp_bic", "full_fits", "tls_artifact", "ttv", "spc_assessment", "special_reports", "focused_followup", "gaia_dr3", "hz_followup", "hz_deep", "native_v3", "gaia_companion")
LEGACY_PHOTOMETRY = {'level2','level4','level5','evidence','gp_bic','full_fits','tls_artifact','ttv','spc_assessment','focused_followup','hz_followup','hz_deep'}


# [de] Fingerabdruck (Hash) aller Quellen außer der Gaia-Begleiterprüfung; ändert sich irgendeine Quelle, gilt
# die Begleiterprüfung als veraltet.
def analysis_sources_fingerprint(sources):
    parents = {k: v for k, v in sources.items() if k != 'gaia_companion'}
    return hashlib.sha256(json.dumps(parents, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()).hexdigest()


# [de] Endgültige Entscheidung im Dashboard-Format aus der integrierten Entscheidung (Status, Aktion,
# Begründung); archivierte Signale bekommen die passende Abschlussaktion.
def canonical_final_decision(diagnostic: dict, integration: dict, reason: str, next_step: str) -> dict:
    decision = integration.get("decision") or {}
    if not decision:
        return diagnostic
    status = {"SPC": "GREEN_SPC", "SPC_ART": "PURPLE_SPC_ART", "NEEDS_MORE_DATA": "YELLOW_RECHECK", "FP": "RED_FP", "IGNORE": "LOW_CONFIDENCE", "COMPLETED_CONFIRMED": "COMPLETED_CONFIRMED"}.get(decision.get("status"), "LOW_CONFIDENCE")
    action = {"FP": "exclude", "NEEDS_MORE_DATA": "wait_for_more_sectors", "IGNORE": "wait_for_more_transits", "COMPLETED_CONFIRMED": "none_completed"}.get(decision.get("status"), "manual_review_required")
    if integration.get("investigationStatus") == COMPLETED_FALSE_POSITIVE:
        action = "none_completed"
    if status == 'COMPLETED_CONFIRMED':
        return {**diagnostic, 'archivedDiagnostic': diagnostic, 'status':status, 'vettingStage2Class':status,
                'reason':reason,'decisionReason':reason,'next_action':'none_completed','suggestedAction':next_step,
                'blockers':[],'failed_checks':[],'check_tree':[{'name':'Confirmed archive','status':'passed','reason':reason}]}
    tree = [item for item in diagnostic.get("check_tree", []) if item.get("name") != "Decision"]
    tree.append({"name": "Decision", "status": "passed" if status == "GREEN_SPC" else "failed" if status == "RED_FP" else "warning", "reason": reason})
    return {**diagnostic, "diagnosticStatus": diagnostic.get("status"), "diagnosticReason": diagnostic.get("reason"),
            "status": status, "vettingStage2Class": status, "reason": reason, "decisionReason": reason,
            "next_action": action, "suggestedAction": next_step, "check_tree": tree}


# [de] Fingerabdruck der Eingangsdaten eines Kandidaten (Periode, Epoche, Gaia-ID ...), um veraltete Analysen
# zu erkennen.
def input_fingerprint(candidate: dict, records: dict) -> str:
    curve = Path(candidate.get("lightcurve_dir") or "")
    payload = {"candidate": dict(candidate), "sources": records, "assessmentPolicy": policy_hash(),
               "validationPolicy": validation_policy_hash(), "validationCheck": raw_record(candidate.get("TIC")),
               "curve_mtime_ns": curve.stat().st_mtime_ns if curve.is_file() else None}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, default=str).encode()).hexdigest()


def number(value: Any) -> float | None:
    try:
        value = float(value)
        return value if math.isfinite(value) else None
    except (TypeError, ValueError):
        return None


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def csv_rows(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def path_label(root: Path, path: Path) -> str:
    return str(path.relative_to(root))


# [de] Index je abgeschlossenem Lauf (Gaia-Astrometrie, Gaia-Begleiter, Neubewertung): Welche Datei gehört zu welchem
# Stern und wie alt ist sie. Abgeschlossene Läufe ändern sich nicht mehr; so muss load_sources nicht bei jedem Aufbau
# 350.000 Dateien lesen (29 min), sondern nur die Gewinner je Stern (2026-12-29).
SOURCE_CACHE = Path(os.environ.get("KWARVES_SOURCE_CACHE", str(Path.home() / "astro_projects" / "cache" / "matrix_sources")))
SOURCE_CACHE_OFF = os.environ.get("KWARVES_SOURCE_CACHE_OFF") == "1"   # 1 = alter Weg, alle Dateien lesen (Vergleich)


def frozen_entries(run: Path, pattern: str, marker: str, tic_field: str = "TIC") -> list:
    """(path, tic, timestamp) of every file of a finished run, in glob order, as load_sources would see them.
    Cached per run; the cache is valid while the marker file (complete.json / published.json) is unchanged and the
    run holds the same number of TIC folders."""
    marker_stat = (run / marker).stat()
    folders = sum(1 for e in os.scandir(run) if e.name.startswith("TIC_"))
    key = {"run": str(run), "pattern": pattern, "marker_mtime_ns": marker_stat.st_mtime_ns,
           "marker_size": marker_stat.st_size, "folders": folders, "tic_field": tic_field}
    cache = SOURCE_CACHE / (hashlib.sha256(json.dumps(key, sort_keys=True).encode()).hexdigest()[:24] + ".json.gz")
    if cache.exists():
        try:
            stored = json.loads(gzip.decompress(cache.read_bytes()))
            if stored.get("key") == key:
                return [(run / rel, tic, stamp) for rel, tic, stamp in stored["entries"]]
        except (OSError, ValueError):
            pass
    entries = []
    for path in run.glob(pattern):
        stamp = datetime.fromtimestamp(path.stat().st_mtime).isoformat()
        entries.append((str(path.relative_to(run)), read_json(path).get(tic_field), stamp))
    SOURCE_CACHE.mkdir(parents=True, exist_ok=True)
    tmp = cache.with_suffix(".tmp")
    tmp.write_bytes(gzip.compress(json.dumps({"key": key, "entries": entries}).encode()))
    tmp.replace(cache)
    return [(run / rel, tic, stamp) for rel, tic, stamp in entries]


# [de] Liest jede Analysequelle einmal ein; bei mehreren Läufen gewinnt das neueste Ergebnis, auch wenn es
# erfolglos war.
def load_sources(conn, root: Path) -> dict[int, dict[str, dict]]:
    """Read each source once. Newest results win, including unsuccessful results."""
    sources: dict[int, dict[str, dict]] = {}
    pending: dict[tuple[int, str], Path] = {}     # winners whose file is read only at the end (frozen runs)

    def put(tic, name, payload, path, timestamp=None, lazy=False):
        if not tic:
            return
        record = {"data": payload, "path": path_label(root, path) if isinstance(path, Path) else path,
                  "timestamp": timestamp or (datetime.fromtimestamp(path.stat().st_mtime).isoformat() if isinstance(path, Path) else "")}
        key = int(tic)
        previous = sources.setdefault(key, {}).get(name)
        if not previous or record["timestamp"] >= previous["timestamp"]:
            sources[key][name] = record
            if lazy:
                pending[(key, name)] = path
            else:
                pending.pop((key, name), None)

    def put_run(run, pattern, marker, name, tic_field="TIC"):
        """All files of one finished run: same order and same newest-wins rule as reading them one by one."""
        if SOURCE_CACHE_OFF:
            for path in run.glob(pattern):
                data = read_json(path)
                put(data.get(tic_field), name, data, path)
            return
        for path, tic, stamp in frozen_entries(run, pattern, marker, tic_field):
            put(tic, name, None, path, stamp, lazy=True)

    tables = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    if "candidates_v2" in tables:
        tics = [int(row[0]) for row in conn.execute("SELECT DISTINCT TIC FROM candidates_v2")]
        for tic, record in load_catalogue_sources(root, tics).items():
            if record["data"]["sources"]:
                sources.setdefault(tic, {})["catalogue_identity"] = record
    level2 = root / "level2_planetencheck/level2_planetencheck_results.csv"
    if level2.exists():
        for data in csv_rows(level2):
            put(data.get("TIC"), "level2", data, level2)
    summaries = root / "level5_detailvalidierung/level5_06_bestanden"
    paths = [summaries / name for name in ("green_purple_A_level5_summary.csv", "level5_all_6_summary.csv", "level5_recheck_summary.csv")]
    for path in sorted((p for p in paths if p.exists()), key=lambda p: (p.stat().st_mtime_ns, str(p))):
        for data in csv_rows(path):
            put(data.get("tic"), "level5", data, path)
    if "level4_filter_results" in tables:
        for row in conn.execute("SELECT * FROM level4_filter_results"):
            data = dict(row)
            payload = json.loads(data["result_json"])
            stamp = datetime.fromisoformat(data["updated_at"]).replace(tzinfo=timezone.utc).astimezone().replace(tzinfo=None).isoformat()
            put(data["TIC"], "level4", payload, "database:level4_filter_results", stamp)
    # CSV run IDs use local time, as do the pipeline and light-curve timestamps.
    for name, directory, filename in (
        ("evidence", "evidence_vetting", "evidence_vetting_results.csv"),
        ("gp_bic", "advanced_bayesian_vetting", "advanced_vetting_results.csv"),
    ):
        for path in sorted((root / directory).glob(f"*/{filename}")):
            for data in csv_rows(path):
                run_id = data.get("run_id", "")
                try:
                    stamp = datetime.strptime(run_id, "%Y%m%d_%H%M%S").isoformat()
                except ValueError:
                    stamp = None
                put(data.get("TIC"), name, data, path, stamp)
    paths = list((root / "vetting_reports").glob("TIC_*/vetting_summary.json"))
    paths += list((root / "reports/project_reassessment").glob("*/fits_vetting/TIC_*/vetting_summary.json"))
    for path in sorted(paths, key=lambda p: (p.stat().st_mtime_ns, str(p))):
        data = read_json(path)
        put(data.get("tic"), "full_fits", data, path, data.get("generated_at"))
    for directory in (root / "reports/project_reassessment", root / "level4_TTV_analyse"):
        for path in directory.rglob("vetting_report.json") if directory.exists() else []:
            if "backup" in path.relative_to(directory).parts:
                continue
            data = read_json(path)
            if "flux_products" in data:
                put(data.get("tic_id"), "tls_artifact", data, path)
    batch = root / "batch_vetting_pipeline/batch_results.jsonl"
    if batch.exists():
        latest = {}
        for line in batch.open(encoding="utf-8"):
            data = json.loads(line)
            latest[int(data["tic"])] = data
        for tic, data in latest.items():
            metrics = data.get("ocTtvMetrics") or {}
            path = Path(metrics.get("csv") or "")
            if data.get("status") == "processed" and path.is_file():
                rows = csv_rows(path)
                payload = {"measurement_count": len(rows), "status": "TIMING_MEASURED" if rows else "NOT_ENOUGH_TRANSITS"}
                if len(rows) >= 2:
                    a, b = rows[0], rows[-1]
                    delta = float(b["epoch"]) - float(a["epoch"])
                    if delta:
                        payload["period"] = (float(b["expected_time_btjd"]) - float(a["expected_time_btjd"])) / delta
                        payload["epoch"] = float(a["expected_time_btjd"]) - float(a["epoch"]) * payload["period"]
                put(tic, "ttv", payload, path)
    for path in (root / "level4_TTV_analyse/level4_08_spc_target_checks").glob("TIC_*/*_spc_assessment.json"):
        data = read_json(path)
        put(data.get("TIC"), "spc_assessment", data, path)
    # Historical analyses have heterogeneous formats: retain their reports as
    # provenance rather than inventing numerical equivalences with matrix scores.
    for run in sorted((root / "reports/project_reassessment").glob("*/extra_results.json")):
        for job in json.loads(run.read_text()):
            command = job.get("command") or []
            if "13096842" in " ".join(command) and "--tic" not in command:
                previous = sources.get(13096842, {}).get("special_reports", {}).get("data", {})
                jobs = list(previous.get("jobs", []))
                jobs.append({"name": job["name"], "exit_code": job["exit_code"]})
                put(13096842, "special_reports", {"jobs": jobs}, run)
    for path in (root / 'reports').glob('tic*_focus/*/focused_analysis.json'):
        data = read_json(path)
        put(data.get('TIC'), 'focused_followup', data, path)
    for path in (root / 'reports').glob('tic*_gaia_dr3/*/gaia_astrometry_review.json'):
        data = read_json(path)
        put(data.get('TIC'), 'gaia_dr3', data, path)
    for path in (root / 'reports/hz_followup').glob('*/TIC_*/gaia_astrometry_review.json'):
        data = read_json(path)
        put(data.get('TIC'), 'gaia_dr3', data, path)
    for run in (root / 'reports/gaia_all_candidates').glob('*'):
        if not (run / 'complete.json').is_file():
            continue
        put_run(run, 'TIC_*/gaia_astrometry_review.json', 'complete.json', 'gaia_dr3')
    for path in (root / 'reports/hz_followup').glob('*/TIC_*/hz_followup.json'):
        data = read_json(path)
        if data.get('published_summary_ready'):
            put(data.get('TIC'), 'hz_followup', data, path)
    for path in (root / 'reports/hz_deep_followup').glob('*/TIC_*/deep_review.json'):
        data = read_json(path)
        if data.get('published_summary_ready'):
            put(data.get('TIC'), 'hz_deep', data, path)
    for run in (root / 'reports/gaia_companion_followup').glob('*'):
        if not (run / 'complete.json').is_file():
            continue
        put_run(run, 'TIC_*/companion_review.json', 'complete.json', 'gaia_companion')
    for run in (root / 'reports/reassessment_v3').glob('*'):
        if not (run / 'published.json').is_file():
            continue
        put_run(run, 'TIC_*/reassessment.json', 'published.json', 'native_v3')
    for (key, name), path in pending.items():      # read only the winning file per star and source
        sources[key][name]["data"] = read_json(path)
    return sources


# [de] Ist eine Analyse noch aktuell? Vergleicht ihren gespeicherten Fingerabdruck mit den aktuellen
# Eingangsdaten und gibt die Gründe zurück, warum sie veraltet ist.
def freshness(record: dict, candidate: dict) -> list[str]:
    data = record["data"]
    if "database_snapshot" in data:
        data = data["database_snapshot"].get("candidates_v2") or {}
    reasons = []
    if data.get('input_gaia_id') is not None and str(data['input_gaia_id']) != str(candidate.get('gaia_id')):
        reasons.append('INPUT_GAIA_ID_CHANGED')
    period = number(candidate.get("best_period"))
    other = next((number(data[k]) for k in ("period", "best_period", "period_days", "period_input", "candidate_period_days") if number(data.get(k)) is not None), None)
    if period and other is not None and not math.isclose(period, other, rel_tol=1e-5, abs_tol=1e-7):
        reasons.append("INPUT_PERIOD_CHANGED")
    duration = number(candidate.get("duration"))
    other_duration = next((number(data[k]) for k in ("duration", "duration_days", "candidate_duration_days") if number(data.get(k)) is not None), None)
    if duration is not None and other_duration is not None and not math.isclose(duration, other_duration, rel_tol=1e-5, abs_tol=1e-7):
        reasons.append("INPUT_DURATION_CHANGED")
    depth, other_depth = number(candidate.get("depth")), number(data.get("depth"))
    if depth is not None and other_depth is not None and not math.isclose(depth, other_depth, rel_tol=1e-5, abs_tol=1e-8):
        reasons.append("INPUT_DEPTH_CHANGED")
    epoch = number(candidate.get("transit_time"))
    other_epoch = next((number(data[k]) for k in ("epoch", "transit_time", "candidate_t0") if number(data.get(k)) is not None), None)
    if period and epoch is not None and other_epoch is not None:
        delta = abs((other_epoch - epoch + period / 2) % period - period / 2)
        if delta > max(1e-5, (number(candidate.get("duration")) or .01) * .1):
            reasons.append("INPUT_EPOCH_CHANGED")
    candidate_id = number(data.get("candidate_id") or data.get("id"))
    if candidate_id is not None and int(candidate_id) != int(candidate["id"]):
        reasons.append("CANDIDATE_ID_CHANGED")
    curve = Path(candidate.get("lightcurve_dir") or "")
    if curve.is_file() and record.get("timestamp"):
        try:
            if datetime.fromisoformat(record["timestamp"]).timestamp() + 1 < curve.stat().st_mtime:
                reasons.append("LIGHTCURVE_UPDATED_AFTER_ANALYSIS")
        except ValueError:
            reasons.append("UNVERIFIABLE_TIMESTAMP")
    return reasons


# [de] Kern der Zusammenführung für einen Kandidaten: alle Quellen mit Status, Kennzeichen und Wirkung
# sammeln, Katalogabgleich (bestätigter Planet → archivieren), manuelle Entscheidungen (Fehlalarm →
# archivieren), Prüfhinweise, und daraus Status, Farbe, Klasse und Punktzahl der Endentscheidung bilden.
def integrate(base: dict, candidate: dict, records: dict[str, dict]) -> dict:
    """Adverse supplemental findings gate green; positive scores never erase risks."""
    source_rows = {}
    review = []
    notes = []
    native=records.get('native_v3')
    native_current=bool(native and not freshness(native,candidate))
    for name in SOURCE_NAMES:
        record = records.get(name)
        if not record:
            source_rows[name] = {"status": "NOT_COMPUTED", "effect": "NONE", "metrics": {}, "flags": []}
            continue
        data = record["data"]
        # Gaia catalogue astrometry is independent of TESS epochs and LC files.
        if name == 'gaia_dr3':
            association = data.get('association') or {}
            link = association.get('link') or {}
            original, resolved = str(candidate.get('gaia_id')), str(data.get('source_id'))
            linked = (association.get('method') == 'gaiadr3.dr2_neighbourhood'
                and str(association.get('original_source_id')) == original
                and str(association.get('resolved_source_id')) == resolved
                and str(link.get('dr2_source_id')) == original and str(link.get('dr3_source_id')) == resolved
                and association.get('match_count') == 1 and association.get('ambiguous') is False)
            stale = [] if original == resolved or linked else ['GAIA_SOURCE_ID_CHANGED']
        else:
            stale = freshness(record, candidate)
        if native_current and name in LEGACY_PHOTOMETRY:
            stale=list(dict.fromkeys([*stale,'REPLACED_BY_NATIVE_PHOTOMETRY_V3']))
        if name == 'hz_deep' and data.get('parent_hz_fingerprint'):
            parent = records.get('hz_followup', {}).get('data')
            parent_hash = hashlib.sha256(json.dumps(parent, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()).hexdigest()
            if parent_hash != data['parent_hz_fingerprint']:
                stale.append('PARENT_HZ_ANALYSIS_CHANGED')
        if name == 'gaia_companion' and data.get('parent_sources_fingerprint') != analysis_sources_fingerprint(source_rows):
            stale.append('PARENT_ANALYSES_CHANGED')
        source = {"status": "STALE" if stale else "CURRENT", "effect": "EXCLUDED" if stale else "INFORMATION",
                  "path": record["path"], "updatedAt": record["timestamp"], "flags": stale, "metrics": {}}
        source_rows[name] = source
        if stale:
            notes.append(name + ": " + ", ".join(stale))
            continue
        flags = [x for x in str(data.get("flags") or "").split(";") if x] if not isinstance(data.get("flags"), list) else data["flags"]
        source["flags"] = flags
        risks = []
        if name == "evidence":
            source["metrics"] = {key: data.get(key) for key in ("evidence_class", "evidence_score", "n_visible_transits", "data_window_score", "activity_score")}
            source["result"] = data.get("evidence_class")
            risks = sorted(set(flags) & {"SAP_PDCSAP_MISMATCH", "PDCSAP_ONLY_SIGNAL", "SAP_ONLY_SIGNAL", "DEPTH_UNSTABLE", "ACTIVE_STAR_RISK"})
            if data.get("evidence_class") in {"EB_RISK", "REJECTED", "SPC_ART", "NEEDS_MORE_TESS_DATA"}:
                risks.append("EVIDENCE_" + data["evidence_class"])
        elif name == "gp_bic":
            source["metrics"] = {key: data.get(key) for key in ("bayes_class", "evidence_score", "delta_bic", "gp_signal_change", "posterior_period")}
            source["result"] = data.get("bayes_class")
            if data.get("bayes_class") in {"MODEL_NOT_FAVORED", "GP_SENSITIVE", "ACTIVITY_DOMINATED", "FAILED"}:
                risks.append("GP_BIC_" + data["bayes_class"])
            if "MCMC_UNAVAILABLE" in flags:
                notes.append("GP/BIC model comparison; no complete MCMC validation")
        elif name == "tls_artifact":
            windows = [w for product in data.get("flux_products", {}).values() for w in product.values()]
            period = number(candidate.get("best_period")) or 0
            periods = [number(w.get("tls", {}).get("period_days")) for w in windows]
            valid = [p for p in periods if p is not None]
            recovery = sum(abs(p - period) / period <= .01 for p in valid) if period else 0
            injected = [number(w.get("injection_tls", {}).get("period_days")) for w in windows]
            injection_count = sum(abs(p - period) / period <= .01 for p in injected if p is not None) if period else 0
            source["metrics"] = {"comparisons": len(windows), "tls_periods_days": periods, "candidate_period_matches": recovery,
                                 "injection_recoveries": injection_count, "aperture_results": len(data.get("aperture_sweep") or [])}
            source["result"] = "PERIOD_REPRODUCED" if windows and recovery == len(windows) else "WINDOW_DEPENDENT_SIGNAL"
            if valid and recovery != len(windows):
                risks.append("TLS_PERIOD_NOT_STABLE")
            if windows and injection_count != len(windows):
                risks.append("TLS_INJECTION_WINDOW_DEPENDENT")
        elif name == "full_fits":
            source["metrics"] = {key: data.get(key) for key in ("classification", "evidence_score", "visible_transits", "rotation_period", "sap_pdcsap_ratio", "todo_modules")}
            source["result"] = data.get("classification")
            source["effect"] = "SUPPLEMENTARY_ONLY"
            if data.get("todo_modules"):
                source["flags"] = list(flags) + ["INCOMPLETE_DIAGNOSTICS"]
            if "FAST_ROTATION_ACTIVITY_RECHECK" in flags:
                risks.append("FITS_ACTIVITY_RECHECK")
            # A fitted epoch is a result, not necessarily the input epoch. Keep
            # disagreement visible instead of replacing the scanner's ephemeris.
            epoch = number(data.get("t0_btjd"));t0 = number(candidate.get("transit_time"));period = number(candidate.get("best_period"))
            if epoch is not None and t0 is not None and period:
                delta = abs((epoch - t0 + period / 2) % period - period / 2)
                if delta > max(number(candidate.get("duration")) or .01, .01):
                    risks.append("FITS_EPOCH_DISAGREEMENT")
        elif name == "level2":
            source["result"] = data.get("level2_planet_label") or "CORE_MATRIX_INPUT"
            source["effect"] = "BASE_SCORE_INPUT"
            source["metrics"] = {key: data.get(key) for key in ("level2_planet_score", "period", "shape_status", "measured_depth_ppt", "secondary_ratio_measured") if key in data}
        elif name == "level5":
            source["result"] = data.get("status")
            source["effect"] = "BASE_SCORE_INPUT"
            source["metrics"] = {key: data.get(key) for key in ("visible_transits_level5", "robust_transits", "median_single_snr", "odd_even_ratio_independent", "secondary_best_ratio_independent", "gaia_status")}
            if data.get("status") in {"HOLD_RECHECK", "REJECT_LEVEL5_LOCAL"}:
                risks.append("LEVEL5_" + data["status"])
        elif name == "level4":
            source["result"] = data.get("level4_label")
            source["metrics"] = {key: data.get(key) for key in ("level4_score", "level4_reasons", "visible_transits", "external_catalog_group", "exofop_toi_count", "confirmed_planet_count", "external_fp_flag", "simbad_fp_flag")}
            if data.get("level4_label") in {"FP_ART", "RECHECK"}:
                risks.append("LEVEL4_" + data["level4_label"])
        elif name == "ttv":
            source["result"] = data.get("status")
            source["metrics"] = data
            source["effect"] = "TIMING_REVIEW_ONLY"
        elif name == "spc_assessment":
            source["metrics"] = data.get("summary") or {}
            source["result"] = source["metrics"].get("recommendation")
            source["effect"] = "SUPPLEMENTARY_ONLY"
        elif name == "special_reports":
            source["metrics"] = data
            source["result"] = "HISTORICAL_REPORTS"
            source["effect"] = "SUPPLEMENTARY_ONLY"
        elif name == "focused_followup":
            source["metrics"] = data.get("summary") or {}
            source["result"] = data.get("status")
            risks.extend(source["metrics"].get("review_flags") or [])
        elif name == 'gaia_dr3':
            source['metrics'] = data.get('summary') or {}
            source['result'] = source['metrics'].get('status')
            if source['result'] == 'EXCESS_NOISE_WITHOUT_NSS_SOLUTION':
                risks.append('GAIA_EXCESS_NOISE_REQUIRES_CONTEXT')
            elif source['result'] in {'ASTROMETRY_NEEDS_REVIEW','NSS_SOLUTION_REPORTED','INCOMPLETE_NSS_CHECK','GAIA_SOURCE_UNRESOLVED'}:
                risks.append('GAIA_' + source['result'])
        elif name in {'hz_followup', 'hz_deep'}:
            source['metrics'] = {k: v for k, v in (data.get('summary') or {}).items()
                                 if k not in {'plot_paths', 'localization_statuses'}}
            source['result'] = source['metrics'].get('status')
            risks.extend(source['metrics'].get('review_flags') or [])
            source['effect'] = 'SUPPLEMENTARY_ONLY'
        elif name == 'gaia_companion':
            source['metrics'] = data.get('summary') or {}
            source['result'] = source['metrics'].get('status')
            source['effect'] = 'SUPPLEMENTARY_ONLY'
        elif name == 'native_v3':
            source['metrics']=data.get('summary') or {}
            source['result']='NATIVE_REASSESSMENT_COMPLETE'
            risks.extend(source['metrics'].get('review_flags') or [])
            risks.append('NATIVE_BLEND_ACTIVITY_VALIDATION_PENDING')
        if risks:
            source["effect"] = "REVIEW_REQUIRED"
            source["flags"] = list(dict.fromkeys([*source["flags"], *risks]))
            review.extend(risks)
    assessment = None
    if native_current:
        # centroid and activity measurements (main/data/validation_checks.json) fill two validations
        native_metrics = source_rows['native_v3']['metrics']
        assessment = assess_with_checks(native_metrics, checks_for(candidate.get("TIC"), native_metrics))
        if blend_activity_resolved(assessment):
            review = [r for r in review if r != 'NATIVE_BLEND_ACTIVITY_VALIDATION_PENDING']
        review.extend(assessment['reviewFlags'])
        base = {**base, 'evidence_score': assessment['score'],
                'score_interpretation': 'VALIDATION_PENDING',
                'decision_reason': base['decision_reason'] + ' Gesamtbewertung berücksichtigt ausstehende Validierungen; Signalqualität separat ausgewiesen.'
                + failure_text(assessment)}
        if 'SECONDARY_DIP_REQUIRES_REVIEW' in assessment['reviewFlags']:
            base.update(secondary_eclipse='REVIEW', extended_class='NATIVE_SECONDARY_REVIEW')
    review = sorted(set(review))
    status, color, extended = base["status"], base["status_color"], base["extended_class"]
    reason, next_step = base["decision_reason"], base["next_step"]
    if review:
        if color == "GREEN":
            status, color, extended = "SPC_ART", "YELLOW", "SPC_ART"
            reason = "Kernpruefung zunaechst positiv; zusaetzliche Befunde verhindern eine automatische SPC-Freigabe."
            next_step = "Widerspruechliche Zusatzbefunde manuell klaeren, bevor ein Level-6-Dossier oder eine Freigabe vorbereitet wird."
        reason += " Zusammengefuehrte Pruefhinweise: " + ", ".join(review) + "."
        next_step += " Offene Befunde der zusammengefuehrten Analysen pruefen."
    catalogue = identify_catalogue(candidate, records.get("catalogue_identity"))
    if native_current and catalogue['status']=='CATALOGUE_FALSE_POSITIVE':
        status,color,extended='FP','RED','CATALOGUE_FALSE_POSITIVE'
        reason+=' Externer Katalog ordnet dieses TIC/Periodensignal als False Positive ein.'
    # a documented manual check of this signal (main/data/manual_verdicts.json) decides over the colour
    manual = find_manual_verdict(candidate.get("TIC"), candidate.get("best_period"))
    if manual:
        status, color, extended = manual_decision(manual)
        reason = manual['textDe'] + ' ' + reason
        next_step = 'Abgeschlossen für dieses Signal: kein Planet (manuelle Prüfung). Andere Signale des Sterns bleiben offen.'
    focused = source_rows.get('focused_followup', {})
    if focused.get('status') == 'CURRENT' and focused.get('flags'):
        reason += ' ' + focused['metrics'].get('interpretation_de', '')
        next_step = focused['metrics'].get('next_step_de') or next_step
    sap_comparison = base.get('sap_pdcsap_match', '')
    if 'FOCUS_SIGNAL_NOT_REPRODUCED_IN_SAP_QLP' in focused.get('flags', []) and focused.get('status') == 'CURRENT':
        sap_comparison = 'MISMATCH'
    hz_review = source_rows.get('hz_followup', {})
    if hz_review.get('status') == 'CURRENT':
        reason += ' ' + hz_review['metrics'].get('interpretation_de', '')
        next_step = hz_review['metrics'].get('next_step_de') or next_step
        if 'HZ_NATIVE_SAP_PDCSAP_DISAGREEMENT' in hz_review.get('flags', []):
            sap_comparison = 'MISMATCH'
    deep_review = source_rows.get('hz_deep', {})
    if deep_review.get('status') == 'CURRENT':
        reason += ' ' + deep_review['metrics'].get('interpretation_de', '')
        next_step = deep_review['metrics'].get('next_step_de') or next_step
    completed = catalogue['status'] == 'CONFIRMED_PLANET'
    # a documented false positive (manual check or catalogue) is archived at 0 evidence points
    false_positive = not completed and (bool(manual) or (native_current and catalogue['status'] == 'CATALOGUE_FALSE_POSITIVE'))
    if false_positive:
        basis = 'MANUAL_FALSE_POSITIVE' if manual else 'CATALOGUE_FALSE_POSITIVE'
        assessment = false_positive_assessment(assessment or {}, basis, candidate["TIC"])
        base = {**base, 'evidence_score': 0, 'score_interpretation': 'FALSE_POSITIVE_ARCHIVE'}
        next_step = 'Abgeschlossen: kein Planet. Signal mit 0 Evidenzpunkten archiviert; Messungen bleiben erhalten. Andere Signale des Sterns bleiben offen.'
    investigation = 'COMPLETED_CONFIRMED' if completed else COMPLETED_FALSE_POSITIVE if false_positive else 'ACTIVE'
    archived = investigation != 'ACTIVE'
    if completed:
        assessment = completed_assessment(assessment or {}, catalogue, candidate["TIC"])
        status, color, extended = 'COMPLETED_CONFIRMED', 'DARK_GREEN', 'COMPLETED_CONFIRMED'
        base = {**base, 'evidence_score':100, 'score_interpretation':'CONFIRMED_ARCHIVE'}
        reason = 'Bestätigter Planet: passendes TIC- und Periodensignal im Katalog. Evidenz 100 gemäß Archivregel; Untersuchung abgeschlossen.'
        next_step = 'Abgeschlossen; keine weitere Kandidatenuntersuchung. Historische Messungen bleiben archiviert.'
    payload = {"version": VERSION, "inputFingerprint": input_fingerprint(candidate, records), "catalogue": catalogue,
               "candidateAssessment": assessment,
               "policy": "Native candidates: 60 points signal screening + 40 completed validation; missing validation earns no credit. Not a planet probability. Catalogue status gives no bonus.",
               "baseStatus": base["status"], "baseColor": base["status_color"], "baseScore": base["evidence_score"],
               "investigationStatus": investigation,
               "researchEligible": not archived, "archivedReviewFlags": review if archived else [],
               "reviewRequired": bool(review) and not archived, "reviewFlags": [] if archived else review, "notes": notes, "sources": source_rows,
               "decision": {"status": status, "color": color, "class": extended, "score": base["evidence_score"]}}
    if manual:
        payload["manualVerdict"] = manual_record(manual)
    hz_metrics = hz_review.get('metrics', {}) if hz_review.get('status') == 'CURRENT' else {}
    return {**base, "status": status, "status_color": color, "extended_class": extended,
            "hz_followup_status": hz_metrics.get('status'),
            "hz_pixel_usable_events": hz_metrics.get('usable_events'),
            "hz_pixel_detected_events": hz_metrics.get('detected_events'),
            "hgca_status": (hz_metrics.get('hgca') or {}).get('status'),
            "harps_measurement_count": (hz_metrics.get('harps') or {}).get('measurement_count'),
            "sap_pdcsap_match": sap_comparison,
            "decision_reason": reason, "next_step": next_step,
            "analysis_status": "COMPLETED" if completed else "REVIEW_REQUIRED" if review else "CONSISTENT",
            "analysis_review_required": int(bool(review)), "analysis_flags": ";".join(review),
            "catalogue_status": catalogue["status"], "catalogue_names": "; ".join(catalogue["planetNames"]),
            "catalogue_json": json.dumps(catalogue, ensure_ascii=False, separators=(",", ":")),
            "analysis_sources_json": json.dumps(payload, ensure_ascii=False, separators=(",", ":"), allow_nan=False)}
