import { state } from '../state.js';
import { t, tr, formatMaybe, formatFloat } from '../i18n.js';
import { els, data, isSpcPrepCandidate, colorName, localizedBaseColorLabel, candidateVisualClass, colorClass, publicCandidatePool, publicVisibleCandidates, top20Candidates, reasonTagList, nextCheckList, formatNumber, formatDate, formatSectorList, candidateLabel, isHabitableZoneCandidate } from '../dataLoader.js';
import { renderFinalDecisionPanel as renderNewFdPanel, initPanelListeners } from './finalDecisionPanel.js';
import { computeFinalDecision } from '../logic/finalDecision.js';
import { checkLabel, localizeText } from '../logic/displayText.js';
import { rvFeasibilityView, rvMeasurementLabel } from '../logic/rvFeasibility.js';
import { earthSimilarityView, hzDisplayLabel, hzUncertaintyNote, isHzPeriodUncertain } from '../logic/earthSimilarity.js';
import { singleTransitView } from '../logic/singleTransit.js';
import { gaiaReleaseView } from '../logic/gaiaReleases.js';
import { platoReviewHints, platoView } from '../logic/plato.js';
import { evaluateVvt } from '../logic/vvtScoring.js';
import { renderIntegratedAnalyses, renderFocusedFollowup, renderGaiaDr3Review, renderGaiaCompanionReview, renderNativeReview, renderHzFollowup, renderHzDeep } from './integratedAnalyses.js';
import { renderCatalogueStatus } from './catalogueStatus.js';

export function candidateChip(candidate) {
  return `<button class="chip" type="button" data-stat-tic="${candidate.tic}">TIC ${candidate.tic} · ${formatMaybe(candidate.evidenceScore, 0)}</button>`;
}

export function candidateGroupLabel(candidate) {
  if (isSpcPrepCandidate(candidate)) return tr("SPC Prep (gelb)", "SPC Prep (yellow)", "SPC Prep (jaune)");
  return colorName(candidate);
}

function renderExecutiveSummary(candidate) {
  const items = [];
  const fd = computeFinalDecision(candidate);

  if (isHabitableZoneCandidate(candidate)) items.push({ type: "good", text: tr(`HZ-Kandidat (${candidate.hz})`, `HZ candidate (${candidate.hz})`, `Candidat HZ (${candidate.hz})`) });
  if (isHzPeriodUncertain(candidate)) items.push({ type: "warn", text: hzUncertaintyNote() });
  platoReviewHints(candidate).forEach((text) => items.push({ type: "warn", text }));
  if (candidate.distance) items.push({ type: "good", text: tr(`${candidate.distance} Lichtjahre`, `${candidate.distance} light-years`, `${candidate.distance} années-lumière`) });
  if (candidate.snr) items.push({ type: "good", text: `SNR ${formatFloat(candidate.snr, 1)}` });
  if (candidate.visibleTransits) items.push({ type: "good", text: tr(`${candidate.visibleTransits} sichtbare Transits`, `${candidate.visibleTransits} visible transits`, `${candidate.visibleTransits} transits visibles`) });
  if (isHabitableZoneCandidate(candidate)) items.push({ type: "good", text: tr("HZ-Fokus-Kandidat", "HZ focus candidate", "Candidat focus HZ") });
  if (candidate.evidenceScore >= 80) items.push({ type: "good", text: tr(`Gesamtbewertung ${formatFloat(candidate.evidenceScore, 0)}/100 — hohe Priorität`, `Overall score ${formatFloat(candidate.evidenceScore, 0)}/100 — high priority`, `Évaluation globale ${formatFloat(candidate.evidenceScore, 0)}/100 — priorité élevée`) });

  if (fd && fd.check_tree) {
    fd.check_tree.forEach((check) => {
      if (check.status === "warning") items.push({ type: "warn", text: localizeText(check.reason) || checkLabel(check.name) });
      if (check.status === "failed") items.push({ type: "bad", text: localizeText(check.reason) || checkLabel(check.name) });
    });
  }
  if (fd && fd.blockers) {
    fd.blockers.forEach((b) => items.push({ type: "warn", text: localizeText(b) }));
  }

  if (!items.length) return "";

  const icons = { good: "✓", warn: "⚠", bad: "✗" };
  return `
    <div class="executive-summary">
      ${items.map((item) => `
        <div class="executive-item executive-${item.type}">
          <span class="executive-icon">${icons[item.type]}</span>
          <span>${item.text}</span>
        </div>
      `).join("")}
    </div>
  `;
}

function renderActionCard(candidate) {
  const fd = computeFinalDecision(candidate);
  const evidence = candidate.evidenceScore || 0;

  let priorityLevel = "low";
  let priorityLabel = tr("Niedrig", "Low", "Faible");
  if (evidence >= 80 || (candidate.color === "green" && isHabitableZoneCandidate(candidate))) {
    priorityLevel = "high";
    priorityLabel = tr("Hoch", "High", "Élevée");
  } else if (evidence >= 50 || candidate.color === "green") {
    priorityLevel = "medium";
    priorityLabel = tr("Mittel", "Medium", "Moyenne");
  }

  const tasks = [];
  const nextStep = localizeText(candidate.nextStep);
  const decisionReason = localizeText(candidate.decisionReason);
  if (nextStep) tasks.push(nextStep);
  if (decisionReason && !tasks.includes(decisionReason)) tasks.push(decisionReason);
  if (fd) {
    if (fd.next_action) tasks.push(localizeText(fd.next_action));
    if (fd.blockers) fd.blockers.forEach((b) => { const text = localizeText(b); if (!tasks.includes(text)) tasks.push(text); });
    if (fd.check_tree) {
      fd.check_tree.forEach((check) => {
        if (check.status === "warning" || check.status === "failed") {
          const label = check.reason ? `${checkLabel(check.name)}: ${localizeText(check.reason)}` : checkLabel(check.name);
          if (!tasks.includes(label)) tasks.push(label);
        }
      });
    }
  }

  const reasonParts = [];
  if (fd && fd.reason) reasonParts.push(localizeText(fd.reason));
  const candidateReason = localizeText(candidate.reason);
  if (candidateReason && !reasonParts.includes(candidateReason)) reasonParts.push(candidateReason);

  const signalText = fd ? `${tr("Signal", "Signal", "Signal")}: ${qualityLabel(fd.signal_quality)}` : "";
  const dataText = fd ? `${tr("Daten", "Data", "Données")}: ${qualityLabel(fd.data_quality)}` : "";
  const reasonText = reasonParts.length ? reasonParts.join(" · ") : "";

  return `
    <div class="action-card">
      <div class="action-card-header">
        <strong>${tr("Nächste Aktion", "Next action", "Prochaine action")}</strong>
        <span class="action-priority priority-${priorityLevel}">${priorityLabel}</span>
      </div>
      ${tasks.length ? `<div class="action-tasks">${tasks.map((t) => `<div class="action-task">• ${t}</div>`).join("")}</div>` : ""}
      <div class="action-meta">
        ${signalText ? `<span>${signalText}</span>` : ""}
        ${dataText ? `<span>${dataText}</span>` : ""}
      </div>
      ${reasonText ? `<div class="action-reason">${reasonText}</div>` : ""}
    </div>
  `;
}

function qualityLabel(value) {
  const labels = {
    weak: tr("schwach", "weak", "faible"),
    medium: tr("mittel", "medium", "moyen"),
    strong: tr("stark", "strong", "fort"),
    low: tr("gering", "low", "faible"),
    sufficient: tr("ausreichend", "sufficient", "suffisant"),
    high: tr("hoch", "high", "élevé")
  };
  return labels[value] || value || "?";
}

function compactStatus(candidate) {
  return candidateLabel(candidate) || candidate.matrixClass || candidate.matrixStatus || candidate.status || "-";
}

function nextActionText(candidate) {
  const fd = computeFinalDecision(candidate);
  return localizeText(fd?.suggestedAction) || localizeText(candidate.nextStep) || localizeText(candidate.decisionReason) || tr("Kandidat prüfen", "Review candidate", "Examiner le candidat");
}

function progressStatus(status) {
  const value = String(status || "").toUpperCase();
  if (["PASS", "PASSED", "SUPPORTS", "CLEAN", "LOW_RISK", "OK", "NO_KNOWN_MATCH", "NO_LOCAL_BLEND_FLAG", "SHAPE_CLEAR", "STABLE"].includes(value)) return "pass";
  if (["FAIL", "FAILED", "RED_FP", "FALSE_POSITIVE", "KNOWN_FP_OR_EB", "POSSIBLE_BLEND", "RUWE_ELEVATED", "DUPLICATED_SOURCE", "UNSTABLE"].includes(value)) return "fail";
  if (["LOCKED", "NO_TESS_DATA", "WAIT_FOR_TESS", "NOT_AVAILABLE", "NOT_CHECKED", "NOT_COMPUTED"].includes(value)) return "locked";
  return "review";
}

function renderCandidateSummaryHeader(candidate) {
  const evidence = candidate.evidenceScore !== null && candidate.evidenceScore !== undefined ? formatFloat(candidate.evidenceScore, 0) : "-";
  const visible = candidate.matrixVisibleTransits ?? candidate.visibleTransits ?? "-";
  const total = candidate.matrixTransits ?? candidate.transits ?? "-";
  const summaryItems = [
    [tr("Lokale Prüfung", "Local check", "Vérification locale"), compactStatus(candidate)],
    [tr("Distanz", "Distance", "Distance"), candidate.distance ? `${candidate.distance} ly` : "-"],
    ["SNR", candidate.snr ? formatFloat(candidate.snr, 1) : "-"],
    [tr("Gesamtbewertung /100", "Overall score /100", "Évaluation globale /100"), evidence],
    [tr("Sichtbare Transits", "Visible transits", "Transits visibles"), `${visible}/${total}`],
    [tr("Nächste Aktion", "Next action", "Prochaine action"), nextActionText(candidate)]
  ];
  const rv = rvFeasibilityView(candidate);
  if (rv) summaryItems.push([tr("RV-Machbarkeit (Vorhersage)", "RV feasibility (predicted)", "Faisabilité VR (prédiction)"), `<span class="rv-badge ${rv.className}" title="${rv.title}">${rv.summary}</span>`]);
  const earth = earthSimilarityView(candidate);
  if (earth && earth.status !== "NOT_APPLICABLE") {
    summaryItems.push([tr("Erdähnlichkeit (falls Planet)", "Earth similarity (if planet)", "Similarité terrestre (si planète)"), `<span class="earth-badge ${earth.className}" title="${earth.title}">${earth.label}${earth.esi !== null ? ` · ESI ${earth.esiText}` : ""}</span>`]);
    summaryItems.push([tr("Einstrahlung", "Insolation", "Insolation"), earth.insolationText]);
    summaryItems.push([tr("Gleichgewichtstemperatur", "Equilibrium temperature", "Température d’équilibre"), earth.teqText]);
  }
  const single = singleTransitView(candidate);
  if (single) {
    summaryItems.push([tr("Einzeltransit-Suche", "Single-transit search", "Recherche de transits uniques"), `<span class="single-badge ${single.className}" title="${single.title}">${single.summary}</span>`]);
    if (single.eventText) summaryItems.push([tr("Stärkstes Event", "Strongest event", "Événement le plus fort"), single.eventText]);
  }
  const gaia = gaiaReleaseView(candidate);
  if (gaia) {
    summaryItems.push(["Gaia DR3 | DR4", `${gaia.dr3Label} | ${gaia.dr4Label}`]);
    summaryItems.push([tr("Gaia-Abgleich", "Gaia comparison", "Comparaison Gaia"), `<span class="gaia-badge ${gaia.className}" title="${gaia.title}">${[gaia.label, ...gaia.flags].join(" · ")}</span>`]);
  }
  const plato = platoView(candidate);
  if (plato) {
    summaryItems.push(["PLATO", `<span class="plato-badge ${plato.className}" title="${plato.title}">${plato.summary}</span>`]);
    if (plato.earthText || plato.flags.length) summaryItems.push([tr("PLATO-Prognose", "PLATO forecast", "Prévision PLATO"), [plato.earthText, ...plato.flags].filter(Boolean).join(" · ")]);
  }
  const measured = rvMeasurementLabel(candidate);
  if (measured) summaryItems.push([tr("RV-Messung", "RV measurement", "Mesure VR"), measured]);
  return `
    <section class="candidate-summary-header">
      <div class="candidate-summary-main">
        <span>${tr("Objekt", "Object", "Objet")}</span>
        <strong>TIC ${candidate.tic}</strong>
      </div>
      <div class="candidate-summary-grid">
        ${summaryItems.map(([label, value]) => `
          <div class="candidate-summary-item">
            <span>${label}</span>
            <strong>${value}</strong>
          </div>
        `).join("")}
      </div>
    </section>
  `;
}

function checkFromTree(fd, name) {
  const item = (fd?.check_tree || []).find((check) => check.name === name);
  if (!item) return { status: "locked", reason: tr("nicht verfügbar", "not available", "non disponible") };
  return { status: item.status === "passed" ? "pass" : (item.status === "failed" ? "fail" : "review"), reason: localizeText(item.reason) || "" };
}

function renderVettingProgressTree(candidate) {
  const fd = computeFinalDecision(candidate);
  const mmClean = candidate.multiMethodCleanForExofop ?? candidate.multi_method_clean_for_exofop;
  const vvt = candidate.vvtStatus ? candidate : evaluateVvt(candidate);
  const vvtProgress = vvt.vvtStatus === "EXOFOP_READY"
    ? "pass"
    : (vvt.vvtStatus === "BLOCKED" ? "fail" : "review");
  const steps = [
    [checkLabel("Signal Detection"), checkFromTree(fd, "Signal Detection")],
    [tr("Datenqualität", "Data quality", "Qualité des données"), checkFromTree(fd, "TESS Data")],
    [tr("Transitform", "Transit shape", "Forme du transit"), { status: progressStatus(candidate.transitShape || candidate.transit_shape), reason: candidate.transitShape || candidate.transit_shape || "-" }],
    [tr("Einzeltransit-Prüfung", "Single transit review", "Examen des transits individuels"), { status: progressStatus(candidate.individualTransitStatus || candidate.individual_transit_status || candidate.singleTransitStatus), reason: candidate.individualTransitStatus || candidate.singleTransitStatus || tr("ausstehend", "pending", "en attente") }],
    ["Odd/Even", { status: progressStatus(candidate.oddEvenResult), reason: candidate.oddEvenResult || "-" }],
    ["SAP vs PDCSAP", { status: progressStatus(candidate.sapPdcsapMatch), reason: candidate.sapPdcsapMatch || "-" }],
    [tr("Aktivität", "Activity", "Activité"), { status: progressStatus(candidate.variabilityStatus || candidate.variability_status || candidate.rotationRisk), reason: candidate.variabilityStatus || candidate.rotationRisk || "-" }],
    [tr("Blend-Prüfung", "Blend check", "Contrôle de blend"), { status: progressStatus(candidate.blendStatus || candidate.blend_status), reason: candidate.blendStatus || candidate.blend_status || "-" }],
    [tr("Multi-Methoden-Evidenz", "Multi-method evidence", "Preuves multi-méthodes"), { status: (candidate.multiMethodScore ?? candidate.multi_method_score ?? 0) >= 65 ? "pass" : "review", reason: `Score ${candidate.multiMethodScore ?? candidate.multi_method_score ?? "-"}/100` }],
    ["VVT", { status: vvtProgress, reason: `${vvt.vvtStatus || "NEEDS_REVIEW"} · Score ${vvt.vvtScore ?? "-"}/100` }],
    [tr("ExoFOP-bereit", "ExoFOP ready", "Prêt pour ExoFOP"), { status: vvt.vvtStatus === "EXOFOP_READY" ? "pass" : "locked", reason: vvt.vvtStatus === "EXOFOP_READY" ? tr("VVT bestanden", "VVT cleared", "VVT validé") : (vvt.vvtBlockingIssues || []).map(localizeText).join(" · ") || (mmClean ? tr("Kernprüfungen sauber", "core checks clean", "contrôles principaux sans problème") : tr("durch offene Prüfungen blockiert", "blocked by open checks", "bloqué par des contrôles ouverts")) }]
  ];
  return `
    <section class="vetting-progress-panel">
      <div class="section-title-row">
        <strong>${tr("Vetting-Fortschritt", "Vetting progress tree", "Progression du vetting")}</strong>
        <span>PASS / REVIEW / FAIL / LOCKED</span>
      </div>
      <div class="vetting-progress-grid">
        ${steps.map(([label, item]) => `
          <article class="vetting-step status-${item.status}">
            <span>${item.status.toUpperCase()}</span>
            <strong>${label}</strong>
            <p>${item.reason || "-"}</p>
          </article>
        `).join("")}
      </div>
    </section>
  `;
}

function renderBlockingIssuesPanel(candidate) {
  const fd = computeFinalDecision(candidate);
  const blockers = [];
  (fd?.blockers || []).forEach((item) => blockers.push(localizeText(item)));
  const flagRows = candidate.methodEvidenceFlags || candidate.method_evidence_flags || [];
  flagRows.forEach((flag) => {
    if (flag.effect === "weaken" || flag.status === "BLOCKED") blockers.push(localizeText(flag.reason) || flag.status);
  });
  [
    [tr("Aktivität unklar", "Activity unclear", "Activité incertaine"), candidate.variabilityStatus || candidate.variability_status],
    [tr("Blend-Prüfung ausstehend", "Blend check pending", "Contrôle de blend en attente"), candidate.blendStatus || candidate.blend_status],
    [tr("Variabilität ungeklärt", "Variability unresolved", "Variabilité non résolue"), candidate.variabilityStatus || candidate.variability_status],
    [tr("VVT nicht abgeschlossen", "VVT not completed", "VVT non terminé"), "LOCKED"]
  ].forEach(([label, status]) => {
    const value = String(status || "").toUpperCase();
    if (!/CLEAN|SUPPORTS|NO_LOCAL_BLEND_FLAG/.test(value)) blockers.push(label);
  });
  const unique = [...new Set(blockers.filter(Boolean))].slice(0, 8);
  return `
    <section class="blocking-issues-panel">
      <div class="section-title-row">
        <strong>${tr("Warum ist dieser Kandidat NICHT EXOFOP_READY?", "Why is this candidate NOT EXOFOP_READY?", "Pourquoi ce candidat n’est-il PAS EXOFOP_READY ?")}</strong>
        <span>${(candidate.multiMethodCleanForExofop ?? candidate.multi_method_clean_for_exofop) ? tr("Kernprüfungen sauber", "Core checks clean", "Contrôles principaux sans problème") : tr("Offene Prüfpunkte", "Open review items", "Points d’examen ouverts")}</span>
      </div>
      ${unique.length ? `<div class="blocking-list">${unique.map((item) => `<div class="blocking-item">${item}</div>`).join("")}</div>` : `<div class="notice">${tr("Keine blockierenden Punkte im aktuellen Dashboard-Datensatz.", "No blocking items in the current dashboard data.", "Aucun point bloquant dans les données actuelles du tableau de bord.")}</div>`}
    </section>
  `;
}

export function renderSelected() {
  const candidate = state.selectedCandidate || state.selected;
  if (!candidate) {
    if (els.selectedCardTitle) els.selectedCardTitle.textContent = tr("Bitte Kandidaten auswählen", "Please select a candidate", "Veuillez sélectionner un candidat");
    if (els.selectedCardTic) els.selectedCardTic.textContent = "";
    if (els.selectedCard) {
      els.selectedCard.innerHTML = `
        <div class="notice">
          ${tr("Bitte einen Kandidaten auswählen, um Bericht, wissenschaftliche Evidenz, Transit-Informationen und Vetting-Details zu sehen.", "Select a candidate to see its report, scientific evidence, transit information and vetting details.", "Sélectionnez un candidat pour voir son rapport, les preuves scientifiques, les informations de transit et les détails du vetting.")}
        </div>
      `;
    }
    return;
  }
  state.selected = candidate;
  state.selectedCandidate = candidate;
  state.activeCandidateId = candidate.tic;
  if (candidate.investigationStatus === 'COMPLETED_CONFIRMED') {
    if (els.selectedCardTitle) els.selectedCardTitle.textContent = `TIC ${candidate.tic} · ${tr("bestätigt", "confirmed", "confirmé")}`;
    if (els.selectedCardTic) els.selectedCardTic.textContent = tr('100 Evidenz · abgeschlossen', '100 evidence · closed', '100 de preuve · clôturé');
    if (els.selectedCard) els.selectedCard.innerHTML = `<span class="pill darkgreen">${tr("Bestätigt · abgeschlossen", "Confirmed · closed", "Confirmé · clôturé")}</span>${renderCatalogueStatus(candidate)}${renderNativeReview(candidate)}`;
    return;
  }
  const detailLoadError = candidate._detailLoadError;
  const evidence = candidate.evidenceScore !== null && candidate.evidenceScore !== undefined ? formatFloat(candidate.evidenceScore, 0) : "-";
  const hzLabel = hzDisplayLabel(candidate);
  const distLabel = candidate.distance ? `${candidate.distance} ly` : "-";
  const snrLabel = candidate.snr ? formatFloat(candidate.snr, 1) : "-";
  const periodLabel = candidate.period ? `${formatFloat(candidate.period, 4)} d` : "-";
  const raText = Number.isFinite(Number(candidate.raDeg)) ? `${formatFloat(candidate.raDeg, 5)}°` : "-";
  const decText = Number.isFinite(Number(candidate.decDeg)) ? `${formatFloat(candidate.decDeg, 5)}°` : "-";
  const localizedBaseColor = localizedBaseColorLabel(candidate);
  const displayLabels = candidate.displayLabels || [];
  const chips = [
    `<span class="chip ${candidate.color}">${localizedBaseColor}</span>`,
    isHabitableZoneCandidate(candidate) ? `<span class="chip violet">${t("chip_violet_hz")}</span>` : "",
    isHabitableZoneCandidate(candidate) ? `<span class="chip">${hzLabel}</span>` : "",
    ...displayLabels.map((label) => `<span class="chip ${candidateVisualClass(candidate)}">${label}</span>`),
    candidate.matrixStatus && !displayLabels.includes(candidate.matrixStatus) ? `<span class="chip ${candidateVisualClass(candidate)}">${t("chip_matrix_prefix", { value: candidate.matrixStatus })}</span>` : "",
    candidate.lightcurveImg ? `<span class="chip">${t("chip_curve_available")}</span>` : ""
  ].filter(Boolean).join("");

  if (els.selectedCardTitle) {
    els.selectedCardTitle.textContent = `TIC ${candidate.tic}`;
  }
  if (els.selectedCardTic) {
    const meta = [];
    meta.push(`${tr("Gesamt", "Overall", "Global")} ${evidence}/100`);
    if (isHabitableZoneCandidate(candidate)) meta.push(hzLabel);
    meta.push(distLabel);
    els.selectedCardTic.textContent = meta.join(" · ");
  }

  els.selectedCard.innerHTML = `
    ${detailLoadError ? `
      <div class="notice error-notice">
        <strong>${tr("Detaildaten konnten nicht geladen werden.", "Detail data could not be loaded.", "Les données détaillées n’ont pas pu être chargées.")}</strong>
        <span>${detailLoadError.message || tr("Die Detaildatei fehlt oder ist nicht erreichbar.", "The detail file is missing or unreachable.", "Le fichier de détails est manquant ou inaccessible.")}</span>
        ${detailLoadError.detail ? `<small>${detailLoadError.detail}</small>` : ""}
      </div>
    ` : ""}
    ${renderCandidateSummaryHeader(candidate)}
    ${renderCatalogueStatus(candidate)}
    ${renderFocusedFollowup(candidate)}
    ${renderGaiaDr3Review(candidate)}
    ${renderNativeReview(candidate)}
    ${renderGaiaCompanionReview(candidate)}
    ${renderHzFollowup(candidate)}
    ${renderHzDeep(candidate)}
    ${renderIntegratedAnalyses(candidate)}
    ${renderVettingProgressTree(candidate)}
    ${renderBlockingIssuesPanel(candidate)}
    ${renderNewFdPanel(candidate)}
    ${renderExecutiveSummary(candidate)}
    <div class="chips">${chips}</div>
    <div class="selected-quick-metrics">
      <span class="pill ${colorClass(candidate)}">${candidateGroupLabel(candidate)}</span>
      <span class="pill">${tr("Gesamt", "Overall", "Global")} ${evidence}/100</span>
      ${isHabitableZoneCandidate(candidate) ? `<span class="pill hz-pill">${hzLabel}</span>` : ""}
      <span class="pill">${distLabel}</span>
      <span class="pill">SNR ${snrLabel}</span>
    </div>
    ${renderActionCard(candidate)}
    <div class="details-grid compact">
      <div class="detail"><span>${t("detail_distance")}</span><strong>${distLabel}</strong></div>
      <div class="detail"><span>${t("detail_period")}</span><strong>${periodLabel}</strong></div>
      <div class="detail"><span>${t("detail_snr")}</span><strong>${snrLabel}</strong></div>
      <div class="detail"><span>${t("detail_transits_visible")}</span><strong>${candidate.visibleTransits}/${candidate.transits}</strong></div>
      <div class="detail"><span>${t("detail_radius")}</span><strong>${candidate.radius || "-"} R_E</strong></div>
      <div class="detail"><span>${t("detail_ra")}</span><strong>${raText}</strong></div>
      <div class="detail"><span>${t("detail_dec")}</span><strong>${decText}</strong></div>
      <div class="detail"><span>${tr("Sektoren", "Sectors", "Secteurs")}</span><strong>${candidate.observedSectorCount || "-"}</strong></div>
    </div>
    <div class="notice">
      <strong>${tr("Ordner", "Folder", "Dossier")}:</strong> ${candidate.folder || "-"}
    </div>
  `;
  initPanelListeners(els.selectedCard);
}

export function renderYellowReasonPanel() {
  const selected = state.selectedCandidate || state.selected;
  if (!selected) {
    els.yellowSelectedReason.innerHTML = `<p>${tr("Bitte Kandidaten auswählen.", "Please select a candidate.", "Veuillez sélectionner un candidat.")}</p>`;
    return;
  }
  const summary = localizeText(selected.yellowSummary) || (
    selected.color === "yellow" || (selected.reasonTags || []).some((tag) => tag.startsWith("Y_"))
      ? t("yellow_summary_default")
      : t("yellow_summary_not_yellow")
  );
  els.yellowSelectedReason.innerHTML = `
    <p>${summary}</p>
    <div><strong>${t("followup_label")}:</strong> ${formatMaybe(selected.followupStrength)}</div>
    <div><strong>${t("reason_tags_label")}:</strong>${reasonTagList(selected.reasonTags || [])}</div>
    <div><strong>${t("next_check_label")}:</strong>${nextCheckList(selected.nextChecks || [])}</div>
    <div class="notice matrix-note"><strong>${t("why_label")}</strong><span>${formatMaybe(localizeText(selected.decisionReason), localizeText(selected.reason))}</span></div>
  `;
}
