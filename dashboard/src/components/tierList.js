// Tier list in place of the KPI tiles: one tab per tile (KPI subsets and the four manual tiles of the owner).
// Each tab ranks only its own candidates (tileTopCandidates) and places its Top 20 into the tiers S–D.
// The tiers are fixed thresholds on the existing evidence and follow-up fields, so a tier means the same in
// every tab. Ordering aid, not evidence: evidence, colour and status of the pipeline stay unchanged.
import { data, isSpcPrepCandidate, isHabitableZoneCandidate } from '../dataLoader.js';
import { tr, formatNumber } from '../i18n.js';
import { tileTopCandidates } from '../logic/candidateScoring.js';
import { activeResearchCandidates } from '../logic/candidateLifecycle.js';
import { MANUAL_TILES, assignments, tileLabel } from '../logic/manualTiles.js';

const TOP_LIMIT = 20;

// KPI tabs: same subsets as the counts in candidateList.renderKpis
export const KPI_TABS = {
  total: () => true,
  green: (c) => c.color === "green",
  yellow: (c) => c.color === "yellow" && !isSpcPrepCandidate(c),
  spcPrep: (c) => isSpcPrepCandidate(c),
  violet: (c) => isHabitableZoneCandidate(c),
};

export const TIERS = [
  { id: "S", color: "#ff7f7f", note: ["starke Nachbeobachtung, SPC oder Evidenz ≥ 70", "strong follow-up, SPC or evidence ≥ 70", "suivi fort, SPC ou preuve ≥ 70"] },
  { id: "A", color: "#ffbf7f", note: ["Evidenz 60–69", "evidence 60–69", "preuve 60–69"] },
  { id: "B", color: "#ffdf7f", note: ["Evidenz 50–59", "evidence 50–59", "preuve 50–59"] },
  { id: "C", color: "#ffff7f", note: ["Evidenz 40–49", "evidence 40–49", "preuve 40–49"] },
  { id: "D", color: "#bfff7f", note: ["Evidenz unter 40", "evidence below 40", "preuve inférieure à 40"] },
];

export function tierOf(candidate) {
  const evidence = Number(candidate?.evidenceScore || 0);
  if (candidate?.followupStrength === "STRONG" || candidate?.color === "green" || isSpcPrepCandidate(candidate) || evidence >= 70) return "S";
  if (evidence >= 60) return "A";
  if (evidence >= 50) return "B";
  if (evidence >= 40) return "C";
  return "D";
}

let activeTab = "total";

function manualRows(tileId) {
  const byTic = new Map((data.candidates || []).map((c) => [String(c.tic), c]));
  return Object.entries(assignments()).filter(([, id]) => id === tileId).map(([tic]) => byTic.get(tic) || { tic: Number(tic) });
}

function rowsOf(tab) {
  if (KPI_TABS[tab]) return activeResearchCandidates(data.candidates || []).filter(KPI_TABS[tab]);
  return manualRows(tab);
}

function chip(candidate, rank) {
  const evidence = candidate.evidenceScore != null ? `E ${Number(candidate.evidenceScore).toFixed(0)}` : "E –";
  const hz = candidate.hz !== undefined && isHabitableZoneCandidate(candidate) ? " · HZ" : "";
  return `<button class="tier-chip" type="button" data-select-tic="${Number(candidate.tic)}" title="${tr("Rang", "Rank", "Rang")} ${rank}">
      <span class="tier-chip-rank">${rank}</span><strong>TIC ${Number(candidate.tic)}</strong><span class="tier-chip-meta">${evidence}${hz}</span></button>`;
}

function renderManualTabs() {
  const mount = document.getElementById("manualTiles");
  if (!mount) return;
  mount.innerHTML = MANUAL_TILES.map((tile) => `<button class="tier-tab tier-tab-manual" type="button" role="tab" data-tier-tab="${tile.id}" style="--tile:${tile.color}" title="${tr(...tile.note)}">
      <strong>${formatNumber(manualRows(tile.id).length)}</strong><span>${tileLabel(tile)}</span></button>`).join("");
}

export function renderTierList() {
  renderManualTabs();
  document.querySelectorAll("[data-tier-tab]").forEach((tab) => {
    const isActive = tab.dataset.tierTab === activeTab;
    tab.classList.toggle("is-active", isActive);
    tab.setAttribute("aria-selected", String(isActive));
  });
  const board = document.getElementById("tierBoard");
  if (!board) return;
  const rows = rowsOf(activeTab);
  const top = tileTopCandidates(rows, TOP_LIMIT);
  const byTier = new Map(TIERS.map((tier) => [tier.id, []]));
  top.forEach((candidate, index) => byTier.get(tierOf(candidate)).push(chip(candidate, index + 1)));
  const caption = tr(
    `Top ${top.length} von ${formatNumber(rows.length)} – gerankt nur innerhalb dieses Reiters. Tier = feste Schwellen auf Evidenz und Nachbeobachtung. Hilfe zur Reihenfolge, kein Beleg.`,
    `Top ${top.length} of ${formatNumber(rows.length)} – ranked within this tab only. Tier = fixed thresholds on evidence and follow-up. Ordering aid, not evidence.`,
    `Top ${top.length} sur ${formatNumber(rows.length)} – classé dans cet onglet uniquement. Tier = seuils fixes sur la preuve et le suivi. Aide au tri, pas une preuve.`
  );
  board.innerHTML = `<p class="tier-caption">${caption}</p>` + TIERS.map((tier) => {
    const chips = byTier.get(tier.id);
    return `<div class="tier-row">
        <div class="tier-label" style="--tier:${tier.color}" title="${tr(...tier.note)}"><strong>${tier.id}</strong></div>
        <div class="tier-items">${chips.length ? chips.join("") : `<span class="tier-empty">${tr(...tier.note)}</span>`}</div>
      </div>`;
  }).join("");
}

export function selectTierTab(id) {
  activeTab = id;
  renderTierList();
}
