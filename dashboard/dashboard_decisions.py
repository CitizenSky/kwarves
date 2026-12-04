"""Scoring and decision rules of the dashboard: final decision, SPC_ART stage 2,
multi-method evidence and VVT assessment. Split out of build_dashboard_data.py
without changes; build_dashboard_data.py re-exports every name."""

from __future__ import annotations

import json
import math
import os
import re
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(os.environ.get("ASTRO_PROJECT_ROOT", "/Users/koni/astro_projects"))
DASHBOARD_DIR = PROJECT_ROOT / "scripts" / "dashboard"

# Pipeline thresholds (loaded from shared config file)
_PIPELINE_CFG: dict[str, Any] | None = None


def _load_pipeline_config() -> dict[str, Any]:
    global _PIPELINE_CFG
    if _PIPELINE_CFG is not None:
        return _PIPELINE_CFG
    cfg_path = DASHBOARD_DIR / "config" / "pipeline_thresholds.json"
    with open(cfg_path) as f:
        _PIPELINE_CFG = json.load(f)
    return _PIPELINE_CFG


def clean_text(value: Any) -> str:
    if value is None:
        return ""
    text = str(value).strip()
    return "" if text.lower() in {"none", "null", "nan"} else text


def safe_float(value: Any) -> float | None:
    if value is None:
        return None
    mask = getattr(value, "mask", None)
    if mask is True:
        return None
    if mask is not None:
        try:
            if bool(mask):
                return None
        except Exception:
            pass
    try:
        number = float(value)
    except Exception:
        return None
    return number if math.isfinite(number) else None


def safe_int(value: Any) -> int:
    try:
        return int(float(value))
    except Exception:
        return 0


def safe_int_or_none(value: Any) -> int | None:
    try:
        if value in (None, ""):
            return None
        return int(float(value))
    except Exception:
        return None


def single_transit_score_from_stats(stats: dict[str, Any]) -> float:
    stability = clean_text(stats.get("depth_stability")).upper()
    if stability == "STABLE":
        return 1.0
    if stability == "BORDERLINE":
        return 0.55
    if stability == "UNSTABLE":
        return 0.0
    return 0.5


def missing_level5_single_transit_data() -> dict[str, Any]:
    stats = {
        "source": "MISSING_LEVEL5_SINGLE_TRANSIT_CSV",
        "csvAvailable": False,
        "csv_available": False,
        "individual_transit_count": 0,
        "individualTransitCount": 0,
        "visible_transit_count": 0,
        "visibleTransitCount": 0,
        "robust_transit_count": 0,
        "robustTransitCount": 0,
        "median_depth_ppt": None,
        "medianDepthPpt": None,
        "depth_scatter_ppt": None,
        "depthScatterPpt": None,
        "depth_cv": None,
        "depthCv": None,
        "median_single_transit_snr": None,
        "medianSingleTransitSnr": None,
        "min_depth_ratio": None,
        "minDepthRatio": None,
        "transit_visibility_ratio": None,
        "transitVisibilityRatio": None,
        "depth_stability": "MISSING_LEVEL5_SINGLE_TRANSIT_CSV",
        "depthStability": "MISSING_LEVEL5_SINGLE_TRANSIT_CSV",
        "plotAvailable": False,
        "plot_available": False,
        "plotStatus": "PLOT_NOT_AVAILABLE",
        "individualTransitPlotPath": "",
        "individual_transit_plot_path": "",
    }
    return {"statistics": stats, "events": [], "plotPath": "", "plotStatus": "PLOT_NOT_AVAILABLE"}


def compute_final_decision(
    row: dict[str, Any],
    matrix: dict[str, Any] | None,
    sector: dict[str, Any] | None,
    full_vetting: dict[str, Any] | None,
    observed_sectors: list[int],
    period: float,
    monitor_result: dict[str, Any] | None = None,
    single_transit_data: dict[str, Any] | None = None,
) -> dict[str, Any]:
    _cfg = _load_pipeline_config()
    """
    Compute the Final Decision Pipeline for a candidate.
    
    Decision hierarchy (in order):
    1. FALSE POSITIVE / KEIN PLANET (red) - Hard FP evidence
    2. ZU WENIG DATEN (gray) - Not enough data to assess  
    3. SPC_ART RECHECK (orange) - Artifact/systematics concerns
    4. SPC PREP / RECHECK (yellow) - Strong signal, some checks missing
    5. EXOFOP BEREIT (green) - All checks passed
    """
    check_tree: list[dict[str, Any]] = []
    passed_checks: list[str] = []
    warning_checks: list[str] = []
    failed_checks: list[str] = []
    not_run_checks: list[str] = []
    blockers: list[str] = []
    
    monitor_result = monitor_result or {}
    tic_id = safe_int(row.get("TIC"))
    products_available = bool(monitor_result.get("productsAvailable"))
    # === Step 1: Astro Monitor / TESS Data Gate ===
    has_tess_data = bool(observed_sectors) and products_available
    if not has_tess_data:
        check_tree.append({"name": "TESS Data", "status": "failed", "reason": "No TESS sectors available"})
        failed_checks.append("TESS Data")
        blockers.append("No TESS data available")
        return {
            "ticId": tic_id,
            "status": "WAIT_FOR_TESS",
            "vettingStage2Class": "WAIT_FOR_TESS",
            "reason": "No TESS observations available.",
            "decisionReason": "No TESS observations available",
            "failed_test": "TESS Data",
            "next_action": "wait_for_tess",
            "suggestedAction": "Wait for TESS observations",
            "signal_quality": "unknown",
            "signalStatus": "NO_DATA",
            "data_quality": "low",
            "dataStatus": "NO_TESS_DATA",
            "monitorStatus": "NO_TESS_DATA",
            "matrix_cell": "no_tess_data",
            "scoreDelta": 0,
            "badges": ["WAIT_FOR_TESS", "NO_TESS_DATA"],
            "warnings": ["No TESS data available"],
            "passed_checks": [], "warning_checks": [], "failed_checks": failed_checks,
            "not_run_checks": ["Signal Detection", "Folded Light Curve", "Sector Coverage", "Transit Count", "Vetting Checks"],
            "blockers": blockers, "check_tree": check_tree
        }
    
    check_tree.append({"name": "TESS Data", "status": "passed", "reason": f"{len(observed_sectors)} TESS sector(s) available"})
    passed_checks.append("TESS Data")
    
    # === Step 2: Signal Detection ===
    snr = safe_float(row.get("transit_snr")) or 0.0
    has_signal = snr > 0
    if not has_signal:
        check_tree.append({"name": "Signal Detection", "status": "failed", "reason": "No BLS/TLS signal detected"})
        failed_checks.append("Signal Detection")
        blockers.append("No transit signal detected")
        return {
            "ticId": tic_id,
            "status": "LOW_CONFIDENCE", "vettingStage2Class": "LOW_CONFIDENCE",
            "reason": "No statistically significant transit signal detected.",
            "decisionReason": "No statistically significant transit signal detected.",
            "failed_test": "Signal Detection", "next_action": "manual_review_required",
            "suggestedAction": "Signal detection failed.",
            "signal_quality": "weak", "signalStatus": "NO_SIGNAL",
            "data_quality": "sufficient", "dataStatus": "TESS_DATA_AVAILABLE",
            "monitorStatus": monitor_result.get("monitorStatus", "TESS_DATA_AVAILABLE"),
            "matrix_cell": "no_signal", "scoreDelta": 0,
            "badges": ["LOW_CONFIDENCE"], "warnings": ["No transit signal detected"],
            "passed_checks": passed_checks, "warning_checks": [], "failed_checks": failed_checks,
            "not_run_checks": ["Folded Light Curve", "Sector Coverage", "Transit Count", "Vetting Checks"],
            "blockers": blockers, "check_tree": check_tree
        }
    
    check_tree.append({"name": "Signal Detection", "status": "passed", "reason": f"BLS/TLS signal detected (SNR: {snr:.1f})"})
    passed_checks.append("Signal Detection")
    
    # === Step 3: Data Quality Assessment ===
    matrix_transits = safe_int_or_none((matrix or {}).get("n_transits"))
    visible_transits = safe_int_or_none((matrix or {}).get("visible_transits"))
    row_transits = safe_int(row.get("transit_count"))
    observed_transits = max(matrix_transits or 0, visible_transits or 0, row_transits)
    min_transits = _cfg["BUILD_MIN_TRANSITS"]
    has_sufficient_transits = visible_transits is not None and visible_transits >= min_transits
    
    sector_count = len(observed_sectors)
    min_sectors_for_period = max(1, int(period / 10) + 1) if period > 0 else 1
    has_sufficient_sectors = sector_count >= min_sectors_for_period
    
    check_tree.append({"name": "Transit Count", "status": "passed" if has_sufficient_transits else "warning",
        "reason": f"{observed_transits} visible transit(s), need {min_transits}+"})
    check_tree.append({"name": "Sector Coverage", "status": "passed" if has_sufficient_sectors else "warning",
        "reason": f"{sector_count} sector(s), need {min_sectors_for_period}+ for period {period:.2f} days"})
    
    # === Step 4: Folded Light Curve Assessment ===
    transit_shape = clean_text((matrix or {}).get("transit_shape")).upper()
    depth_stability = clean_text((matrix or {}).get("depth_stability")).upper()
    has_bad_shape = transit_shape in {"INVERTED", "NOISE", "SPURIOUS", "IRREGULAR", "INVALID"}
    is_unknown_shape = transit_shape in {"UNKNOWN", ""}
    is_unstable_depth = depth_stability in {"UNSTABLE", "HIGH_VARIABILITY"}
    
    flc_status = "passed"
    if has_bad_shape:
        flc_status = "failed"
    elif is_unstable_depth or is_unknown_shape:
        flc_status = "warning"
    
    check_tree.append({"name": "Folded Light Curve", "status": flc_status,
        "reason": f"Transit shape: {transit_shape or 'unknown'}, Depth stability: {depth_stability or 'unknown'}"})
    
    # === Step 5: Vetting Checks ===
    sap_pdcsap = clean_text((matrix or {}).get("sap_pdcsap_match")).upper()
    sap_pdcsap_ok = sap_pdcsap in {"OK", "MATCH", "CONSISTENT", "GOOD", ""}
    
    odd_even = clean_text((matrix or {}).get("odd_even_result")).upper()
    odd_even_ok = odd_even in {"OK", "PASS", "CONSISTENT", "GOOD", "NONE", ""}
    
    secondary = clean_text((matrix or {}).get("secondary_eclipse")).upper()
    secondary_ok = secondary in {"NONE", "NOT_DETECTED", "NO", "OK", ""}
    
    rotation_risk = clean_text((matrix or {}).get("rotation_risk")).upper()
    rotation_ok = rotation_risk in {"NONE", "LOW", "OK", "NO", ""}
    
    # Check for SPC_ART
    spc_art = clean_text((matrix or {}).get("spc_class")).upper() in {"SPC_ART", "ARTIFACT", "SYSTEMATIC"}
    spc_text = " ".join(clean_text(v).upper() for v in (
        (matrix or {}).get("status"), (matrix or {}).get("status_color"),
        (matrix or {}).get("extended_class"), (matrix or {}).get("decision_reason"),
        row.get("notes"), row.get("next_recheck")))
    has_spcar_art = spc_art or "SPC_ART" in spc_text or "ARTIFACT" in spc_text or "SYSTEMATIC" in spc_text
    
    # Evidence score
    evidence_score = safe_float((matrix or {}).get("evidence_score")) or 0.0
    
    # Check for recheck flags
    has_recheck = "RECHECK" in spc_text or "NEEDS_MORE" in spc_text or "MANUAL" in spc_text
    
    # Matrix color
    matrix_color = clean_text((matrix or {}).get("status_color")).upper()
    is_orange = matrix_color == "ORANGE"
    spc_art_stage2 = evaluate_spc_art_stage2(
        matrix,
        row,
        visible_transits or 0,
        observed_transits,
        has_lightcurve_product=bool(monitor_result.get("productsAvailable")),
        single_transit_data=single_transit_data,
    ) if (has_spcar_art or is_orange) else None
    
    # === DECISION LOGIC ===
    
    # 1. Check for FALSE POSITIVE (hard evidence)
    is_fp = False
    fp_reason = ""
    
    if secondary and secondary not in {"NONE", "NOT_DETECTED", "NO", "OK", ""}:
        is_fp = True
        fp_reason = f"Secondary eclipse detected: {secondary}"
    elif has_bad_shape and has_sufficient_transits and has_sufficient_sectors:
        is_fp = True
        fp_reason = f"Transit shape implausible: {transit_shape}"
    elif odd_even in {"BAD", "MISMATCH", "SIGNIFICANT"} and has_sufficient_transits and has_sufficient_sectors:
        is_fp = True
        fp_reason = f"Odd/Even mismatch: {odd_even}"
    elif rotation_risk in {"HIGH", "STRONG"} and has_sufficient_transits and has_sufficient_sectors:
        is_fp = True
        fp_reason = f"Rotation/activity signal: {rotation_risk}"
    elif sap_pdcsap in {"MISMATCH"} and has_sufficient_transits and has_sufficient_sectors:
        is_fp = True
        fp_reason = f"SAP/PDCSAP mismatch: {sap_pdcsap}"
    
    if is_fp:
        check_tree.append({"name": "Decision", "status": "failed", "reason": fp_reason})
        return {
            "ticId": tic_id,
            "status": "RED_FP", "vettingStage2Class": "RED_FP",
            "reason": f"False Positive: {fp_reason}. Candidate is likely not a planet.",
            "decisionReason": f"False Positive: {fp_reason}. Candidate is likely not a planet.",
            "failed_test": "False Positive", "next_action": "exclude",
            "suggestedAction": "Candidate excluded from follow-up.",
            "signal_quality": "weak", "signalStatus": "VISIBLE_SIGNAL",
            "data_quality": "sufficient", "dataStatus": "TESS_DATA_AVAILABLE",
            "monitorStatus": monitor_result.get("monitorStatus", "TESS_DATA_AVAILABLE"),
            "matrix_cell": "false_positive", "scoreDelta": 0,
            "badges": ["RED_FP"], "warnings": [fp_reason],
            "passed_checks": passed_checks, "warning_checks": [], "failed_checks": ["Vetting Checks"],
            "not_run_checks": [], "blockers": [fp_reason], "check_tree": check_tree
        }

    if spc_art_stage2:
        check_tree.append({
            "name": "Individual Transits",
            "status": "passed" if spc_art_stage2["singleTransitStatus"] == "STABLE" else ("failed" if spc_art_stage2["singleTransitStatus"] == "NOT_REPRODUCIBLE" else "warning"),
            "reason": f"{spc_art_stage2['singleTransitStatus']}; {spc_art_stage2['plotStatus']}",
        })
        check_tree.append({
            "name": "Depth Stability",
            "status": "passed" if spc_art_stage2["depthStabilityScore"] >= 0.65 else ("failed" if spc_art_stage2["depthStabilityScore"] < 0.4 else "warning"),
            "reason": f"median={spc_art_stage2['medianDepthPpt'] or '-'} ppt, scatter={spc_art_stage2['depthScatterPpt'] or '-'}, score={spc_art_stage2['depthStabilityScore']}",
        })
        check_tree.append({
            "name": "SPC_ART Stage 2",
            "status": "passed" if spc_art_stage2["recommendation"] == "PROMOTE_RECHECK" else ("failed" if spc_art_stage2["recommendation"] == "FALSE_POSITIVE" else "warning"),
            "reason": f"Folded LC: {spc_art_stage2['foldedLightCurveStatus']}; Activity: {spc_art_stage2['activityStatus']}",
        })

        if spc_art_stage2["recommendation"] == "FALSE_POSITIVE":
            return {
                "ticId": tic_id,
                "status": "RED_FP", "vettingStage2Class": "RED_FP",
                "reason": "SPC_ART Stage 2: signal is not reproducible in individual transits.",
                "decisionReason": "SPC_ART Stage 2: signal is not reproducible in individual transits.",
                "failed_test": "Individual Transits", "next_action": "exclude",
                "suggestedAction": spc_art_stage2["nextAction"],
                "signal_quality": "medium", "signalStatus": "NOT_REPRODUCIBLE",
                "data_quality": "medium", "dataStatus": "TESS_DATA_AVAILABLE",
                "monitorStatus": monitor_result.get("monitorStatus", "TESS_DATA_AVAILABLE"),
                "matrix_cell": "false_positive", "scoreDelta": 0,
                "badges": ["RED_FP", "SPC_ART_STAGE2"], "warnings": spc_art_stage2["missingChecks"],
                "spcArtStage2": spc_art_stage2,
                "passed_checks": passed_checks, "warning_checks": warning_checks,
                "failed_checks": ["Individual Transits"], "not_run_checks": not_run_checks,
                "blockers": ["Signal not reproducible", *spc_art_stage2["missingChecks"]],
                "check_tree": check_tree,
            }

        if spc_art_stage2["recommendation"] != "PROMOTE_RECHECK":
            return {
                "ticId": tic_id,
                "status": "PURPLE_SPC_ART",
                "vettingStage2Class": "PURPLE_SPC_ART",
                "reason": "SPC_ART Stage 2 required: artifact/systematics concerns remain.",
                "decisionReason": "SPC_ART Stage 2 required: " + (", ".join(spc_art_stage2["missingChecks"]) if spc_art_stage2["missingChecks"] else "artifact/systematics concerns remain") + ".",
                "failed_test": "SPC_ART Stage 2", "next_action": "manual_review_required",
                "suggestedAction": spc_art_stage2["nextAction"],
                "signal_quality": "medium", "signalStatus": "VISIBLE_SIGNAL",
                "data_quality": "medium", "dataStatus": "TESS_DATA_AVAILABLE",
                "monitorStatus": monitor_result.get("monitorStatus", "TESS_DATA_AVAILABLE"),
                "matrix_cell": "artifact_recheck", "scoreDelta": 0,
                "badges": ["PURPLE_SPC_ART", "SPC_ART_STAGE2"], "warnings": spc_art_stage2["missingChecks"],
                "spcArtStage2": spc_art_stage2,
                "passed_checks": passed_checks, "warning_checks": list(dict.fromkeys([*warning_checks, "SPC_ART Stage 2"])),
                "failed_checks": [], "not_run_checks": not_run_checks,
                "blockers": spc_art_stage2["missingChecks"],
                "check_tree": check_tree,
            }
    
    # 2. Check for ZU WENIG DATEN (not enough data to assess)
    if not has_sufficient_sectors or not has_sufficient_transits:
        check_tree.append({"name": "Decision", "status": "warning", "reason": "Insufficient data for reliable assessment"})
        return {
            "ticId": tic_id,
            "status": "YELLOW_RECHECK", "vettingStage2Class": "YELLOW_RECHECK",
            "reason": f"Not enough data: only {observed_transits} visible transits, {sector_count} sectors. Cannot reliably assess signal.",
            "decisionReason": f"Not enough data: only {observed_transits} visible transits, {sector_count} sectors. Cannot reliably assess signal.",
            "failed_test": "Data Limit", "next_action": "wait_for_more_sectors",
            "suggestedAction": "Wait for additional TESS sectors or data.",
            "signal_quality": "strong", "signalStatus": "VISIBLE_SIGNAL",
            "data_quality": "low", "dataStatus": "TESS_DATA_LIMITED",
            "monitorStatus": monitor_result.get("monitorStatus", "TESS_DATA_AVAILABLE"),
            "matrix_cell": "data_limited", "scoreDelta": 0,
            "badges": ["YELLOW_RECHECK"], "warnings": ["Data limited"],
            "passed_checks": passed_checks, "warning_checks": ["Transit Count", "Sector Coverage"],
            "failed_checks": [], "not_run_checks": [], "blockers": [f"Only {observed_transits} transits, {sector_count} sectors"], 
            "check_tree": check_tree
        }
    
    # 3. Check for SPC_ART RECHECK (artifact concerns)
    if has_spcar_art or is_orange or has_recheck:
        check_tree.append({"name": "Decision", "status": "warning", "reason": "Artifact/systematics concerns"})
        
        artifact_reasons = []
        if has_spcar_art: artifact_reasons.append("SPC_ART flagged")
        if is_orange: artifact_reasons.append("Orange matrix color")
        if has_recheck: artifact_reasons.append("Recheck needed")
        if flc_status == "warning": artifact_reasons.append("Folded Light Curve unclear")
        if not sap_pdcsap_ok: artifact_reasons.append("SAP/PDCSAP not proven")
        if not rotation_ok: artifact_reasons.append("Activity/Rotation unclear")
        
        return {
            "ticId": tic_id,
            "status": "PURPLE_SPC_ART",
            "vettingStage2Class": "PURPLE_SPC_ART",
            "reason": f"Strong candidate, but artifact/systematics concerns remain: {', '.join(artifact_reasons)}. Manual vetting required.",
            "decisionReason": f"Strong candidate, but artifact/systematics concerns remain: {', '.join(artifact_reasons)}. Manual vetting required.",
            "failed_test": "Artifact Check", "next_action": "manual_review_required",
            "suggestedAction": "Clean lightcurve, verify SAP/PDCSAP, check activity/rotation, analyze outliers.",
            "signal_quality": "medium", "signalStatus": "VISIBLE_SIGNAL",
            "data_quality": "medium", "dataStatus": "TESS_DATA_AVAILABLE",
            "monitorStatus": monitor_result.get("monitorStatus", "TESS_DATA_AVAILABLE"),
            "matrix_cell": "artifact_recheck", "scoreDelta": 0,
            "badges": ["PURPLE_SPC_ART"], "warnings": artifact_reasons,
            "passed_checks": passed_checks, "warning_checks": warning_checks, "failed_checks": [],
            "not_run_checks": not_run_checks, "blockers": artifact_reasons, "check_tree": check_tree
        }
    
    # 4. Check for SPC PREP / RECHECK (good signal but some checks missing)
    core_vetting_ok = sap_pdcsap_ok and odd_even_ok and secondary_ok and rotation_ok
    flc_ok = flc_status == "passed"
    
    if not core_vetting_ok or not flc_ok or evidence_score < _cfg["BUILD_EXOFOP_EVIDENCE"]:
        prep_reasons = []
        if not core_vetting_ok:
            if not sap_pdcsap_ok: prep_reasons.append("SAP/PDCSAP unclear")
            if not odd_even_ok: prep_reasons.append("Odd/Even unclear")
            if not rotation_ok: prep_reasons.append("Activity/Rotation unclear")
            if not secondary_ok: prep_reasons.append("Secondary Eclipse unclear")
        if not flc_ok:
            prep_reasons.append("Folded Light Curve not fully validated")
        if evidence_score < _cfg["BUILD_EXOFOP_EVIDENCE"]:
            prep_reasons.append(f"Evidence score {evidence_score:.1f} < {_cfg['BUILD_EXOFOP_EVIDENCE']}")
        
        check_tree.append({"name": "Decision", "status": "warning", "reason": "Some vetting checks not complete"})
        
        return {
            "ticId": tic_id,
            "status": "YELLOW_RECHECK",
            "vettingStage2Class": "YELLOW_RECHECK",
            "reason": f"Strong signal and good data, but unresolved vetting checks: {', '.join(prep_reasons)}.",
            "decisionReason": f"Strong signal and good data, but unresolved vetting checks: {', '.join(prep_reasons)}.",
            "failed_test": "Vetting Incomplete", "next_action": "manual_review_required",
            "suggestedAction": "Complete missing vetting checks before ExoFOP submission.",
            "signal_quality": "strong", "signalStatus": "VISIBLE_SIGNAL",
            "data_quality": "good", "dataStatus": "TESS_DATA_AVAILABLE",
            "monitorStatus": monitor_result.get("monitorStatus", "TESS_DATA_AVAILABLE"),
            "matrix_cell": "spc_prep", "scoreDelta": 0,
            "badges": ["YELLOW_RECHECK"], "warnings": prep_reasons,
            "passed_checks": passed_checks, "warning_checks": warning_checks, "failed_checks": [],
            "not_run_checks": not_run_checks, "blockers": prep_reasons, "check_tree": check_tree
        }
    
    # 5. EXOFOP BEREIT - all checks passed
    check_tree.append({"name": "Decision", "status": "passed", "reason": "All scientific requirements met"})
    
    return {
        "ticId": tic_id,
        "status": "GREEN_SPC",
        "vettingStage2Class": "GREEN_SPC",
        "reason": "Candidate meets all scientific requirements for ExoFOP submission.",
        "decisionReason": "Candidate meets all scientific requirements for ExoFOP submission.",
        "failed_test": None, "next_action": "prepare_exofop_upload",
        "suggestedAction": "Ready for ExoFOP upload and follow-up prioritization.",
        "signal_quality": "strong", "signalStatus": "VISIBLE_SIGNAL",
        "data_quality": "high", "dataStatus": "TESS_DATA_AVAILABLE",
        "monitorStatus": monitor_result.get("monitorStatus", "TESS_DATA_AVAILABLE"),
        "matrix_cell": "exofop_ready", "scoreDelta": 0,
        "badges": ["GREEN_SPC"], "warnings": [],
        "passed_checks": passed_checks, "warning_checks": [], "failed_checks": [],
        "not_run_checks": not_run_checks, "blockers": [], "check_tree": check_tree
    }


def classify_folded_lightcurve_status(transit_shape: str, depth_stability: str) -> str:
    shape = clean_text(transit_shape).upper()
    stability = clean_text(depth_stability).upper()
    if shape in {"SHAPE_CLEAR", "U_SHAPE", "U_SHAPED", "BOX", "BOX_SHAPED", "CLEAR"}:
        return "CLEAR"
    if shape in {"V_SHAPE", "V_SHAPED"}:
        return "V_SHAPED"
    if shape in {"NOISE", "NOISY"}:
        return "NOISY"
    if shape in {"ARTIFACT", "ARTIFACT_LIKE", "SPURIOUS", "INVERTED", "IRREGULAR", "INVALID"} or stability in {"UNSTABLE", "HIGH_VARIABILITY"}:
        return "ARTIFACT_LIKE"
    return "UNCLEAR"


def normalize_stage2_missing_status(
    raw_value: str,
    *,
    has_lightcurve_product: bool,
    visible_transits: int,
    min_transits: int = 2,
) -> str:
    value = clean_text(raw_value).upper()
    if value and value not in {"UNKNOWN", "NOT_COMPUTED", "MISSING_RAW_DATA", "INSUFFICIENT_TRANSITS"}:
        return value
    if visible_transits < min_transits:
        return "INSUFFICIENT_TRANSITS"
    if not has_lightcurve_product:
        return "MISSING_RAW_DATA"
    return "NOT_COMPUTED"


def evaluate_spc_art_stage2(
    matrix: dict[str, Any] | None,
    row: dict[str, Any],
    visible_transits: int,
    observed_transits: int,
    has_lightcurve_product: bool = False,
    single_transit_data: dict[str, Any] | None = None,
) -> dict[str, Any]:
    matrix = matrix or {}
    single_transit_data = single_transit_data or missing_level5_single_transit_data()
    single_stats = dict(single_transit_data.get("statistics") or {})
    single_events = list(single_transit_data.get("events") or [])
    depth_ppt = safe_float(matrix.get("depth_ppt")) or 0.0
    duration_hours = safe_float(matrix.get("duration_hours")) or 0.0
    depth_stability = clean_text(matrix.get("depth_stability")).upper()
    transit_shape = clean_text(matrix.get("transit_shape")).upper()
    transit_shape_score = safe_float(matrix.get("transit_shape_score"))
    transit_shape_source = clean_text(matrix.get("transit_shape_source"))
    shape_blockers_text = clean_text(matrix.get("shape_blocking_issues"))
    shape_blockers = [item for item in re.split(r"[;|]", shape_blockers_text) if clean_text(item)]
    folded_lc_quality = clean_text(matrix.get("folded_lc_quality")).upper()
    rotation_risk = clean_text(matrix.get("rotation_risk")).upper()
    sector_edge_risk = clean_text(matrix.get("sector_edge_risk")).upper()
    data_gap_risk = clean_text(matrix.get("data_gap_risk")).upper()
    expected_transits = max(observed_transits, visible_transits, safe_int(row.get("transit_count")))
    shape_class = folded_lc_quality if folded_lc_quality in {"CLEAR", "V_SHAPED", "NOISY", "ARTIFACT_LIKE", "UNCLEAR"} else classify_folded_lightcurve_status(transit_shape, depth_stability)
    transit_shape_status = normalize_stage2_missing_status(
        transit_shape,
        has_lightcurve_product=has_lightcurve_product,
        visible_transits=visible_transits,
    )

    has_level5_events = bool(single_events)
    single_source = clean_text(single_stats.get("source")) or "MISSING_LEVEL5_SINGLE_TRANSIT_CSV"
    plot_status = clean_text(single_stats.get("plotStatus")) or "PLOT_NOT_AVAILABLE"

    if has_level5_events:
        visible_events = [event for event in single_events if bool(event.get("visible"))]
        visible_transits = safe_int(single_stats.get("visibleTransitCount") or single_stats.get("visible_transit_count")) or len(visible_events)
        expected_transits = safe_int(single_stats.get("individualTransitCount") or single_stats.get("individual_transit_count")) or len(single_events)
        depth_stability = clean_text(single_stats.get("depthStability") or single_stats.get("depth_stability")).upper()
        depth_stability_status = depth_stability or "UNKNOWN"
        depth_stability_score = single_transit_score_from_stats(single_stats)
        median_depth_ppt = safe_float(single_stats.get("medianDepthPpt") or single_stats.get("median_depth_ppt"))
        depth_scatter_ppt = safe_float(single_stats.get("depthScatterPpt") or single_stats.get("depth_scatter_ppt"))
        median_single_snr = safe_float(single_stats.get("medianSingleTransitSnr") or single_stats.get("median_single_transit_snr"))
        transit_status: list[dict[str, Any]] = []
        for idx, event in enumerate(single_events):
            event_visible = bool(event.get("visible"))
            event_snr = safe_float(event.get("localSnr") or event.get("local_snr"))
            flags: list[str] = []
            if not event_visible:
                flags.append("missing_or_not_visible")
            if event_snr is not None and event_snr < 5:
                flags.append("low_single_transit_snr")
            if sector_edge_risk == "HIGH" or data_gap_risk == "HIGH":
                flags.append("edge_or_gap_risk")
            if depth_stability_score < 0.4:
                flags.append("depth_outlier_possible")
            transit_status.append({
                "index": idx + 1,
                "epoch": event.get("epoch"),
                "expectedTime": event.get("expectedTime") if event.get("expectedTime") is not None else event.get("expected_time"),
                "status": "OK" if event_visible and not flags else ("MISSING" if not event_visible else "NEEDS_REVIEW"),
                "depthPpt": event.get("depthPpt") if event.get("depthPpt") is not None else event.get("depth_ppt"),
                "localSnr": event_snr,
                "nIn": event.get("nIn") if event.get("nIn") is not None else event.get("n_in"),
                "nOut": event.get("nOut") if event.get("nOut") is not None else event.get("n_out"),
                "visible": event_visible,
                "flags": flags,
            })

        missing_checks: list[str] = []
        if visible_transits < 2:
            missing_checks.append("Signal reproducibility")
        if shape_class == "UNCLEAR":
            missing_checks.append("Folded Light Curve classification")
        if depth_stability_status in {"NOT_COMPUTED", "MISSING_RAW_DATA", "INSUFFICIENT_TRANSITS", "UNKNOWN", ""}:
            missing_checks.append("Depth stability measurement")
        if rotation_risk in {"UNKNOWN", "", "POSSIBLE"}:
            missing_checks.append("Activity/Rotation check")
        if any(item["status"] != "OK" for item in transit_status):
            missing_checks.append("Individual transit review")

        blocking_issues: list[str] = []
        if transit_shape_status == "MISSING_RAW_DATA":
            blocking_issues.append("Transit shape not computed because raw folded-light-curve metrics are missing from the data export.")
        elif transit_shape_status == "INSUFFICIENT_TRANSITS":
            blocking_issues.append("Transit shape not computed because fewer than two visible transits are available.")
        elif transit_shape_status == "NOT_COMPUTED":
            blocking_issues.append("Transit shape metric exists neither in candidate_matrix nor in Stage 2 raw measurements.")
        blocking_issues.extend(shape_blockers)
        if plot_status == "PLOT_NOT_AVAILABLE":
            missing_checks.append("PLOT_NOT_AVAILABLE")

        activity_flag = rotation_risk in {"HIGH", "STRONG", "FAST_ROTATION_ACTIVITY_RECHECK"}
        activity_status = "FLAGGED" if activity_flag else ("LOW_RISK" if rotation_risk in {"LOW", "NONE", "OK", "NO"} else "UNCLEAR")
        stable_individual = visible_transits >= 2 and depth_stability_score >= 0.65 and all(item["status"] != "MISSING" for item in transit_status)
        artifact_concern = shape_class == "ARTIFACT_LIKE" or depth_stability_score < 0.4 or activity_flag or sector_edge_risk == "HIGH" or data_gap_risk == "HIGH"
        reproducible = visible_transits >= 2

        recommendation = "KEEP_SPC_ART"
        next_action = "Review individual transits, folded light curve, depth stability, and activity/rotation."
        if not reproducible:
            recommendation = "FALSE_POSITIVE"
            next_action = "Mark as false positive unless new data reproduces the signal."
        elif stable_individual and shape_class == "CLEAR" and activity_status == "LOW_RISK":
            recommendation = "PROMOTE_RECHECK"
            next_action = "Move to recheck/SPC preparation after documenting Stage 2 evidence."
        elif artifact_concern:
            recommendation = "KEEP_SPC_ART"
            next_action = "Keep SPC_ART and resolve artifact/systematics concerns before follow-up."

        return {
            "applies": True,
            "source": "LEVEL5_SINGLE_TRANSITS",
            "fallbackUsed": False,
            "stage2Completed": True,
            "computationStatus": "COMPUTED" if not blocking_issues else "COMPUTED_WITH_LIMITED_EXPORT_DATA",
            "blockingIssues": blocking_issues,
            "singleTransitStatus": "STABLE" if stable_individual else ("NOT_REPRODUCIBLE" if not reproducible else "NEEDS_REVIEW"),
            "individualTransitStatus": "STABLE" if stable_individual else ("NOT_REPRODUCIBLE" if not reproducible else "NEEDS_REVIEW"),
            "transits": transit_status,
            "individualTransitCount": len(transit_status),
            "visibleTransits": visible_transits,
            "totalTransits": expected_transits,
            "medianDepthPpt": median_depth_ppt,
            "depthScatterPpt": depth_scatter_ppt,
            "medianSingleTransitSnr": median_single_snr,
            "depthStabilityScore": round(depth_stability_score, 3),
            "depthStability": depth_stability_status,
            "rawDepthStability": depth_stability or "UNKNOWN",
            "transitShape": transit_shape_status,
            "rawTransitShape": transit_shape or "UNKNOWN",
            "transitShapeScore": transit_shape_score,
            "transitShapeSource": transit_shape_source,
            "shapeStatus": clean_text(matrix.get("shape_status")),
            "shapeSnr": safe_float(matrix.get("shape_snr")),
            "measuredDepthPpt": safe_float(matrix.get("measured_depth_ppt")),
            "secondaryRatioMeasured": safe_float(matrix.get("secondary_ratio_measured")),
            "baselineLeftRightDeltaPpt": safe_float(matrix.get("baseline_left_right_delta_ppt")),
            "ootScatterPpt": safe_float(matrix.get("oot_scatter_ppt")),
            "vShapeScore": safe_float(matrix.get("v_shape_score")),
            "shapeBlockingIssues": shape_blockers,
            "foldedLightCurveStatus": shape_class,
            "transitShapeClass": shape_class,
            "activityStatus": activity_status,
            "activityRotationStatus": activity_status,
            "activityFlag": activity_flag,
            "missingChecks": list(dict.fromkeys(missing_checks)),
            "recommendation": recommendation,
            "nextAction": next_action,
            "plotStatus": plot_status,
            "individualTransitPlotPath": clean_text(single_stats.get("individualTransitPlotPath") or single_stats.get("individual_transit_plot_path")),
            "individualTransitStatistics": single_stats,
            "individualTransitEvents": single_events,
        }
    depth_stability_status = normalize_stage2_missing_status(
        depth_stability,
        has_lightcurve_product=has_lightcurve_product,
        visible_transits=visible_transits,
    )

    if depth_stability in {"STABLE", "LOW", "OK", "GOOD"}:
        depth_stability_score = 1.0
    elif depth_stability in {"UNSTABLE", "HIGH_VARIABILITY"}:
        depth_stability_score = 0.0
    elif depth_ppt > 0 and visible_transits >= 3:
        depth_stability_score = 0.55
    else:
        depth_stability_score = 0.5

    transit_status: list[dict[str, Any]] = []
    for idx in range(max(expected_transits, visible_transits, 0)):
        flags: list[str] = []
        status = "NEEDS_REVIEW" if idx < visible_transits else "MISSING"
        if idx >= visible_transits:
            flags.append("missing_or_not_visible")
        if sector_edge_risk == "HIGH" or data_gap_risk == "HIGH":
            flags.append("edge_or_gap_risk")
        if depth_stability_score < 0.4:
            flags.append("depth_outlier_possible")
        transit_status.append({
            "index": idx + 1,
            "status": status,
            "depthPpt": round(depth_ppt, 5) if depth_ppt else None,
            "durationHours": round(duration_hours, 5) if duration_hours else None,
            "flags": flags,
        })

    missing_checks: list[str] = []
    if single_source == "MISSING_LEVEL5_SINGLE_TRANSIT_CSV":
        missing_checks.append("MISSING_LEVEL5_SINGLE_TRANSIT_CSV")
    if visible_transits < 2:
        missing_checks.append("Signal reproducibility")
    if shape_class == "UNCLEAR":
        missing_checks.append("Folded Light Curve classification")
    if depth_stability_status in {"NOT_COMPUTED", "MISSING_RAW_DATA", "INSUFFICIENT_TRANSITS", "UNKNOWN"}:
        missing_checks.append("Depth stability measurement")
    if rotation_risk in {"UNKNOWN", "", "POSSIBLE"}:
        missing_checks.append("Activity/Rotation check")
    if any(item["status"] != "OK" for item in transit_status):
        missing_checks.append("Individual transit review")

    blocking_issues: list[str] = []
    if single_source == "MISSING_LEVEL5_SINGLE_TRANSIT_CSV":
        blocking_issues.append("MISSING_LEVEL5_SINGLE_TRANSIT_CSV")
    if transit_shape_status == "MISSING_RAW_DATA":
        blocking_issues.append("Transit shape not computed because raw folded-light-curve metrics are missing from the data export.")
    elif transit_shape_status == "INSUFFICIENT_TRANSITS":
        blocking_issues.append("Transit shape not computed because fewer than two visible transits are available.")
    elif transit_shape_status == "NOT_COMPUTED":
        blocking_issues.append("Transit shape metric exists neither in candidate_matrix nor in Stage 2 raw measurements.")
    blocking_issues.extend(shape_blockers)
    if depth_stability_status == "MISSING_RAW_DATA":
        blocking_issues.append("Depth stability not computed because individual-transit depth measurements are missing from the data export.")
    elif depth_stability_status == "INSUFFICIENT_TRANSITS":
        blocking_issues.append("Depth stability not computed because fewer than two visible transits are available.")
    elif depth_stability_status == "NOT_COMPUTED":
        blocking_issues.append("Depth stability metric exists neither in candidate_matrix nor in Stage 2 raw measurements.")

    activity_flag = rotation_risk in {"HIGH", "STRONG", "FAST_ROTATION_ACTIVITY_RECHECK"}
    if activity_flag:
        activity_status = "FLAGGED"
    elif rotation_risk in {"LOW", "NONE", "OK", "NO"}:
        activity_status = "LOW_RISK"
    else:
        activity_status = "UNCLEAR"

    depth_scatter_ppt = round(depth_ppt * (1 - depth_stability_score), 5) if depth_ppt else None
    stable_individual = visible_transits >= 2 and depth_stability_score >= 0.65 and all(item["status"] != "MISSING" for item in transit_status)
    artifact_concern = (
        shape_class == "ARTIFACT_LIKE"
        or depth_stability_score < 0.4
        or activity_flag
        or sector_edge_risk == "HIGH"
        or data_gap_risk == "HIGH"
    )
    reproducible = visible_transits >= 2

    recommendation = "KEEP_SPC_ART"
    next_action = "Review individual transits, folded light curve, depth stability, and activity/rotation."
    if not reproducible:
        recommendation = "FALSE_POSITIVE"
        next_action = "Mark as false positive unless new data reproduces the signal."
    elif stable_individual and shape_class == "CLEAR" and activity_status == "LOW_RISK":
        recommendation = "PROMOTE_RECHECK"
        next_action = "Move to recheck/SPC preparation after documenting Stage 2 evidence."
    elif artifact_concern:
        recommendation = "KEEP_SPC_ART"
        next_action = "Keep SPC_ART and resolve artifact/systematics concerns before follow-up."

    return {
        "applies": True,
        "source": "DATA_BUILD",
        "fallbackUsed": False,
        "stage2Completed": True,
        "computationStatus": "COMPUTED_WITH_LIMITED_EXPORT_DATA" if blocking_issues else "COMPUTED",
        "blockingIssues": blocking_issues,
        "singleTransitStatus": "STABLE" if stable_individual else ("NOT_REPRODUCIBLE" if not reproducible else "NEEDS_REVIEW"),
        "individualTransitStatus": "STABLE" if stable_individual else ("NOT_REPRODUCIBLE" if not reproducible else "NEEDS_REVIEW"),
        "transits": transit_status,
        "individualTransitCount": len(transit_status),
        "visibleTransits": visible_transits,
        "totalTransits": expected_transits,
        "medianDepthPpt": round(depth_ppt, 5) if depth_ppt else None,
        "depthScatterPpt": depth_scatter_ppt,
        "depthStabilityScore": round(depth_stability_score, 3),
        "depthStability": depth_stability_status,
        "rawDepthStability": depth_stability or "UNKNOWN",
        "transitShape": transit_shape_status,
        "rawTransitShape": transit_shape or "UNKNOWN",
        "transitShapeScore": transit_shape_score,
        "transitShapeSource": transit_shape_source,
        "shapeStatus": clean_text(matrix.get("shape_status")),
        "shapeSnr": safe_float(matrix.get("shape_snr")),
        "measuredDepthPpt": safe_float(matrix.get("measured_depth_ppt")),
        "secondaryRatioMeasured": safe_float(matrix.get("secondary_ratio_measured")),
        "baselineLeftRightDeltaPpt": safe_float(matrix.get("baseline_left_right_delta_ppt")),
        "ootScatterPpt": safe_float(matrix.get("oot_scatter_ppt")),
        "vShapeScore": safe_float(matrix.get("v_shape_score")),
        "shapeBlockingIssues": shape_blockers,
        "foldedLightCurveStatus": shape_class,
        "transitShapeClass": shape_class,
        "activityStatus": activity_status,
        "activityRotationStatus": activity_status,
        "activityFlag": activity_flag,
        "missingChecks": list(dict.fromkeys(missing_checks)),
        "recommendation": recommendation,
        "nextAction": next_action,
        "plotStatus": plot_status,
        "individualTransitPlotPath": clean_text(single_stats.get("individualTransitPlotPath") or single_stats.get("individual_transit_plot_path")),
        "individualTransitStatistics": single_stats,
        "individualTransitEvents": single_events,
    }


def _method_flag(method: str, status: str, effect: str, reason: str, score: int) -> dict[str, Any]:
    return {
        "method": method,
        "status": status,
        "effect": effect,
        "reason": reason,
        "score": max(0, min(100, int(score))),
    }


def build_multi_method_evidence(
    *,
    tic: int,
    merged: dict[str, Any],
    matrix: dict[str, Any],
    monitor_result: dict[str, Any],
    full_vetting: dict[str, Any],
    single_transit_statistics: dict[str, Any],
    ttv_oc_metrics: dict[str, Any] | None,
    observed_sectors: list[int],
    distance: float,
    period: float,
    snr: float,
    evidence_score: float | None,
    hz: str,
    is_violet: bool,
    catalogue_status: str = "NOT_CHECKED",
) -> dict[str, Any]:
    flags: list[dict[str, Any]] = []

    visible_transits = safe_int_or_none(matrix.get("visible_transits")) or safe_int(merged.get("visible_transits"))
    products_available = bool(monitor_result.get("productsAvailable"))
    sectors_available = bool(observed_sectors)
    rotation_risk = clean_text(matrix.get("rotation_risk")).upper()
    text = " ".join(clean_text(value).upper() for value in (
        merged.get("status"),
        merged.get("spc_class"),
        merged.get("notes"),
        matrix.get("status"),
        matrix.get("extended_class"),
        matrix.get("decision_reason"),
        matrix.get("next_step"),
        *(full_vetting.get("flags") or []),
    ))

    if not sectors_available or not products_available:
        transit_status = "NO_TESS_DATA"
        flags.append(_method_flag("transit", transit_status, "weaken", "No TESS sectors/lightcurve products available.", 0))
    elif (evidence_score or 0) >= 65 and visible_transits >= 3 and snr >= 7:
        transit_status = "SUPPORTS"
        flags.append(_method_flag("transit", transit_status, "support", f"BLS/TLS signal with SNR {snr:.1f}, {visible_transits} visible transits.", 90))
    elif (evidence_score or 0) >= 35 and visible_transits >= 2:
        transit_status = "PARTIAL_SUPPORT"
        flags.append(_method_flag("transit", transit_status, "support", f"Signal present but limited by {visible_transits} visible transits.", 62))
    else:
        transit_status = "WEAK_OR_INSUFFICIENT"
        flags.append(_method_flag("transit", transit_status, "weaken", "Transit evidence is weak or insufficient.", 25))

    individual_count = safe_int_or_none(single_transit_statistics.get("individualTransitCount") or single_transit_statistics.get("individual_transit_count")) or 0
    visible_count = safe_int_or_none(single_transit_statistics.get("visibleTransitCount") or single_transit_statistics.get("visible_transit_count")) or 0
    depth_cv = safe_float(single_transit_statistics.get("depthCv") or single_transit_statistics.get("depth_cv"))
    ttv_oc_metrics = ttv_oc_metrics or {}
    oc_status = clean_text(ttv_oc_metrics.get("ttvStatus")).upper()
    if oc_status in {"POSSIBLE_TTV", "STRONG_TTV", "IRREGULAR_TTV"}:
        ttv_status = oc_status
        score = 45 if oc_status == "POSSIBLE_TTV" else 35
        flags.append(_method_flag("ttv", ttv_status, "review", "O-C timing metrics show TTV/multi-planet science interest.", score))
    elif individual_count < 2 or visible_count < 2:
        ttv_status = "NOT_ENOUGH_TRANSITS"
        flags.append(_method_flag("ttv", ttv_status, "neutral", "Too few measured individual transits for a TTV check.", 45))
    elif depth_cv is not None and depth_cv > 0.75:
        ttv_status = "TIMING_OR_DEPTH_SCATTER_RISK"
        flags.append(_method_flag("ttv", ttv_status, "weaken", "Individual transits show high scatter; timing fit needs review.", 35))
    else:
        ttv_status = "NO_STRONG_TTV_FLAG"
        flags.append(_method_flag("ttv", ttv_status, "support", "Individual transit set has no strong TTV scatter flag.", 70))
    ttv_science_interest = ttv_status in {"POSSIBLE_TTV", "STRONG_TTV", "IRREGULAR_TTV"}

    gaia_ruwe = safe_float(monitor_result.get("gaiaRuwe"))
    gaia_duplicated = bool(monitor_result.get("gaiaDuplicatedSource"))
    gaia_review_source = json.loads(matrix.get('analysis_sources_json') or '{}').get('sources', {}).get('gaia_dr3', {})
    gaia_review = gaia_review_source.get('metrics', {}) if gaia_review_source.get('status') == 'CURRENT' else {}
    if gaia_review:
        gaia_status = gaia_review.get('status') or 'NOT_AVAILABLE'
        flags.append(_method_flag('gaia_astrometry', gaia_status, 'review', gaia_review.get('interpretation_de', ''), 50))
    elif gaia_ruwe is not None and gaia_ruwe > 1.4:
        gaia_status = "RUWE_ELEVATED"
        flags.append(_method_flag("gaia_astrometry", gaia_status, "weaken", f"Gaia RUWE {gaia_ruwe:.2f} is elevated.", 35))
    elif gaia_duplicated:
        gaia_status = "DUPLICATED_SOURCE"
        flags.append(_method_flag("gaia_astrometry", gaia_status, "weaken", "Gaia duplicated_source is set.", 35))
    elif gaia_ruwe is None:
        gaia_status = "NOT_AVAILABLE"
        flags.append(_method_flag("gaia_astrometry", gaia_status, "neutral", "Gaia RUWE/duplicated_source not available in local export.", 50))
    else:
        gaia_status = "CLEAN"
        flags.append(_method_flag("gaia_astrometry", gaia_status, "support", "Gaia astrometry has no elevated RUWE/duplicate flag.", 80))

    simbad_variable_or_binary = bool(monitor_result.get("simbadVariableOrBinary"))
    if rotation_risk in {"HIGH", "POSSIBLE", "FAST_ROTATION_ACTIVITY_RECHECK"} or simbad_variable_or_binary:
        variability_status = "ACTIVITY_OR_VARIABLE_RISK"
        flags.append(_method_flag("variability", variability_status, "weaken", "Rotation/activity or variable/binary flag needs review.", 35))
    elif rotation_risk in {"LOW", "OK", "NO"}:
        variability_status = "CLEAN"
        flags.append(_method_flag("variability", variability_status, "support", "No strong stellar-activity flag in local checks.", 80))
    else:
        variability_status = "NOT_CHECKED"
        flags.append(_method_flag("variability", variability_status, "neutral", "Long-term variability catalog/check is not available.", 50))

    known_match = (
        bool(monitor_result.get("exoFopMatch"))
        or "TOI" in text
        or "EXOFOP" in text
        or "KNOWN_PLANET" in text
        or "NASA_EXOPLANET" in text
        or "ECLIPSING_BINARY" in text
        or " EB" in f" {text}"
    )
    # The catalogue cross-match (catalogue_identity: TOI/NASA by TIC and ephemeris) is authoritative; the
    # free-text search below only adds hints. Before, known hosts and confirmed planets were reported as
    # NO_KNOWN_MATCH, which also made them eligible for "clean for ExoFOP".
    catalogue_status = clean_text(catalogue_status).upper()
    if catalogue_status == "CATALOGUE_FALSE_POSITIVE" or "FALSE_POSITIVE" in text or "EB_RISK" in text or "ECLIPSING_BINARY" in text:
        known_object_status = "KNOWN_FP_OR_EB"
        flags.append(_method_flag("known_object", known_object_status, "weaken", "Catalogue or known-object text indicates FP/EB risk.", 10))
    elif catalogue_status == "CONFIRMED_PLANET":
        known_object_status = "KNOWN_PLANET"
        flags.append(_method_flag("known_object", known_object_status, "neutral", "Signal matches a catalogued confirmed/validated planet.", 55))
    elif catalogue_status == "HOST_ONLY":
        known_object_status = "KNOWN_MATCH_REVIEW"
        flags.append(_method_flag("known_object", known_object_status, "neutral", "Known planet host; the signal is not matched to the catalogued planet and needs review.", 55))
    elif known_match:
        known_object_status = "KNOWN_MATCH_REVIEW"
        flags.append(_method_flag("known_object", known_object_status, "neutral", "Known-object catalog match exists and needs explicit review.", 55))
    else:
        known_object_status = "NO_KNOWN_MATCH"
        flags.append(_method_flag("known_object", known_object_status, "support", "No ExoFOP/TOI/NASA/EB/SIMBAD match in local fields.", 75))

    if gaia_duplicated or (gaia_ruwe is not None and gaia_ruwe > 1.4):
        blend_status = "POSSIBLE_BLEND"
        flags.append(_method_flag("blend", blend_status, "weaken", "Gaia astrometric flags can indicate blend/contamination risk.", 35))
    else:
        blend_status = "NO_LOCAL_BLEND_FLAG"
        flags.append(_method_flag("blend", blend_status, "support", "No local Gaia duplicated/RUWE blend flag.", 70))

    radius = safe_float(merged.get("planet_radius_earth")) or 0.0
    teff = safe_float(merged.get("teff")) or 0.0
    rv_score = 0
    if distance and distance <= 150:
        rv_score += 25
    elif distance and distance <= 300:
        rv_score += 15
    else:
        rv_score += 5
    if 0.8 <= radius <= 3.5:
        rv_score += 20
    elif radius:
        rv_score += 8
    if 1 <= period <= 80:
        rv_score += 18
    elif period:
        rv_score += 8
    if 3200 <= teff <= 5600:
        rv_score += 15
    if snr >= 10:
        rv_score += 12
    if is_violet:
        rv_score += 10
    rv_score = max(0, min(100, rv_score))
    rv_priority_status = "HIGH_PRIORITY" if rv_score >= 70 else ("MEDIUM_PRIORITY" if rv_score >= 45 else "LOW_PRIORITY")
    flags.append(_method_flag("rv_priority", rv_priority_status, "support" if rv_score >= 45 else "neutral", f"RV priority score {rv_score}/100 from distance, stellar type, radius, period and SNR.", rv_score))

    science_score = 0
    if is_violet or (hz and hz not in {"", "ZU_HEISS", "UNKNOWN"}):
        science_score += 30
    if distance and distance <= 150:
        science_score += 20
    elif distance and distance <= 300:
        science_score += 12
    if 0.8 <= radius <= 2.5:
        science_score += 20
    elif 2.5 < radius <= 4:
        science_score += 12
    if 3500 <= teff <= 5400:
        science_score += 12
    science_score += min(18, max(0, visible_transits) * 4)
    if ttv_science_interest:
        science_score += 15
    science_score = max(0, min(100, science_score))
    science_priority_status = "HIGH_PRIORITY" if science_score >= 70 else ("MEDIUM_PRIORITY" if science_score >= 45 else "LOW_PRIORITY")
    science_reason = "Science value score {}/100 from HZ, distance, stellar type, radius, observed transits{}.".format(
        science_score,
        " and TTV/multi-planet interest" if ttv_science_interest else "",
    )
    flags.append(_method_flag("science_priority", science_priority_status, "support" if science_score >= 45 else "neutral", science_reason, science_score))

    weighted_score = round(sum(flag["score"] for flag in flags) / max(1, len(flags)))
    clean_for_exofop = (
        transit_status in {"SUPPORTS", "PARTIAL_SUPPORT"}
        and blend_status == "NO_LOCAL_BLEND_FLAG"
        and known_object_status == "NO_KNOWN_MATCH"
        and variability_status == "CLEAN"
    )
    if not clean_for_exofop:
        # TODO(EXOFOP_READY): replace this conservative gate with the final upload workflow once
        # pixel/centroid, formal catalog crossmatches, and human review exports are available.
        flags.append(_method_flag("exofop_gate", "BLOCKED", "weaken", "EXOFOP_READY blocked until transit, blend, known-object and variability checks are clean.", 0))
        weighted_score = round(sum(flag["score"] for flag in flags) / max(1, len(flags)))

    return {
        "ticId": tic,
        "flags": flags,
        "score": weighted_score,
        "cleanForExofop": clean_for_exofop,
        "transitEvidenceStatus": transit_status,
        "ttvStatus": ttv_status,
        "gaiaAstrometryStatus": gaia_status,
        "variabilityStatus": variability_status,
        "knownObjectStatus": known_object_status,
        "blendStatus": blend_status,
        "rvPriorityStatus": rv_priority_status,
        "sciencePriorityStatus": science_priority_status,
    }


def build_vvt_assessment(
    *,
    candidate_text: str,
    color: str,
    observed_sector_count: int,
    visible_transits: int,
    evidence_score: float | None,
    multi_method: dict[str, Any],
    monitor_result: dict[str, Any],
    analysis_review_required: bool = False,
) -> dict[str, Any]:
    blocking_issues: list[str] = []
    review_notes: list[str] = []
    transit_status = clean_text(multi_method.get("transitEvidenceStatus")).upper()
    ttv_status = clean_text(multi_method.get("ttvStatus")).upper()
    blend_status = clean_text(multi_method.get("blendStatus")).upper()
    known_object_status = clean_text(multi_method.get("knownObjectStatus")).upper()
    variability_status = clean_text(multi_method.get("variabilityStatus")).upper()
    clean_for_exofop = bool(multi_method.get("cleanForExofop"))
    score = round(((evidence_score or 0.0) * 0.45) + (safe_float(multi_method.get("score")) or 0.0) * 0.55)
    text = candidate_text.upper()
    if analysis_review_required:
        blocking_issues.append("Unresolved integrated analysis findings require review")

    if monitor_result.get("dataStatus") == "NO_TESS_DATA" or observed_sector_count <= 0:
        blocking_issues.append("No TESS/lightcurve data available")
    elif observed_sector_count < 2 or visible_transits < 2:
        blocking_issues.append("WAIT_FOR_DATA: insufficient sector or visible-transit coverage")

    if transit_status not in {"SUPPORTS", "PARTIAL_SUPPORT"}:
        blocking_issues.append("Transit evidence is not strong enough for VVT release")
    if blend_status and blend_status != "NO_LOCAL_BLEND_FLAG":
        blocking_issues.append("Blend/contamination risk needs resolution")
    if known_object_status == "KNOWN_FP_OR_EB" or re.search(r"FALSE_POSITIVE|RED_FP|EB_RISK|REJECTED", text):
        blocking_issues.append("Known false-positive or eclipsing-binary risk")
    elif known_object_status and known_object_status != "NO_KNOWN_MATCH":
        review_notes.append("Known-object catalog match needs manual review")
    if variability_status == "ACTIVITY_OR_VARIABLE_RISK":
        blocking_issues.append("Activity/variability risk needs resolution")
    elif variability_status == "NOT_CHECKED":
        review_notes.append("Variability check is not complete")

    if ttv_status in {"TIMING_OR_DEPTH_SCATTER_RISK", "STRONG_TTV", "IRREGULAR_TTV", "TTV_REVIEW", "POSSIBLE_TTV"}:
        score += 5
        review_notes.append(f"{ttv_status}: manual timing review; not a hard blocker by itself")
    elif ttv_status == "NOT_ENOUGH_TRANSITS":
        review_notes.append("TTV check waits for more measured individual transits")
    elif ttv_status == "NO_STRONG_TTV_FLAG":
        review_notes.append("No strong TTV flag")

    if clean_for_exofop:
        score += 8
    if visible_transits >= 3:
        score += 4
    if color == "green":
        score += 4
    score = max(0, min(100, round(score)))

    blocking_issues = list(dict.fromkeys(item for item in blocking_issues if item))
    review_notes = list(dict.fromkeys(item for item in review_notes if item))
    if any(item.startswith("WAIT_FOR_DATA") or "No TESS" in item for item in blocking_issues):
        status = "WAIT_FOR_DATA"
    elif blocking_issues:
        status = "BLOCKED"
    elif score >= 85 and clean_for_exofop and ttv_status not in {"STRONG_TTV", "IRREGULAR_TTV"}:
        status = "EXOFOP_READY"
    else:
        status = "NEEDS_REVIEW"

    return {
        "vvtScore": score,
        "vvtStatus": status,
        "vvtBlockingIssues": blocking_issues,
        "vvtReviewNotes": review_notes,
    }
