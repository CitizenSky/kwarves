// Tier list in place of the KPI tiles: one tab per tile (KPI subsets and the four manual tiles of the owner).
// Each tab sorts its own candidates by evidence, places them into the tiers S–D and shows the Top 5 per tier.
// The tiers are fixed thresholds on the evidence score, so a tier means the same in every tab. Ordering aid, not evidence: evidence, colour and status of the pipeline stay unchanged.
// HZ candidates with an automatic pre-vetting (special/deep_validation/batch_vet.py, data/hz-deep-search/batch-vetting.json)
// are placed by its result: clean keeps the evidence tier, one soft flag ("review") moves one tier down, flagged → D.
import { data, isSpcPrepCandidate, isHabitableZoneCandidate } from '../dataLoader.js';
import { tr, formatNumber } from '../i18n.js';
import { liveSectorDot } from '../logic/liveSector.js';
import { activeResearchCandidates } from '../logic/candidateLifecycle.js';
import { MANUAL_TILES, assignments, tileLabel } from '../logic/manualTiles.js';
import { evidenceTier, tierOf, setPrevetting, prevettingOf, isReferenceCandidate } from '../logic/tierPlacement.js';

export { evidenceTier, tierOf, setPrevetting, prevettingOf };


// KPI tabs: same subsets as the counts in candidateList.renderKpis
export const KPI_TABS = {
  total: () => true,
  green: (c) => c.color === "green",
  yellow: (c) => c.color === "yellow" && !isSpcPrepCandidate(c),
  spcPrep: (c) => isSpcPrepCandidate(c),
  violet: (c) => isHabitableZoneCandidate(c),
};

export const PER_TIER = 5;

export const TIERS = [
  { id: "S", color: "#ff7f7f", note: ["Evidenz ≥ 70", "evidence ≥ 70", "preuve ≥ 70"] },
  { id: "A", color: "#ffbf7f", note: ["Evidenz 60–69", "evidence 60–69", "preuve 60–69"] },
  { id: "B", color: "#ffdf7f", note: ["Evidenz 50–59", "evidence 50–59", "preuve 50–59"] },
  { id: "C", color: "#ffff7f", note: ["Evidenz 40–49", "evidence 40–49", "preuve 40–49"] },
  { id: "D", color: "#bfff7f", note: ["Evidenz unter 40", "evidence below 40", "preuve inférieure à 40"] },
];

export async function loadPrevetting() {
  try {
    const response = await fetch(`./hz-deep-search/batch-vetting.json?v=${Date.now()}`);
    if (!response.ok) return;
    const payload = await response.json();
    setPrevetting(payload.candidates || []);
    renderTierList();
  } catch { /* no pre-vetting published: tiers by evidence only */ }
}

let activeTab = "total";

function manualRows(tileId) {
  const byTic = new Map((data.candidates || []).map((c) => [String(c.tic), c]));
  return Object.entries(assignments()).filter(([, id]) => id === tileId).map(([tic]) => byTic.get(tic) || { tic: Number(tic) });
}

function rowsOf(tab) {
  if (KPI_TABS[tab]) return activeResearchCandidates(data.candidates || []).filter((c) => !isReferenceCandidate(c)).filter(KPI_TABS[tab]);
  return manualRows(tab);
}

function chip(candidate, rank) {
  const evidence = candidate.evidenceScore != null ? `E ${Number(candidate.evidenceScore).toFixed(1)}` : "E –";
  const hz = candidate.hz !== undefined && isHabitableZoneCandidate(candidate) ? " · HZ" : "";
  const vet = prevettingOf(candidate);
  const mark = !vet ? "" : vet.status === "SAUBER" ? ` <span class="tier-vet tier-vet-clean" title="${tr("Automatische Vorprüfung: kein Warnzeichen", "Automatic pre-vetting: no flag", "Pré-vérification automatique : aucun signal")}">✓</span>`
    : (vet.status === "PRUEFEN" || vet.status === "AUFFAELLIG") ? ` <span class="tier-vet tier-vet-flag" title="${tr("Automatische Vorprüfung, Warnzeichen", "Automatic pre-vetting, flags", "Pré-vérification automatique, signaux")}: ${vet.flags.join(", ")}">⚠</span>` : "";
  return `<button class="tier-chip" type="button" data-select-tic="${Number(candidate.tic)}" title="${tr("Rang", "Rank", "Rang")} ${rank}">
      <span class="tier-chip-rank">${rank}</span><strong>TIC ${Number(candidate.tic)}</strong>${liveSectorDot(candidate, undefined, tr)}<span class="tier-chip-meta">${evidence}${hz}${mark}</span></button>`;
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
  // all candidates of the tab, by evidence (ties: distance, then TIC)
  const top = [...rows].sort((a, b) => (Number(b.evidenceScore || 0) - Number(a.evidenceScore || 0))
    || (Number(a.distance || 0) - Number(b.distance || 0)) || (Number(a.tic || 0) - Number(b.tic || 0)));
  const byTier = new Map(TIERS.map((tier) => [tier.id, []]));
  top.forEach((candidate) => byTier.get(tierOf(candidate)).push(candidate));
  const caption = tr(
    `${formatNumber(rows.length)} Kandidaten in diesem Reiter. HZ-Kandidaten sind nach unabhängigen Methoden eingestuft (Radialgeschwindigkeit, Astrometrie, Aufnahmen, Pixelprüfung): Die Lichtkurve kann bei kleinen Planeten in der HZ nur aussortieren (⚠ Warnzeichen → D), S gibt es erst, wenn alle Fehlalarm-Szenarien mit anderen Methoden ausgeschlossen sind; die Evidenz ordnet nur innerhalb der Stufe. Übrige Kandidaten nach Evidenz. Je Stufe die besten 5, die Zahl unter dem Buchstaben ist die Anzahl der Stufe. Hilfe zur Reihenfolge, kein Beleg.`,
    `${formatNumber(rows.length)} candidates in this tab. HZ candidates are tiered by independent methods (radial velocity, astrometry, imaging, pixel analysis): for small HZ planets the light curve can only rule out (⚠ flags → D); S only once every false-positive scenario is excluded by other methods; evidence only orders within a tier. Other candidates by evidence. The best 5 per tier, the number under the letter is the tier's count. Ordering aid, not evidence.`,
    `${formatNumber(rows.length)} candidats dans cet onglet. Les candidats ZH sont classés selon des méthodes indépendantes (vitesse radiale, astrométrie, imagerie, analyse des pixels) : pour les petites planètes en ZH, la courbe de lumière ne peut qu’écarter (⚠ signaux → D) ; S seulement si tous les scénarios de faux positif sont exclus par d’autres méthodes ; la preuve ne trie qu’à l’intérieur d’un tier. Autres candidats selon la preuve. Les 5 meilleurs par tier. Aide au tri, pas une preuve.`
  );
  board.innerHTML = `<p class="tier-caption">${caption}</p>` + TIERS.map((tier) => {
    const members = byTier.get(tier.id);
    const chips = members.slice(0, PER_TIER).map((candidate, index) => chip(candidate, index + 1));
    return `<div class="tier-row">
        <div class="tier-label" style="--tier:${tier.color}" title="${tr(...tier.note)}"><strong>${tier.id}</strong><span class="tier-count">${formatNumber(members.length)}</span></div>
        <div class="tier-items">${chips.length ? chips.join("") : `<span class="tier-empty">${tr(...tier.note)}</span>`}</div>
      </div>`;
  }).join("");
}

export function selectTierTab(id) {
  activeTab = id;
  renderTierList();
}
