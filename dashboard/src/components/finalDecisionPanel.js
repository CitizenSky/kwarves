import { statusHtml as statusCodeHtml, reviewStateText, reviewStateHelp } from '../logic/statusLabels.js';
import { computeFinalDecision } from '../logic/finalDecision.js';
import { evaluateVvt } from '../logic/vvtScoring.js';
import { tr } from '../i18n.js';
import { knownObjectStatusOf } from '../logic/knownObject.js';
import { checkLabel, localizeText } from '../logic/displayText.js';
import { daceRvView, rvFeasibilityView, rvInstrumentsView, rvMeasurementLabel } from '../logic/rvFeasibility.js';
import { fullCheckTree } from '../logic/fullCheckTree.js';

function statusLabels() {
  return {
    "EXOFOP_CANDIDATE": tr("ExoFOP bereit", "ExoFOP ready", "Prêt pour ExoFOP"),
    "GREEN_SPC": tr("Grün SPC", "Green SPC", "SPC vert"),
    "YELLOW_RECHECK": tr("Recheck", "Recheck", "Revérification"),
    "PURPLE_SPC_ART": "SPC Art",
    "RED_FP": tr("False Positive", "False positive", "Faux positif"),
    "WAIT_FOR_TESS": tr("Warten auf TESS", "Waiting for TESS", "En attente de TESS"),
    "LOW_CONFIDENCE": tr("Niedrige Sicherheit", "Low confidence", "Faible confiance"),
    "DATA_LIMITED_SECTORS": tr("Wenige Daten (Sektoren)", "Limited data (sectors)", "Données limitées (secteurs)"),
    "DATA_LIMITED_TRANSITS": tr("Wenige Daten (Transits)", "Limited data (transits)", "Données limitées (transits)"),
    "NO_PLANET": tr("Kein Planet", "No planet", "Pas de planète"),
    "RECHECK_ACTIVITY": tr("Aktivität prüfen", "Check activity", "Vérifier l’activité")
  };
}

const HEATMAP_COLORS = {
  passed: "#147a68",
  warning: "#b88220",
  failed: "#bf3e36",
  not_run: "#e2e3e5"
};

const SIGNAL_COLORS = {
  weak: "#bf3e36",
  medium: "#b88220",
  strong: "#147a68"
};

const DATA_COLORS = {
  low: "#bf3e36",
  sufficient: "#b88220",
  high: "#147a68"
};

function nextLabels() {
  return {
    "wait_for_tess": tr("Auf TESS-Daten warten", "Wait for TESS data", "Attendre des données TESS"),
    "exclude": tr("Von Analyse ausschließen", "Exclude from analysis", "Exclure de l’analyse"),
    "wait_for_more_sectors": tr("Auf weitere Sektoren warten", "Wait for more sectors", "Attendre d’autres secteurs"),
    "wait_for_more_transits": tr("Auf weitere Transits warten", "Wait for more transits", "Attendre d’autres transits"),
    "manual_review_required": tr("Manuelle Überprüfung erforderlich", "Manual review required", "Examen manuel requis"),
    "rotation_activity_check": tr("Rotation/Aktivität separat prüfen", "Check rotation/activity separately", "Vérifier séparément la rotation/l’activité"),
    "prepare_exofop_upload": tr("ExoFOP-Upload vorbereiten", "Prepare ExoFOP upload", "Préparer le dépôt ExoFOP")
  };
}

function statusWord(status) {
  return reviewStateText(status);
}

function yesNo(value) {
  return value ? tr("Ja", "Yes", "Oui") : tr("Nein", "No", "Non");
}

const CHECK_ORDER = [
  "TESS Data",
  "Signal Detection",
  "Folded Light Curve",
  "Sector Coverage",
  "Transit Count",
  "Odd/Even",
  "Secondary Eclipse",
  "SAP/PDCSAP",
  "Activity/Rotation"
];

function loadCollapsed() {
  // always open when a candidate is shown: check tree and matrix are the core of the card. A collapse is not
  // remembered any more (2026-12-28: a tap that closed the panel once hid it on every candidate afterwards)
  try { localStorage.removeItem("kwarves_fd_collapsed"); } catch (_) {}
  return false;
}

function saveCollapsed(_v) {
  // collapsing applies to the candidate on screen only (see loadCollapsed)
}

function renderCheckTree(checkTree) {
  var html = "";
  for (var i = 0; i < checkTree.length; i++) {
    var check = checkTree[i];
    var icon = "○";
    var color = "#66736f";
    if (check.status === "passed") { icon = "✓"; color = "#147a68"; }
    else if (check.status === "warning") { icon = "⚠"; color = "#b88220"; }
    else if (check.status === "failed") { icon = "✗"; color = "#bf3e36"; }
    html += '<div class="ct-item"><span class="ct-icon" style="color:' + color + '">' + icon + '</span><span class="ct-name">' + checkLabel(check.name) + '</span>';
    if (check.reason) html += '<div class="ct-reason">' + localizeText(check.reason) + '</div>';
    html += '</div>';
  }
  return html;
}

const TREE_ICON = {
  passed: ["✓", "#147a68"], warning: ["⚠", "#b88220"], failed: ["✗", "#bf3e36"],
  not_run: ["○", "#66736f"], not_applicable: ["–", "#8a948f"], info: ["ℹ", "#2f6f9f"],
};
const escTree = (v) => String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

// all methods, grouped (logic/fullCheckTree.js); display only
function renderFullCheckTree(candidate, fd) {
  return fullCheckTree(candidate, fd).map(function (group) {
    var items = group.items.map(function (check) {
      var icon = TREE_ICON[check.status] || TREE_ICON.not_run;
      var name = group.id === "lightcurve" ? checkLabel(check.name) : escTree(check.name);
      var html = '<div class="ct-item ct-' + check.status + '"><span class="ct-icon" style="color:' + icon[1] + '">' + icon[0] + '</span><span class="ct-name">' + name + '</span>';
      if (check.value && check.value !== "–") html += '<span class="ct-value">' + escTree(check.value) + '</span>';
      if (check.note) html += '<div class="ct-reason">' + (group.id === "lightcurve" ? localizeText(check.note) : escTree(check.note)) + '</div>';
      if (check.source) html += '<div class="ct-source">' + escTree(check.source) + '</div>';
      return html + '</div>';
    }).join("");
    return '<div class="ct-group"><div class="ct-group-title">' + escTree(group.title) + '</div>' + items + '</div>';
  }).join("") + '<div class="ct-legend">' + [["passed", tr("bestanden", "passed", "réussi")], ["warning", tr("Warnung", "warning", "avertissement")],
    ["failed", tr("nicht bestanden", "failed", "échoué")], ["not_run", tr("nicht geprüft", "not checked", "non vérifié")],
    ["not_applicable", tr("nicht anwendbar", "not applicable", "non applicable")], ["info", tr("Angabe ohne Punkte", "information, no points", "information sans points")]]
    .map(function (s) { var icon = TREE_ICON[s[0]]; return '<span><span style="color:' + icon[1] + '">' + icon[0] + '</span> ' + s[1] + '</span>'; }).join(" ") + '</div>';
}

function renderHeatmap(checkTree) {
  var html = "";
  for (var i = 0; i < CHECK_ORDER.length; i++) {
    var name = CHECK_ORDER[i];
    var obj = null;
    for (var j = 0; j < checkTree.length; j++) {
      if (checkTree[j].name === name) { obj = checkTree[j]; break; }
    }
    var status = obj ? obj.status : "not_run";
    html += '<div class="hm-cell" style="background:' + HEATMAP_COLORS[status] + '" title="' + checkLabel(name) + ': ' + statusWord(status) + '">' + checkLabel(name) + '</div>';
  }
  var legend = '<div class="hm-legend">' + ['passed', 'warning', 'failed', 'not_run'].map(function(status) {
    return '<span title="' + reviewStateHelp(status) + '"><span class="hm-dot" style="background:' + HEATMAP_COLORS[status] + '"></span>' + reviewStateText(status) + '</span>';
  }).join(' ') + '</div>';
  return '<div class="hm-grid">' + html + '</div>' + legend;
}

function renderBlockers(blockers) {
  if (!blockers || blockers.length === 0) return "";
  var html = '<div class="fd-blockers"><div class="fd-blockers-title">' + tr("Blocker", "Blockers", "Blocages") + '</div>';
  for (var i = 0; i < blockers.length; i++) {
    html += '<div class="fd-blocker-item">' + localizeText(blockers[i]) + '</div>';
  }
  return html + '</div>';
}

function renderSpcArtStage2(stage2) {
  if (!stage2 || !stage2.applies) return "";
  var missing = stage2.missingChecks && stage2.missingChecks.length ? stage2.missingChecks.map(localizeText).join(", ") : "-";
  var blocking = stage2.blockingIssues && stage2.blockingIssues.length ? stage2.blockingIssues.map(localizeText).join(" | ") : "-";
  var transitCount = stage2.transits && stage2.transits.length ? String(stage2.transits.length) : "-";
  var visibleCount = stage2.visibleTransits ?? "-";
  var depthScatter = stage2.depthScatterPpt ?? "-";
  var medianSingleSnr = stage2.medianSingleTransitSnr ?? "-";
  var plotAvailable = yesNo(stage2.plotStatus === "PLOT_AVAILABLE");
  var shapeSource = stage2.transitShapeSource || "-";
  var shapeScore = stage2.transitShapeScore ?? "-";
  var source = stage2.source || (stage2.fallbackUsed ? "RUNTIME_FALLBACK" : "DATA_BUILD");
  return '' +
    '<div class="fd-section"><div class="fd-section-title">' + tr("SPC_ART Stufe 2", "SPC_ART stage 2", "SPC_ART étape 2") + '</div>' +
      kv(tr("Berechnet", "Computed", "Calculé"), yesNo(stage2.stage2Completed !== false)) +
      kv(tr("Quelle", "Source", "Source"), source) +
      kv(tr("Runtime-Fallback", "Runtime fallback", "Repli à l’exécution"), yesNo(stage2.fallbackUsed)) +
      kv(tr("Berechnungsstatus", "Computation status", "Statut du calcul"), stage2.computationStatus || "-") +
      kv(tr("Warum SPC_ART", "Why SPC_ART", "Pourquoi SPC_ART"), tr("Artefakt-/Systematikbedenken", "Artifact/systematics concerns", "Doutes artefact/systématique")) +
      kv(tr("Fehlende Prüfung", "Missing check", "Contrôle manquant"), missing) +
      kv(tr("Fehlende Werte", "Missing values", "Valeurs manquantes"), blocking) +
      kv(tr("Nächste Aktion", "Next action", "Prochaine action"), localizeText(stage2.nextAction) || "-") +
      kv(tr("Einzeltransits", "Individual transits", "Transits individuels"), (stage2.singleTransitStatus || "-") + ' (' + transitCount + ' ' + tr("Ereignisse", "events", "événements") + ')') +
      kv(tr("Sichtbare Transits", "Visible transits", "Transits visibles"), visibleCount) +
      kv(tr("Tiefenstreuung", "Depth scatter", "Dispersion de profondeur"), depthScatter + ' ppt') +
      kv(tr("Median Einzel-SNR", "Median single-transit SNR", "SNR médian par transit"), medianSingleSnr) +
      kv(tr("Plot verfügbar", "Plot available", "Graphique disponible"), plotAvailable + ' · ' + (stage2.plotStatus || "-")) +
      kv(tr("Tiefenstabilität", "Depth stability", "Stabilité de la profondeur"), (stage2.depthStability || "-") + ' · Score ' + (stage2.depthStabilityScore ?? "-")) +
      kv(tr("Gefaltete LK", "Folded LC", "Courbe repliée"), (stage2.foldedLightCurveStatus || "-") + ' · ' + tr("Form", "Shape", "Forme") + ' ' + (stage2.transitShape || stage2.transitShapeClass || "-")) +
      kv(tr("Formquelle", "Shape source", "Source de la forme"), shapeSource) +
      kv(tr("Form-Score", "Shape score", "Score de forme"), shapeScore) +
      kv(tr("Aktivität", "Activity", "Activité"), stage2.activityStatus || stage2.activityRotationStatus || "-") +
    '</div>';
}

function kv(label, value) {
  return '<div class="fd-kv"><span>' + label + '</span><strong>' + value + '</strong></div>';
}

function methodEffectLabel(effect) {
  if (effect === "support") return tr("stützt", "supports", "soutient");
  if (effect === "weaken") return tr("schwächt", "weakens", "affaiblit");
  if (effect === "neutral") return tr("offen", "open", "ouvert");
  return "n/a";
}

function renderMultiMethodEvidence(candidate) {
  var flags = candidate.methodEvidenceFlags || candidate.method_evidence_flags || [];
  if (!flags.length) return "";
  var score = candidate.multiMethodScore ?? candidate.multi_method_score ?? "-";
  var cleanForExofop = candidate.multiMethodCleanForExofop ?? candidate.multi_method_clean_for_exofop;
  var vvt = candidate.vvtStatus ? candidate : evaluateVvt(candidate);
  var statusRows = [
    [tr("VVT-Status", "VVT status", "Statut VVT"), statusCodeHtml(vvt.vvtStatus)],
    [tr("VVT-Blocker", "VVT blockers", "Blocages VVT"), (vvt.vvtBlockingIssues || []).map(localizeText).join(" | ") || "-"],
    [tr("VVT-Hinweise", "VVT notes", "Notes VVT"), (vvt.vvtReviewNotes || []).map(localizeText).join(" | ") || "-"],
    ["Transit", candidate.transitEvidenceStatus || candidate.transit_evidence_status],
    ["TTV", candidate.ttvStatus || candidate.ttv_status],
    [tr("Gaia-Astrometrie", "Gaia astrometry", "Astrométrie Gaia"), candidate.gaiaAstrometryStatus || candidate.gaia_astrometry_status],
    [tr("Variabilität", "Variability", "Variabilité"), candidate.variabilityStatus || candidate.variability_status],
    [tr("Bekanntes Objekt", "Known object", "Objet connu"), knownObjectStatusOf(candidate)],
    ["Blend", candidate.blendStatus || candidate.blend_status],
    [tr("RV-Priorität", "RV priority", "Priorité VR"), candidate.rvPriorityStatus || candidate.rv_priority_status],
    [tr("Wissenschaftliche Priorität", "Science priority", "Priorité scientifique"), candidate.sciencePriorityStatus || candidate.science_priority_status]
  ];
  var rv = rvFeasibilityView(candidate);
  if (rv) statusRows.push([tr("RV-Machbarkeit (keine Evidenz)", "RV feasibility (not evidence)", "Faisabilité VR (pas une preuve)"), rv.summary + (rv.reason ? ' · ' + rv.reason : '')]);
  var spectrographs = rvInstrumentsView(candidate);
  if (spectrographs) statusRows.push([tr("RV-Spektrograf (Sichtbarkeit)", "RV spectrograph (visibility)", "Spectrographe VR (visibilité)"), spectrographs.title]);
  var dace = daceRvView(candidate);
  if (dace) statusRows.push([tr("RV-Archiv DACE (HARPS-N, HARPS, ESPRESSO)", "RV archive DACE (HARPS-N, HARPS, ESPRESSO)", "Archive VR DACE (HARPS-N, HARPS, ESPRESSO)"), dace.summary + (dace.flagsText ? ' · ' + dace.flagsText : '')]);
  var measured = rvMeasurementLabel(candidate);
  if (measured) statusRows.push([tr("RV-Messung (Evidenz nur mit Bahnfit)", "RV measurement (evidence only with orbit fit)", "Mesure VR (preuve seulement avec ajustement orbital)"), measured]);
  var flagsHtml = flags.map(function (flag) {
    return '<div class="mme-flag mme-' + (flag.effect || "neutral") + '">' +
      '<div><strong>' + flag.method + '</strong><span>' + methodEffectLabel(flag.effect) + '</span></div>' +
      '<div class="mme-status">' + (flag.status || "-") + ' · ' + (flag.score ?? "-") + '/100</div>' +
      '<p>' + (localizeText(flag.reason) || "-") + '</p>' +
    '</div>';
  }).join("");
  var statusHtml = statusRows.map(function (row) {
    return '<div class="fd-kv"><span>' + row[0] + '</span><strong>' + (row[1] || "-") + '</strong></div>';
  }).join("");
  return '' +
    '<div class="fd-section multi-method-evidence">' +
      '<div class="fd-section-title">' + tr("Multi-Methoden-Evidenz", "Multi-method evidence", "Preuves multi-méthodes") + '</div>' +
      kv(tr("Multi-Methoden-Score", "Multi-method score", "Score multi-méthodes"), score + '/100') +
      kv(tr("VVT-Score", "VVT score", "Score VVT"), (vvt.vvtScore ?? "-") + '/100') +
      kv(tr("ExoFOP-Freigabe", "ExoFOP gate", "Feu vert ExoFOP"), cleanForExofop ? tr("sauber", "clean", "sans problème") : tr("blockiert", "blocked", "bloqué")) +
      statusHtml +
      '<div class="mme-grid">' + flagsHtml + '</div>' +
    '</div>';
}

export function renderFinalDecisionPanel(candidate) {
  if (!candidate) return "";
  var fd = computeFinalDecision(candidate);
  if (!fd) return "";

  var collapsed = loadCollapsed();
  var statusClass = fd.status.toLowerCase().replace(/_/g, "-");
  var statusLabel = statusLabels()[fd.status] || fd.status;
  var NEXT_LABELS = nextLabels();
  var signalColor = SIGNAL_COLORS[fd.signal_quality] || "#66736f";
  var dataColor = DATA_COLORS[fd.data_quality] || "#66736f";
  var panelContentId = "fd-content-" + (candidate.tic || "0");
  var toggleIcon = collapsed ? "▶" : "▼";

  var nextHtml = "";
  if (fd.next_action && NEXT_LABELS[fd.next_action]) {
    nextHtml = '<div class="fd-next"><strong>' + tr("Nächste Aktion", "Next action", "Prochaine action") + ':</strong> ' + NEXT_LABELS[fd.next_action] + '</div>';
  } else if (fd.suggestedAction) {
    nextHtml = '<div class="fd-next"><strong>' + tr("Nächste Aktion", "Next action", "Prochaine action") + ':</strong> ' + localizeText(fd.suggestedAction) + '</div>';
  }

  var stageHtml = '<div class="fd-section"><div class="fd-section-title">' + tr("Monitor / Vetting Stufe 2", "Monitor / vetting stage 2", "Suivi / vetting étape 2") + '</div>' +
    kv(tr("Monitor-Status", "Monitor status", "Statut du suivi"), fd.monitorStatus || "-") +
    kv(tr("TESS-Datenstatus", "TESS data status", "Statut des données TESS"), fd.dataStatus || "-") +
    kv(tr("Vetting Stufe 2", "Vetting stage 2", "Vetting étape 2"), fd.vettingStage2Class || fd.status || "-") +
    kv(tr("Empfohlene Aktion", "Suggested action", "Action suggérée"), localizeText(fd.suggestedAction) || NEXT_LABELS[fd.next_action] || "-") +
    kv(tr("Begründung", "Decision reason", "Motif de la décision"), localizeText(fd.decisionReason || fd.reason) || "-") +
  '</div>';

  return '<div class="fd-panel">' +
    '<button class="fd-toggle" type="button" aria-expanded="' + String(!collapsed) + '" data-fd-target="' + panelContentId + '">' +
      '<span class="fd-toggle-icon">' + toggleIcon + '</span>' +
      '<span class="fd-toggle-label">' + tr("LOKALE GESAMTBEWERTUNG", "LOCAL OVERALL ASSESSMENT", "ÉVALUATION GLOBALE LOCALE") + '</span>' +
      '<span class="fd-badge ' + statusClass + '">' + statusLabel + '</span>' +
    '</button>' +
      '<div id="' + panelContentId + '" class="fd-content"' + (collapsed ? ' style="display:none"' : "") + '>' +
      '<div class="fd-reason">' + (localizeText(fd.reason) || "") + '</div>' +
      nextHtml +
      stageHtml +
      renderMultiMethodEvidence(candidate) +
      renderSpcArtStage2(fd.spcArtStage2 || candidate.spcArtStage2) +
      '<div class="fd-matrix">' +
        '<div class="fd-matrix-row"><div class="fd-axis">' + tr("Signalqualität", "Signal quality", "Qualité du signal") + '</div><div class="fd-quadrant" style="border-color:' + signalColor + '"><div class="fd-quadrant-label">' + String(fd.signal_quality).toUpperCase() + '</div><div class="fd-quadrant-desc">' + tr("Transitsignal", "Transit signal", "Signal de transit") + '</div></div></div>' +
        '<div class="fd-matrix-row"><div class="fd-axis">' + tr("Datenqualität", "Data quality", "Qualité des données") + '</div><div class="fd-quadrant" style="border-color:' + dataColor + '"><div class="fd-quadrant-label">' + String(fd.data_quality).toUpperCase() + '</div><div class="fd-quadrant-desc">' + tr("TESS-Abdeckung", "TESS coverage", "Couverture TESS") + '</div></div></div>' +
      '</div>' +
      '<div class="fd-section"><div class="fd-section-title">' + tr("Prüfbaum – alle Methoden", "Check tree – all methods", "Arbre des contrôles – toutes les méthodes") + '</div><div class="ct-tree">' + renderFullCheckTree(candidate, fd) + '</div></div>' +
      '<div class="fd-section"><div class="fd-section-title">' + tr("Evidenz-Heatmap", "Evidence heatmap", "Carte des preuves") + '</div>' + renderHeatmap(fd.check_tree) + '</div>' +
      renderBlockers(fd.blockers) +
    '</div>' +
  '</div>';
}

export function initPanelListeners(containerEl) {
  containerEl.addEventListener("click", function (e) {
    var btn = e.target.closest(".fd-toggle");
    if (!btn) return;
    var targetId = btn.getAttribute("data-fd-target");
    var content = document.getElementById(targetId);
    if (!content) return;
    var isExpanded = btn.getAttribute("aria-expanded") === "true";
    var newCollapsed = isExpanded;
    content.style.display = newCollapsed ? "none" : "";
    btn.setAttribute("aria-expanded", String(!newCollapsed));
    var icon = btn.querySelector(".fd-toggle-icon");
    if (icon) icon.textContent = newCollapsed ? "▶" : "▼";
    saveCollapsed(newCollapsed);
  });
}
