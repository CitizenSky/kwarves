import { isAdminLoggedIn, state } from '../state.js';
import { t, tr, formatMaybe, formatFloat } from '../i18n.js';
import { liveSectorDot } from '../logic/liveSector.js';
import { renderEvidenceCalibration } from '../logic/evidenceCalibration.js';
import { els, data, isSpcPrepCandidate, colorName, localizedBaseColorLabel, candidateVisualClass, colorClass, publicCandidatePool, publicVisibleCandidates, top20Candidates, reasonTagList, nextCheckList, formatNumber, formatDate, formatSectorList, candidateLabel, isHabitableZoneCandidate } from '../dataLoader.js';
import { renderFinalDecisionPanel as renderNewFdPanel, initPanelListeners } from './finalDecisionPanel.js';
import { computeFinalDecision } from '../logic/finalDecision.js';
import { checkLabel, localizeText } from '../logic/displayText.js';
import { daceRvView, rvFeasibilityView, rvInstrumentsView, rvMeasurementLabel } from '../logic/rvFeasibility.js';
import { earthSimilarityView, hzAssessmentLine, hzBorderlineNote, hzDisplayLabel, hzParameterNote, hzPriorityNote, hzUncertaintyNote, isHzPeriodUncertain } from '../logic/earthSimilarity.js';
import { isHzBorderline } from '../logic/habitableZone.js';
import { MANUAL_TILES, isPending, manualTileOf, tileLabel } from '../logic/manualTiles.js';
import { githubToken } from '../logic/githubSave.js';

import { singleTransitView } from '../logic/singleTransit.js';
import { statusHtml, statusText, reviewStateText, reviewStateHelp } from '../logic/statusLabels.js';
import { worklistRank } from '../logic/worklist.js';
import { ffiCheckView } from '../logic/ffiCheck.js';
import { gaiaReleaseView } from '../logic/gaiaReleases.js';
import { platoReviewHints, platoView } from '../logic/plato.js';
import { evaluateVvt } from '../logic/vvtScoring.js';
import { renderIntegratedAnalyses, renderFocusedFollowup, renderGaiaDr3Review, renderGaiaCompanionReview, renderNativeReview, renderHzFollowup, renderHzDeep, escapeAnalysisText } from './integratedAnalyses.js';
import { renderCatalogueStatus } from './catalogueStatus.js';

export function candidateChip(candidate) {
  return `<button class="chip" type="button" data-stat-tic="${candidate.tic}">TIC ${candidate.tic} · ${formatMaybe(candidate.evidenceScore, 0)}</button>`;
}

export function candidateGroupLabel(candidate) {
  if (isSpcPrepCandidate(candidate)) return tr("SPC Prep (gelb)", "SPC Prep (yellow)", "SPC Prep (jaune)");
  return colorName(candidate);
}

// Manual tile of the candidate: a badge for everybody, the dropdown only in admin mode (saving needs the
// owner's GitHub token, see logic/githubSave.js).
function renderManualTileControl(candidate) {
  const current = manualTileOf(candidate.tic);
  const tile = MANUAL_TILES.find((t) => t.id === current);
  const badge = tile ? `<span class="pill manual-tile-pill" style="--tile:${tile.color}">${tileLabel(tile)}${isPending(candidate.tic) ? " · " + tr("wird veröffentlicht", "being published", "en publication") : ""}</span>` : "";
  // shown in admin mode or in the owner's browser (GitHub token stored there); visitors see only the badge
  if (!isAdminLoggedIn() && !githubToken()) return badge ? `<div class="manual-tile-row">${badge}</div>` : "";
  const options = [`<option value="">${tr("– keine Kachel –", "– no tile –", "– aucune tuile –")}</option>`,
    ...MANUAL_TILES.map((t) => `<option value="${t.id}"${t.id === current ? " selected" : ""}>${tileLabel(t)}</option>`)].join("");
  return `<div class="manual-tile-row"><label>${tr("Manuelle Kachel", "Manual tile", "Tuile manuelle")}
    <select data-manual-tile-tic="${Number(candidate.tic)}">${options}</select></label>${badge}</div>`;
}

function executiveItems(candidate) {
  const items = [];
  const fd = computeFinalDecision(candidate);

  if (isHabitableZoneCandidate(candidate)) items.push({ type: "good", text: tr(`HZ-Kandidat (${statusText(candidate.hz)})`, `HZ candidate (${statusText(candidate.hz)})`, `Candidat HZ (${statusText(candidate.hz)})`) });
  if (isHzPeriodUncertain(candidate)) items.push({ type: "warn", text: hzUncertaintyNote() });
  if (hzBorderlineNote(candidate)) items.push({ type: "warn", text: hzBorderlineNote(candidate) });
  if (hzParameterNote(candidate)) items.push({ type: "warn", text: hzParameterNote(candidate) });
  if (hzPriorityNote(candidate)) items.push({ type: "good", text: hzPriorityNote(candidate) });
  if (hzAssessmentLine(candidate) && (isHabitableZoneCandidate(candidate) || isHzBorderline(candidate))) items.push({ type: "good", text: hzAssessmentLine(candidate) });
  const ffi = ffiCheckView(candidate);
  if (ffi?.contradicts) items.push({ type: "bad", text: `${ffi.label}: ${ffi.details.join(" · ")}` });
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
  return items;
}

export function renderExecutiveSummary(candidate) {
  const items = executiveItems(candidate);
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

function actionModel(candidate) {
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
  return { priorityLevel, priorityLabel, tasks, signalText, dataText, reasonText };
}

export function renderActionCard(candidate) {
  const { priorityLevel, priorityLabel, tasks, signalText, dataText, reasonText } = actionModel(candidate);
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
  return statusHtml(candidateLabel(candidate) || candidate.matrixClass || candidate.matrixStatus || candidate.status) || "-";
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

const SECTION_STATE_KEY = "kwarves_card_sections_v1";

function sectionState() {
  try {
    return JSON.parse(sessionStorage.getItem(SECTION_STATE_KEY) || "{}");
  } catch (_) {
    return {};
  }
}

// Remember which card sections are open while switching between candidates.
if (typeof document !== "undefined") {
  document.addEventListener("toggle", (event) => {
    const node = event.target;
    if (!node?.matches?.("details.card-section[data-section]")) return;
    try {
      const state = sectionState();
      state[node.dataset.section] = node.open;
      sessionStorage.setItem(SECTION_STATE_KEY, JSON.stringify(state));
    } catch (_) {}
  }, true);
}

export function cardSection(key, title, summary, html, openByDefault = false) {
  if (!html || !String(html).trim()) return "";
  const remembered = sectionState()[key];
  const open = remembered === undefined ? openByDefault : remembered;
  return `
    <details class="card-section" data-section="${key}" ${open ? "open" : ""}>
      <summary><strong>${title}</strong>${summary ? `<span class="card-section-hint">${summary}</span>` : ""}</summary>
      <div class="card-section-body">${html}</div>
    </details>
  `;
}

function renderCandidateSummaryHeader(candidate) {
  const evidence = candidate.evidenceScore !== null && candidate.evidenceScore !== undefined ? formatFloat(candidate.evidenceScore, 0) : "-";
  const visible = candidate.matrixVisibleTransits ?? candidate.visibleTransits ?? "-";
  const total = candidate.matrixTransits ?? candidate.transits ?? "-";
  const action = actionModel(candidate);
  const summaryItems = [
    [tr("Lokale Prüfung", "Local check", "Vérification locale"), compactStatus(candidate)],
    [tr("Gesamt /100", "Overall /100", "Global /100"), Number.isFinite(Number(candidate.localSignalScore)) && candidate.localSignalScore !== null && Number(candidate.localSignalScore) !== Number(candidate.evidenceScore)
      ? `${evidence} <small title="${tr("Reiner lokaler Signal-Score; die Gesamtbewertung zieht offene Validierungen ab", "Pure local signal score; the overall score deducts open validations", "Score de signal local pur ; l’évaluation globale déduit les validations ouvertes")}">· Signal ${formatFloat(candidate.localSignalScore, 0)}</small>`
      : evidence],
    ["HZ", hzDisplayLabel(candidate)],
    [tr("Distanz", "Distance", "Distance"), candidate.distance ? `${candidate.distance} ly` : "-"],
    [tr("Periode", "Period", "Période"), candidate.period ? `${formatFloat(candidate.period, 4)} d` : "-"],
    [tr("Radius", "Radius", "Rayon"), candidate.radius ? `${candidate.radius} R⊕` : "-"],
    ["SNR", candidate.snr ? formatFloat(candidate.snr, 1) : "-"],
    // expected SNR from the star's own noise (CDPP), transit depth, duration and transit count
    [tr("SNR erwartet", "SNR expected", "SNR attendu"), Number.isFinite(Number(candidate.snrExpected)) && candidate.snrExpected !== null
      ? `${formatFloat(candidate.snrExpected, 1)} <small title="${tr("Aus CDPP, Tiefe, Dauer und Zahl der Transits. Liegt das gemessene SNR weit darüber, ist eher Systematik im Spiel.", "From CDPP, depth, duration and number of transits. A measured SNR far above it points to systematics.", "D’après le CDPP, la profondeur, la durée et le nombre de transits. Un SNR mesuré bien plus élevé indique plutôt des systématiques.")}">ⓘ</small>` : "-"],
    ["Tmag", Number.isFinite(Number(candidate.tmag)) && candidate.tmag !== null ? formatFloat(candidate.tmag, 2) : "-"],
    [tr("CDPP (1 h)", "CDPP (1 h)", "CDPP (1 h)"), Number.isFinite(Number(candidate.cdpp1hPpm)) && candidate.cdpp1hPpm !== null
      ? `${formatFloat(candidate.cdpp1hPpm, 0)} ppm${candidate.photometryNoise?.cdppDerived ? ` <small>${tr("(teils aus 2 h)", "(partly from 2 h)", "(en partie depuis 2 h)")}</small>` : ""}` : "-"],
    [tr("Sichtbare Transits", "Visible transits", "Transits visibles"), `${visible}/${total}`],
    [tr("Sektoren", "Sectors", "Secteurs"), candidate.observedSectorCount || "-"]
  ];
  const quality = [action.signalText, action.dataText].filter(Boolean).join(" · ");
  return `
    <section class="candidate-summary-header">
      <div class="candidate-summary-grid">
        ${summaryItems.map(([label, value]) => `
          <div class="candidate-summary-item">
            <span>${label}</span>
            <strong>${value}</strong>
          </div>
        `).join("")}
      </div>
      <div class="next-action-line">
        <span class="action-priority priority-${action.priorityLevel}">${action.priorityLabel}</span>
        <strong>${tr("Nächste Aktion", "Next action", "Prochaine action")}:</strong>
        <span>${nextActionText(candidate)}</span>
        ${recheckHint(candidate) ? `<small>${tr("TESS", "TESS", "TESS")}: ${recheckHint(candidate)}</small>` : ""}
        ${quality ? `<small>${quality}</small>` : ""}
      </div>
      ${renderWorklistLine(candidate)}
    </section>
  `;
}

function renderWorklistLine(candidate) {
  const ranked = worklistRank(candidate);
  if (!ranked) return "";
  return `
    <div class="worklist-line">
      <span class="rank-badge">#${ranked.rank}</span>
      <strong>${tr("Top 20 als Nächstes", "Top 20 next up", "Top 20 à traiter")}</strong>
      <span class="muted">${ranked.score} ${tr("Punkte", "points", "points")}</span>
      <span>${ranked.reasons.slice(0, 4).join(" · ")}</span>
      ${ranked.warnings.length ? `<span class="worklist-warn">⚠ ${ranked.warnings.join(" · ")}</span>` : ""}
      <small>${tr("Nächster Schritt", "Next step", "Prochaine étape")}: ${ranked.nextStep} · ${tr("Rangfolge, keine Evidenz", "ranking, not evidence", "classement, pas une preuve")}</small>
    </div>
  `;
}

// What the TESS schedule means for this candidate right now.
function recheckHint(candidate) {
  const details = candidate.plannedSectorDetails || [];
  const bySector = (sector) => details.find((row) => Number(row.sector) === Number(sector));
  switch (candidate.recheckStatus) {
    case "LIVE_NOW":
      return tr(`S${candidate.currentSector} läuft gerade, Daten etwa ab ${formatDate(candidate.estimatedDataAvailable)}`, `S${candidate.currentSector} is running, data from about ${formatDate(candidate.estimatedDataAvailable)}`, `S${candidate.currentSector} en cours, données vers le ${formatDate(candidate.estimatedDataAvailable)}`);
    case "WAITING_DATA":
      return tr(`neue Daten etwa ab ${formatDate(candidate.estimatedDataAvailable)}`, `new data from about ${formatDate(candidate.estimatedDataAvailable)}`, `nouvelles données vers le ${formatDate(candidate.estimatedDataAvailable)}`);
    case "FFI_DATA_AVAILABLE":
      return tr(`nur Vollbild-Daten (FFI) aus ${formatSectorList(candidate.ffiOnlySectors || [])}, noch nicht ausgewertet`, `full-frame data only (FFI) from ${formatSectorList(candidate.ffiOnlySectors || [])}, not analysed yet`, `seulement des images plein champ (FFI) de ${formatSectorList(candidate.ffiOnlySectors || [])}, pas encore analysées`);
    case "UPCOMING": {
      const next = bySector(candidate.nextPlannedSector);
      return tr(`nächster Sektor S${candidate.nextPlannedSector}${next ? ` ab ${formatDate(next.start)}` : ""}`, `next sector S${candidate.nextPlannedSector}${next ? ` from ${formatDate(next.start)}` : ""}`, `prochain secteur S${candidate.nextPlannedSector}${next ? ` dès le ${formatDate(next.start)}` : ""}`);
    }
    case "NO_PLANNED_RECHECK":
      return tr("kein weiterer TESS-Sektor bekannt", "no further TESS sector known", "aucun autre secteur TESS connu");
    default:
      return "";
  }
}

// Compact context tiles; full explanations stay in the tooltips.
function renderContextStrip(candidate) {
  const tiles = [];
  const earth = earthSimilarityView(candidate);
  if (earth && earth.status !== "NOT_APPLICABLE") {
    const zone = candidate.earthSimilarity?.hzZone;
    const zoneNote = zone && candidate.hz && zone !== candidate.hz
      ? ` · ${tr(`HZ neu berechnet: ${statusText(zone)}`, `HZ recomputed: ${statusText(zone)}`, `ZH recalculée : ${statusText(zone)}`)}` : "";
    tiles.push([tr("Erdähnlich (falls Planet)", "Earth-like (if planet)", "Analogue terrestre (si planète)"), `${earth.label}${earth.esi !== null ? ` · ESI ${earth.esiText}` : ""}${zoneNote}`,
      `${earth.title}${zoneNote ? ` · ${tr("Das HZ-Label stammt aus der älteren Sternmassen-Schätzung, die Neuberechnung nutzt die TIC-Masse.", "The HZ label comes from the older stellar-mass estimate; the recomputation uses the TIC mass.", "L’étiquette ZH provient de l’ancienne estimation de masse ; le recalcul utilise la masse TIC.")}` : ""}`, `earth-badge ${earth.className}`]);
    if (earth.insolation !== null) tiles.push([tr("Einstrahlung · Teq", "Insolation · Teq", "Insolation · Teq"), `${earth.insolationText} · ${earth.teqText}`, earth.title, ""]);
  }
  const rv = rvFeasibilityView(candidate);
  const measured = rvMeasurementLabel(candidate);
  if (rv) tiles.push([tr("RV-Messbarkeit (Prognose)", "RV feasibility (prediction)", "Faisabilité VR (prévision)"), `${rv.summary}${rv.reason ? ` · ${rv.reason}` : ""}`, [rv.title, measured ? `${tr("Messung", "Measurement", "Mesure")}: ${measured}` : ""].filter(Boolean).join(" · "), `rv-badge ${rv.className}`]);
  const spectrographs = rvInstrumentsView(candidate);
  if (spectrographs) tiles.push([tr("RV-Spektrograf", "RV spectrograph", "Spectrographe VR"), spectrographs.summary,
    `${spectrographs.title} · ${tr("Beste Höhe im Meridian aus der Deklination; Luftmasse ≤ 2 gilt als beobachtbar", "Best altitude at culmination from the declination; airmass ≤ 2 counts as observable", "Hauteur maximale au méridien d’après la déclinaison ; masse d’air ≤ 2 considérée observable")}`, ""]);
  const dace = daceRvView(candidate);
  if (dace) tiles.push([tr("RV-Messungen (Archiv)", "RV measurements (archive)", "Mesures VR (archive)"), dace.text, dace.title, dace.warning ? "rv-badge rv-orange" : ""]);
  const single = singleTransitView(candidate);
  if (single) tiles.push([tr("Einzeltransit", "Single transit", "Transit unique"), single.summary, [single.title, single.eventText].filter(Boolean).join(" · "), `single-badge ${single.className}`]);
  const ffi = ffiCheckView(candidate);
  if (ffi) tiles.push([tr("FFI-Prüfung", "FFI check", "Contrôle FFI"), [ffi.label, ...ffi.details].join(" · "), ffi.title, `ffi-badge ${ffi.className}`]);
  const gaia = gaiaReleaseView(candidate);
  if (gaia) tiles.push([tr("Gaia (Begleiter)", "Gaia (companions)", "Gaia (compagnons)"), [gaia.label, ...gaia.flags].join(" · "),
    `DR3: ${gaia.dr3Label} · DR4: ${gaia.dr4Label} · ${gaia.title}`, `gaia-badge ${gaia.className}`]);
  const plato = platoView(candidate);
  if (plato) tiles.push(["PLATO", plato.observed ? [plato.summary.split(" · ").slice(1).join(" · "), plato.earthText].filter(Boolean).join(" · ") || plato.label : plato.label, plato.title, `plato-badge ${plato.className}`]);
  if (!tiles.length) return "";
  return `
    <section class="context-strip">
      ${tiles.map(([label, value, title, cls]) => `
        <div class="context-tile" title="${String(title || "").replace(/"/g, "&quot;")}">
          <span>${label}</span>
          <strong class="${cls}">${value}</strong>
        </div>
      `).join("")}
    </section>
  `;
}

const VISIBLE_OPEN_POINTS = 5;

// One deduplicated list of open review points (warnings, blockers and follow-up tasks).
function openPoints(candidate) {
  const action = actionModel(candidate);
  const next = nextActionText(candidate);
  const raw = [
    ...executiveItems(candidate).filter((item) => item.type !== "good").map((item) => item.text),
    ...blockingItems(candidate),
    ...action.tasks
  ];
  // "Zusammengeführte Analysen: X" and "X" are the same point
  const core = (text) => String(text || "").trim().toLowerCase().replace(/^[^:]{2,40}:\s+/, "").replace(/[.\s]+$/, "");
  const seen = new Set([core(next)]);
  const result = [];
  const technical = [];
  raw.forEach((text) => {
    const key = core(text);
    if (!key || seen.has(key)) return;
    seen.add(key);
    (isTechnicalText(text) ? technical : result).push(text);
  });
  result.technical = technical;
  return result;
}

// Raw pipeline values (key=value pairs, code lists) are kept, but not as review items.
function isTechnicalText(text) {
  const value = String(text || "");
  return /\b[a-z_]+=\S/i.test(value) || /^[A-Z0-9_;,.:\s/-]+$/.test(value.replace(/^[^:]{2,40}:\s+/, ""));
}

function renderOpenPoints(candidate) {
  const points = openPoints(candidate);
  const technical = points.technical || [];
  if (!points.length && !technical.length) return "";
  const shown = points.slice(0, VISIBLE_OPEN_POINTS);
  const rest = points.slice(VISIBLE_OPEN_POINTS);
  return `
    <section class="open-points">
      <div class="section-title-row">
        <strong>${tr("Offene Prüfpunkte", "Open review items", "Points d’examen ouverts")}</strong>
        <span>${points.length}</span>
      </div>
      <ul>${shown.map((text) => `<li>${text}</li>`).join("")}</ul>
      ${rest.length ? `<details class="open-points-more"><summary>${tr(`${rest.length} weitere`, `${rest.length} more`, `${rest.length} de plus`)}</summary><ul>${rest.map((text) => `<li>${text}</li>`).join("")}</ul></details>` : ""}
      ${technical.length ? `<details class="open-points-more"><summary>${tr(`Technische Rohwerte (${technical.length})`, `Technical raw values (${technical.length})`, `Valeurs techniques brutes (${technical.length})`)}</summary><ul>${technical.map((text) => `<li><code>${text}</code></li>`).join("")}</ul></details>` : ""}
    </section>
  `;
}

function progressSummary(candidate) {
  const counts = {};
  vettingSteps(candidate).forEach(([, item]) => { counts[item.status] = (counts[item.status] || 0) + 1; });
  return ["pass", "review", "fail", "locked"].filter((key) => counts[key]).map((key) => `${counts[key]} ${reviewStateText(key)}`).join(" · ");
}

function checkFromTree(fd, name) {
  const item = (fd?.check_tree || []).find((check) => check.name === name);
  if (!item) return { status: "locked", reason: tr("nicht verfügbar", "not available", "non disponible") };
  return { status: item.status === "passed" ? "pass" : (item.status === "failed" ? "fail" : "review"), reason: localizeText(item.reason) || "" };
}

function vettingSteps(candidate) {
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
    ["VVT", { status: vvtProgress, reason: `${statusText(vvt.vvtStatus || "NEEDS_REVIEW")} · Score ${vvt.vvtScore ?? "-"}/100` }],
    [tr("ExoFOP-bereit", "ExoFOP ready", "Prêt pour ExoFOP"), { status: vvt.vvtStatus === "EXOFOP_READY" ? "pass" : "locked", reason: vvt.vvtStatus === "EXOFOP_READY" ? tr("VVT bestanden", "VVT cleared", "VVT validé") : (vvt.vvtBlockingIssues || []).map(localizeText).join(" · ") || (mmClean ? tr("Kernprüfungen sauber", "core checks clean", "contrôles principaux sans problème") : tr("durch offene Prüfungen blockiert", "blocked by open checks", "bloqué par des contrôles ouverts")) }]
  ];
  return steps;
}

function renderVettingProgressTree(candidate) {
  const steps = vettingSteps(candidate);
  return `
    <section class="vetting-progress-panel">
      <div class="section-title-row">
        <strong>${tr("Vetting-Fortschritt", "Vetting progress tree", "Progression du vetting")}</strong>
        <span>${["pass", "review", "fail", "locked"].map(reviewStateText).join(" / ")}</span>
      </div>
      <div class="vetting-progress-grid">
        ${steps.map(([label, item]) => `
          <article class="vetting-step status-${item.status}">
            <span title="${reviewStateHelp(item.status)}" data-review-state="${item.status}">${reviewStateText(item.status)}</span>
            <strong>${label}</strong>
            <p>${item.reason || "-"}</p>
          </article>
        `).join("")}
      </div>
    </section>
  `;
}

function blockingItems(candidate) {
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
  return [...new Set(blockers.filter(Boolean))];
}

export function renderBlockingIssuesPanel(candidate) {
  const unique = blockingItems(candidate).slice(0, 8);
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
    if (els.selectedCardTic) els.selectedCardTic.textContent = tr('Bestätigung aus dem Katalog, nicht durch unser Projekt', 'Confirmation from the catalogue, not by our project', 'Confirmation issue du catalogue, pas de notre projet');
    if (els.selectedCard) els.selectedCard.innerHTML = `<span class="pill darkgreen">${tr("Bestätigt laut NASA-Exoplanetenarchiv · abgeschlossen", "Confirmed per NASA Exoplanet Archive · closed", "Confirmé selon le NASA Exoplanet Archive · clôturé")}</span>${renderCatalogueStatus(candidate)}${renderNativeReview(candidate)}`;
    return;
  }
  if (candidate.investigationStatus === 'COMPLETED_FALSE_POSITIVE') {
    const verdict = candidate.manualVerdict || candidate.analysisIntegration?.manualVerdict;
    const text = verdict ? tr(verdict.textDe, verdict.textEn || verdict.textDe, verdict.textFr || verdict.textEn || verdict.textDe) : (candidate.decisionReason || '');
    if (els.selectedCardTitle) els.selectedCardTitle.textContent = `TIC ${candidate.tic} · ${tr("Fehlalarm", "false positive", "faux positif")}`;
    if (els.selectedCardTic) els.selectedCardTic.textContent = tr('0 Evidenz · archiviert', '0 evidence · archived', '0 de preuve · archivé');
    if (els.selectedCard) els.selectedCard.innerHTML = `<span class="pill red">${tr("Kein Planet · archiviert", "Not a planet · archived", "Pas une planète · archivé")}</span><p class="mini">${escapeAnalysisText(text)}</p>${renderCatalogueStatus(candidate)}${renderNativeReview(candidate)}`;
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
    ...displayLabels.map((label) => `<span class="chip ${candidateVisualClass(candidate)}">${statusHtml(label)}</span>`),
    candidate.matrixStatus && !displayLabels.includes(candidate.matrixStatus) ? `<span class="chip ${candidateVisualClass(candidate)}">${t("chip_matrix_prefix", { value: statusText(candidate.matrixStatus) })}</span>` : "",
    candidate.lightcurveImg ? `<span class="chip">${t("chip_curve_available")}</span>` : ""
  ].filter(Boolean).join("");

  if (els.selectedCardTitle) {
    els.selectedCardTitle.innerHTML = `TIC ${Number(candidate.tic)}${liveSectorDot(candidate, undefined, tr)}`;
  }
  if (els.selectedCardTic) {
    const meta = [];
    meta.push(`${tr("Gesamt", "Overall", "Global")} ${evidence}/100`);
    if (isHabitableZoneCandidate(candidate)) meta.push(hzLabel);
    meta.push(distLabel);
    els.selectedCardTic.textContent = meta.join(" · ");
  }

  const assessmentReason = actionModel(candidate).reasonText;
  const gaiaView = gaiaReleaseView(candidate);
  const gaiaHint = gaiaView ? gaiaView.label : "";
  // the same control also sits in the light-curve card, where the page lands after a selection
  const curveTile = document.getElementById("curveManualTile");
  if (curveTile) curveTile.innerHTML = renderManualTileControl(candidate);
  els.selectedCard.innerHTML = `
    ${renderManualTileControl(candidate)}
    ${detailLoadError ? `
      <div class="notice error-notice">
        <strong>${tr("Detaildaten konnten nicht geladen werden.", "Detail data could not be loaded.", "Les données détaillées n’ont pas pu être chargées.")}</strong>
        <span>${detailLoadError.message || tr("Die Detaildatei fehlt oder ist nicht erreichbar.", "The detail file is missing or unreachable.", "Le fichier de détails est manquant ou inaccessible.")}</span>
        ${detailLoadError.detail ? `<small>${detailLoadError.detail}</small>` : ""}
      </div>
    ` : ""}
    ${renderCandidateSummaryHeader(candidate)}
    <div class="chips">${chips}</div>
    ${renderContextStrip(candidate)}
    ${renderOpenPoints(candidate)}
    ${cardSection("progress", tr("Vetting-Fortschritt", "Vetting progress", "Progression du vetting"), progressSummary(candidate), renderVettingProgressTree(candidate))}
    ${cardSection("assessment", tr("Bewertung und Begründung", "Assessment and reasoning", "Évaluation et justification"), "", `${renderEvidenceCalibration(candidate.evidenceScore)}${renderNewFdPanel(candidate)}${assessmentReason ? `<div class="action-reason">${assessmentReason}</div>` : ""}`, true)}
    ${cardSection("catalogue", tr("Katalog", "Catalogue", "Catalogue"), localizeText(candidate.catalogueLabel) || "", renderCatalogueStatus(candidate))}
    ${cardSection("focus", tr("Fokus-Nachbeobachtung", "Focused follow-up", "Suivi ciblé"), "", renderFocusedFollowup(candidate))}
    ${cardSection("gaia", "Gaia", gaiaHint, `${renderGaiaDr3Review(candidate)}${renderGaiaCompanionReview(candidate)}`)}
    ${cardSection("native", tr("TESS-Originalauswertung", "Native TESS analysis", "Analyse TESS native"), "", renderNativeReview(candidate))}
    ${cardSection("hz", tr("HZ-Nachbeobachtung", "HZ follow-up", "Suivi ZH"), "", `${renderHzFollowup(candidate)}${renderHzDeep(candidate)}`)}
    ${cardSection("integrated", tr("Zusammengeführte Analysen", "Integrated analyses", "Analyses intégrées"), "", renderIntegratedAnalyses(candidate))}
    ${cardSection("position", tr("Position und Ablage", "Position and storage", "Position et stockage"), "", `
      <div class="details-grid compact">
        <div class="detail"><span>${t("detail_ra")}</span><strong>${raText}</strong></div>
        <div class="detail"><span>${t("detail_dec")}</span><strong>${decText}</strong></div>
      </div>
      <div class="notice"><strong>${tr("Ordner", "Folder", "Dossier")}:</strong> ${candidate.folder || "-"}</div>`)}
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
