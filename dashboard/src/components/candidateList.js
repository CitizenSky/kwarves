import { localizeText } from '../logic/displayText.js';
import { toiBadge } from '../logic/toiCrossmatch.js';
import { liveSectorDot } from '../logic/liveSector.js';
import { renderCompletedPlanets, renderFalsePositiveArchive, renderReferenceCandidates } from './completedPlanets.js';
import { activeResearchCandidates, isArchivedFalsePositive, isCompletedPlanet } from '../logic/candidateLifecycle.js';
import { state } from '../state.js';
import { t, formatNumber, formatFloat, formatMaybe, formatDate, formatSectorList, currentLocale, tr } from '../i18n.js';
import { els, data, isSpcPrepCandidate, matrixText, countWhere, expectedTransits, localizedBaseColorLabel, colorClass, colorName, candidateVisualClass, candidateLabel, shortText, candidateNotes, followupShortLabel, top20Candidates, followupCandidates, vvtQueueCandidates, isHabitableZoneCandidate, evaluateVvt } from '../dataLoader.js';
import { candidateMatchesColorFilter } from '../logic/candidateFilters.js';
import { catalogueBadge } from './catalogueStatus.js';
import { statusHtml, statusText } from '../logic/statusLabels.js';
import { topWorklist, worklistRank } from '../logic/worklist.js';
import { singleTransitView } from '../logic/singleTransit.js';
import { manualTileOf } from '../logic/manualTiles.js';
import { platoView } from '../logic/plato.js';
import { earthSimilarityView, earthSimilarityIndex, hzBorderlineNote, hzDisplayLabel, hzUncertaintyNote, isEarthLike, isHzPeriodUncertain } from '../logic/earthSimilarity.js';
import { hzPriorityScore } from '../logic/habitableZone.js';

export function matchesCandidate(candidate, term) {
  if (!term) return true;
  return [
    candidate.tic,
    candidate.catalogueLabel,
    ...(candidate.cataloguePlanetNames || []),
    ...(candidate.catalogueToiIds || []).map((id) => `TOI ${id}`),
    candidate.status,
    candidate.matrixStatus,
    candidate.matrixClass,
    candidate.decisionReason,
    candidate.nextStep,
    candidate.reason,
    candidate.hz,
    statusText(candidate.hz),
    statusText(candidate.matrixClass),
    statusText(candidate.matrixStatus),
    candidate.baseColorLabel,
    localizedBaseColorLabel(candidate),
    candidate.isViolet ? `${t("filter_violet")} violet violett` : ""
  ].join(" ").toLowerCase().includes(term);
}

export function publicVisibleCandidates() {
  return activeResearchCandidates(data.candidates || []);
}

export function publicMatrixCandidates() {
  const term = els.globalSearch.value.trim().toLowerCase();
  return publicVisibleCandidates().filter((candidate) => matchesCandidate(candidate, term));
}

// The worklist ranking is computed on all visible candidates before any filter uses it.
export function ensureWorklist() {
  return topWorklist(publicVisibleCandidates());
}

export function filteredCandidates() {
  ensureWorklist();
  const term = els.globalSearch.value.trim().toLowerCase();
  return publicVisibleCandidates().filter((candidate) => {
    // candidates sorted into a manual tile leave the main list; they stay reachable through their tile
    // and through the search (a search term shows them again, as before)
    if (!term && manualTileOf(candidate.tic)) return false;
    const matchesColor = candidateMatchesColorFilter(candidate, state.colorFilter);
    return matchesColor && matchesCandidate(candidate, term);
  });
}

export function publicCandidatePool() {
  return activeResearchCandidates(data.candidates || []).filter((candidate) => (
    candidate.color === "green" ||
    isSpcPrepCandidate(candidate) ||
    (
      candidate.color === "yellow" &&
      candidate.followupStrength === "STRONG" &&
      /HIGH_VALUE_HZ_RECHECK|FOLLOWUP_PRIORITY/.test(matrixText(candidate)) &&
      !/EB_RISK|REJECTED|IGNORE/.test(matrixText(candidate))
    )
  ));
}

export function renderKpis() {
  const publicRows = publicVisibleCandidates();
  

  document.getElementById("kpiTotal").textContent = formatNumber(publicRows.length);
  const green = countWhere(publicRows, (candidate) => candidate.color === "green");
  document.getElementById("kpiGreen").textContent = formatNumber(green);
  const greenNote = document.getElementById("kpiGreenNote");
  if (greenNote) greenNote.textContent = green ? "" : t("kpi_green_none");
  // confirmed planets are closed, not research candidates: counted apart from SPC
  const archive = document.getElementById("kpiArchive");
  if (archive) archive.textContent = formatNumber(countWhere(data.candidates || [], isCompletedPlanet));
  const archiveNote = document.getElementById("kpiArchiveNote");
  if (archiveNote) archiveNote.textContent = t("kpi_archive_note");
  // documented false positives: 0 evidence, archived, listed apart
  const fpArchive = document.getElementById("kpiFpArchive");
  if (fpArchive) fpArchive.textContent = formatNumber(countWhere(data.candidates || [], isArchivedFalsePositive));
  const fpNote = document.getElementById("kpiFpArchiveNote");
  if (fpNote) fpNote.textContent = tr("Kein Planet nach dokumentierter Prüfung; 0 Evidenz. Klick zeigt die Liste.", "Not a planet after a documented check; 0 evidence. Click to show the list.", "Pas une planète après une vérification documentée ; 0 de preuve. Cliquer pour afficher la liste.");
  document.getElementById("kpiYellow").textContent = formatNumber(countWhere(publicRows, (candidate) => candidate.color === "yellow" && !isSpcPrepCandidate(candidate)));
  document.getElementById("kpiSpcPrep").textContent = formatNumber(countWhere(publicRows, isSpcPrepCandidate));
  document.getElementById("kpiViolet").textContent = formatNumber(countWhere(publicRows, isHabitableZoneCandidate));
  document.getElementById("lcCount").textContent = formatNumber(data.lightcurveCandidates?.length || 0);
  document.getElementById("generatedAt").textContent = new Date(data.generatedAt).toLocaleTimeString(currentLocale(), {
    hour: "2-digit",
    minute: "2-digit"
  });
}

export function renderVisitorKpis() {
  const candidates = publicVisibleCandidates();
  const tess = countWhere(candidates, (candidate) => expectedTransits(candidate) > 0 || Number(candidate.matrixSectors || 0) > 0);
  const spcStrong = countWhere(candidates, (candidate) => candidate.color === "green" || /SPC_STRONG|SPC_RV_NEEDED|SPC_FOLLOWUP_READY/.test(matrixText(candidate)));
  const recheck = countWhere(candidates, (candidate) => /NEEDS_MORE|SPC_ART|ACTIVE|ARTIFACT|RECHECK|EB_RISK/.test(matrixText(candidate)));
  const kpiCopy = {
    de: [
      ["Sterne analysiert", data.summary?.total || candidates.length, "Gaia/TIC-Manifest"],
      ["Sterne mit TESS-Daten", tess, "Sektor- oder Transitdaten"],
      ["Kandidaten gesamt", candidates.length, "Matrix-Einträge"],
      ["SPC / starke Planetenkandidaten", spcStrong, "streng priorisiert"],
      ["HZ-Kandidaten", countWhere(candidates, isHabitableZoneCandidate), "violett/HZ-Kontext"],
      ["Recheck / Artefaktverdacht", recheck, "gelb/unsicher"]
    ],
    en: [
      ["Stars scanned", data.summary?.total || candidates.length, "Gaia/TIC manifest"],
      ["Stars with TESS data", tess, "sector or transit data"],
      ["Candidates total", candidates.length, "matrix entries"],
      ["SPC / strong planet candidates", spcStrong, "strictly prioritized"],
      ["HZ candidates", countWhere(candidates, isHabitableZoneCandidate), "violet/HZ context"],
      ["Recheck / artifact concern", recheck, "yellow/uncertain"]
    ],
    fr: [
      ["Étoiles analysées", data.summary?.total || candidates.length, "manifeste Gaia/TIC"],
      ["Étoiles avec données TESS", tess, "données de secteur ou de transit"],
      ["Candidats au total", candidates.length, "entrées de la matrice"],
      ["SPC / candidats planétaires forts", spcStrong, "priorisation stricte"],
      ["Candidats HZ", countWhere(candidates, isHabitableZoneCandidate), "contexte violet/HZ"],
      ["Revérification / suspicion d’artefact", recheck, "jaune/incertain"]
    ]
  };
  const cards = kpiCopy[state.lang] || kpiCopy.de;
  els.visitorKpis.innerHTML = cards.map(([label, value, note]) => `
    <article class="visitor-kpi">
      <span>${label}</span>
      <strong>${formatNumber(value)}</strong>
      <span>${note}</span>
    </article>
  `).join("");
}

export function renderTopCandidates() {
  const rows = top20Candidates();
  if (!rows.length) {
    els.topCandidateRows.innerHTML = `<tr><td colspan="8">${t("top_candidates_empty")}</td></tr>`;
    if (els.topCandidatesRow) els.topCandidatesRow.innerHTML = `<span class="muted">${t("top_candidates_empty")}</span>`;
    renderFollowupCandidates();
    return;
  }
  els.topCandidateRows.innerHTML = rows.map((candidate, index) => {
    const rowClass = candidateVisualClass(candidate);
    return `
      <tr data-profile-tic="${candidate.tic}">
        <td>${index + 1}</td>
        <td><strong>TIC ${candidate.tic}</strong></td>
        <td>${formatFloat(candidate.distance, 2)}</td>
        <td>${formatFloat(candidate.period, 4)}</td>
        <td>${hzDisplayLabel(candidate)}</td>
        <td>${formatFloat(candidate.evidenceScore, 0)}</td>
        <td><span class="pill ${rowClass}">${statusHtml(candidateLabel(candidate))}</span></td>
        <td class="wrap-cell">${shortText(`${candidate.followupStrength === "STRONG" ? "FOLLOWUP_STRONG · " : ""}${candidateNotes(candidate)}`)}</td>
      </tr>
    `;
  }).join("");
  if (els.topCandidatesRow) {
    els.topCandidatesRow.innerHTML = rows.slice(0, 20).map((candidate) => {
      const rowClass = candidateVisualClass(candidate);
      return `
        <button class="top-candidate-chip" type="button" data-tic="${candidate.tic}">
          <strong>TIC ${candidate.tic}</strong>
          <span class="pill ${rowClass}">${statusHtml(candidateLabel(candidate))}</span>
          <span class="top-chip-meta">E ${formatFloat(candidate.evidenceScore, 0)} · ${candidate.distance} ly</span>
        </button>
      `;
    }).join("");
  }
  if (els.topCandidatesCount) {
    els.topCandidatesCount.textContent = formatNumber(rows.length);
  }
  renderFollowupCandidates();
  renderVvtQueue();
}

export function renderFollowupCandidates() {
  const rows = followupCandidates();
  els.followupCandidateCount.textContent = formatNumber(rows.length);
  els.followupCandidateRows.innerHTML = rows.length ? rows.map((candidate) => `
    <button class="followup-item" type="button" data-followup-tic="${candidate.tic}">
      <strong>TIC ${candidate.tic}</strong>
      <span class="pill ${candidateVisualClass(candidate)}">${followupShortLabel(candidate)}</span>
      <span class="followup-meta">
        E${formatMaybe(candidate.evidenceScore, 0)} · ${formatFloat(candidate.distance, 1)} ly
      </span>
    </button>
  `).join("") : `<span class="muted">${t("followup_candidates_empty")}</span>`;
}

export function renderVvtQueue() {
  if (!els.vvtCandidateRows) return;
  const rows = vvtQueueCandidates().slice(0, 30);
  if (els.vvtCandidateCount) els.vvtCandidateCount.textContent = formatNumber(rows.length);
  els.vvtCandidateRows.innerHTML = rows.length ? rows.map((candidate) => {
    const vvt = candidate.vvtStatus ? candidate : evaluateVvt(candidate);
    const vvtScore = candidate.vvtScore ?? vvt.vvtScore ?? "-";
    const vvtStatus = candidate.vvtStatus || vvt.vvtStatus || "NEEDS_REVIEW";
    const blockers = candidate.vvtBlockingIssues || vvt.vvtBlockingIssues || [];
    const notes = candidate.vvtReviewNotes || vvt.vvtReviewNotes || [];
    return `
      <button class="vvt-item" type="button" data-vvt-tic="${candidate.tic}">
        <strong>TIC ${candidate.tic}</strong>
        <span class="vvt-score">VVT ${formatMaybe(vvtScore, 0)} · E ${formatMaybe(candidate.evidenceScore, 0)}</span>
        <span class="vvt-meta">${formatFloat(candidate.distance, 1)} ly · ${statusText(candidateLabel(candidate))} · ${vvtStatus}</span>
        ${blockers.length ? `<span class="vvt-blockers">${shortText(blockers.map(localizeText).join(" · "), 72)}</span>` : `<span class="vvt-ready">${shortText(localizeText(notes[0]) || tr("Prüfschwerpunkt", "Review focus", "Point d’examen"), 72)}</span>`}
      </button>
    `;
  }).join("") : `<span class="muted">${t("vvt_candidates_empty")}</span>`;
}

const DEFAULT_PAGE_SIZE = 20;
const MIN_DYNAMIC_PAGE_SIZE = 1;
const MAX_DYNAMIC_PAGE_SIZE = 60;
const DESKTOP_TABLE_QUERY = "(min-width: 769px)";

function clamp(value, min, max) {
  return Math.max(min, Math.min(max, value));
}

// signal period under the distance: more decimals for short periods
function periodLine(candidate) {
  const period = Number(candidate.signalPeriodDays ?? candidate.period);
  if (!Number.isFinite(period) || period <= 0) return "";
  const digits = period < 1 ? 3 : period < 10 ? 2 : period < 100 ? 1 : 0;
  const tmag = Number.isFinite(Number(candidate.tmag)) && candidate.tmag !== null
    ? `<span class="cand-period"><span class="cand-period-label">Tmag</span> ${Number(candidate.tmag).toFixed(1)}</span>` : "";
  return `<span class="cand-period"><span class="cand-period-label">${tr("Periode", "Period", "Période")}</span> ${period.toFixed(digits)} d</span>${tmag}`;
}

function candidateTablePageSize(total) {
  if (!total) return DEFAULT_PAGE_SIZE;
  if (!window.matchMedia(DESKTOP_TABLE_QUERY).matches) return DEFAULT_PAGE_SIZE;

  const wrap = document.querySelector("#tablePanel .table-wrap");
  if (!wrap) return DEFAULT_PAGE_SIZE;

  const search = wrap.querySelector(".search");
  const header = wrap.querySelector("thead");
  const rowHeight = 37;
  const searchStyle = search ? window.getComputedStyle(search) : null;
  const searchMargin = searchStyle ? parseFloat(searchStyle.marginBottom) || 0 : 0;
  const tableChrome =
    (search ? search.getBoundingClientRect().height + searchMargin : 0) +
    (header ? header.getBoundingClientRect().height : 0);

  const navReserve = total > MIN_DYNAMIC_PAGE_SIZE ? 48 : 0;
  const available = wrap.clientHeight - tableChrome - navReserve - 8;
  const dynamicSize = Math.floor(available / rowHeight);
  return clamp(dynamicSize || MIN_DYNAMIC_PAGE_SIZE, MIN_DYNAMIC_PAGE_SIZE, Math.min(MAX_DYNAMIC_PAGE_SIZE, total));
}

export function filteredMapCandidates() {
  ensureWorklist();
  const term = els.globalSearch.value.trim().toLowerCase();
  return (data.candidates || []).filter((c) => candidateMatchesColorFilter(c, state.colorFilter) && matchesCandidate(c, term));
}

export function renderTable() {
  renderCompletedPlanets();
  renderReferenceCandidates();
  renderFalsePositiveArchive();
  let rows = filteredCandidates();
  const sortBy = state.sortBy || "evidence";
  const sortOrder = state.sortOrder || "desc";
  rows = state.colorFilter === "top"
    ? [...rows].sort((a, b) => (worklistRank(a)?.rank || 99) - (worklistRank(b)?.rank || 99))
    : [...rows].sort((a, b) => {
    let va, vb;
    switch (sortBy) {
      case "evidence": va = a.evidenceScore || 0; vb = b.evidenceScore || 0; break;
      case "distance": va = a.distance || 0; vb = b.distance || 0; break;
      case "snr": va = a.snr || 0; vb = b.snr || 0; break;
      case "transits": va = expectedTransits(a) || 0; vb = expectedTransits(b) || 0; break;
      // HZ priority: late K dwarfs with high TESS coverage first, then evidence (main/habitable_zone.py)
      case "hz": va = hzPriorityScore(a) * 1000 + (a.evidenceScore || 0); vb = hzPriorityScore(b) * 1000 + (b.evidenceScore || 0); break;
      case "esi": va = earthSimilarityIndex(a) ?? -1; vb = earthSimilarityIndex(b) ?? -1; break;
      default: va = a.evidenceScore || 0; vb = b.evidenceScore || 0;
    }
    return sortOrder === "desc" ? vb - va : va - vb;
  });
  const total = rows.length;
  const term = els.globalSearch.value.trim().toLowerCase();
  const tableCount = document.getElementById("tableCount");
  if (tableCount) tableCount.textContent = `${formatNumber(total)} ${t("table_count_label")}`;
  const previousPageSize = state.tablePageSize || DEFAULT_PAGE_SIZE;
  const pageSize = candidateTablePageSize(total);
  state.tablePageSize = pageSize;
  const totalPages = Math.max(1, Math.ceil(total / pageSize));
  if (state.restoreSelectedTablePage && state.activeCandidateId) {
    const selectedIndex = rows.findIndex((candidate) => candidate.tic === state.activeCandidateId);
    if (selectedIndex >= 0) {
      state.tablePage = Math.floor(selectedIndex / pageSize);
    }
    state.restoreSelectedTablePage = false;
  } else if (previousPageSize !== pageSize) {
    const firstVisibleIndex = state.tablePage * previousPageSize;
    state.tablePage = Math.floor(firstVisibleIndex / pageSize);
  }
  if (state.tablePage >= totalPages) state.tablePage = totalPages - 1;
  if (state.tablePage < 0) state.tablePage = 0;
  const start = state.tablePage * pageSize;
  const pageRows = rows.slice(start, start + pageSize);
  if (!total) {
    els.rows.innerHTML = `<tr><td colspan="5">${term ? t("table_empty_search") : t("table_empty_filter")}</td></tr>`;
    const nav = document.getElementById("tablePageNav");
    if (nav) nav.innerHTML = "";
    return;
  }
  els.rows.innerHTML = pageRows.map((candidate) => {
    const rowClass = candidateVisualClass(candidate);
    const hzUncertain = isHzPeriodUncertain(candidate);
    const hzUncertainTitle = hzUncertain ? ` · ${hzUncertaintyNote()}` : "";
    const hzShort = candidate.hz === "KONSERVATIVE_HZ" ? "HZ" : tr("HZ opt.", "HZ opt.", "ZH opt.");
    const hzBorder = hzBorderlineNote(candidate);
    const hzBadge = isHabitableZoneCandidate(candidate) ? `<span class="table-hz-badge${hzUncertain || hzBorder ? " hz-uncertain" : ""}" title="${statusText(candidate.hz)}${hzUncertainTitle}${hzBorder ? ` · ${hzBorder}` : ""}">${hzShort}${hzBorder ? "~" : ""}${hzUncertain ? " ?" : ""}</span>` : "";
    const earth = isEarthLike(candidate) ? earthSimilarityView(candidate) : null;
    const single = singleTransitView(candidate);
    const singleBadge = single?.detection ? `<span class="single-badge ${single.className}" title="${single.title}">${single.status === "SINGLE_TRANSIT" ? tr("1 Transit", "1 transit", "1 transit") : tr("2 Transits", "2 transits", "2 transits")}</span>` : "";
    const plato = platoView(candidate);
    const platoBadge = plato?.observed ? `<span class="plato-badge ${plato.className}" title="${plato.title}">PL</span>` : "";
    const toi = toiBadge(candidate);
    const toiTag = toi ? `<span class="toi-badge${toi.other ? " toi-other" : ""}" title="${toi.title}">${toi.text}</span>` : "";
    const earthBadge = earth ? `<span class="earth-badge ${earth.className}" title="${earth.title}">⊕ ${earth.esiText}</span>` : "";
    const ranked = worklistRank(candidate);
    const rankBadge = ranked ? `<span class="rank-badge" title="${tr(`Top 20, Rang ${ranked.rank} (${ranked.score} Punkte): ${ranked.reasons.slice(0, 3).join(", ")}`, `Top 20, rank ${ranked.rank} (${ranked.score} points): ${ranked.reasons.slice(0, 3).join(", ")}`, `Top 20, rang ${ranked.rank} (${ranked.score} points) : ${ranked.reasons.slice(0, 3).join(", ")}`)}">#${ranked.rank}</span>` : "";
    const isActive = (state.selectedCandidate || state.selected)?.tic === candidate.tic;
    const selectedBadge = isActive ? `<span class="selected-candidate-badge">${tr("Ausgewählt", "Selected", "Sélectionné")}</span>` : "";
    let prio = "—";
    let prioClass = "";
    const evidence = candidate.evidenceScore || 0;
    if (evidence >= 80 || (candidate.color === "green" && isHabitableZoneCandidate(candidate))) { prio = tr("Hoch", "High", "Élevée"); prioClass = "prio-high"; }
    else if (evidence >= 50 || candidate.color === "green") { prio = tr("Mittel", "Medium", "Moyenne"); prioClass = "prio-mid"; }
    else { prio = tr("Niedrig", "Low", "Faible"); prioClass = "prio-low"; }
    return `
    <tr data-tic="${candidate.tic}" class="${isActive ? "active-row" : ""}" tabindex="0" aria-current="${isActive ? "true" : "false"}">
      <td data-label="TIC"><strong>TIC ${candidate.tic}</strong>${liveSectorDot(candidate, undefined, tr)}${rankBadge}${catalogueBadge(candidate, true)}${hzBadge}${earthBadge}${singleBadge}${platoBadge}${toiTag}${selectedBadge}</td>
      <td data-label="${tr("Status", "Status", "Statut")}"><span class="pill ${rowClass}">${statusHtml(candidateLabel(candidate))}</span></td>
      <td data-label="${tr("Gesamt /100", "Overall /100", "Global /100")}">${formatFloat(candidate.evidenceScore, 0)}</td>
      <td data-label="${tr("Distanz", "Distance", "Distance")}">${candidate.distance ? candidate.distance + " ly" : "-"}${periodLine(candidate)}</td>
      <td data-label="${tr("Priorität", "Priority", "Priorité")}">
        <span class="prio-pill ${prioClass}">${prio}</span>
        <button class="candidate-select-button" type="button" data-select-tic="${candidate.tic}">${tr("Details", "Details", "Détails")}</button>
      </td>
    </tr>
  `;
  }).join("");
  renderPageNav(totalPages);
}

function renderPageNav(totalPages) {
  const nav = document.getElementById("tablePageNav");
  if (!nav) return;
  if (totalPages <= 1) { nav.innerHTML = ""; return; }
  const cur = state.tablePage;
  nav.innerHTML = `
    <button class="small-button page-btn" type="button" data-page="prev" ${cur === 0 ? "disabled" : ""}>${tr("Zurück", "Previous", "Précédent")}</button>
    <span class="page-info">${tr(`Seite ${cur + 1} von ${totalPages}`, `Page ${cur + 1} of ${totalPages}`, `Page ${cur + 1} sur ${totalPages}`)}</span>
    <button class="small-button page-btn" type="button" data-page="next" ${cur >= totalPages - 1 ? "disabled" : ""}>${tr("Weiter", "Next", "Suivant")}</button>
  `;
}

export function setFollowupCollapsed(collapsed) {
  const panel = document.querySelector(".followup-subpanel");
  if (!panel || !els.toggleFollowupList) return;
  panel.classList.toggle("is-collapsed", Boolean(collapsed));
  els.toggleFollowupList.setAttribute("aria-expanded", collapsed ? "false" : "true");
  els.toggleFollowupList.title = collapsed ? t("followup_expand") : t("followup_collapse");
  els.toggleFollowupList.innerHTML = collapsed ? '<i data-lucide="chevron-down"></i>' : '<i data-lucide="chevron-up"></i>';
  if (window.lucide) window.lucide.createIcons();
}
