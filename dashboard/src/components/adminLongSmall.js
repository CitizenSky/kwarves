// Admin test view "long & small": tier list for long-period, small candidates judged by excluded
// false-positive scenarios (logic/longSmallVetting.js, after Venner et al. 2026). Admin only; the public tier
// list stays unchanged. Detail files are loaded on request (a few hundred, admin only).
import { data } from '../dataLoader.js';
import { tr, formatNumber } from '../i18n.js';
import { activeResearchCandidates } from '../logic/candidateLifecycle.js';
import { CHECKS, evaluateChecks, isLongAndSmall, periodOf, radiusOf, scoreChecks, TIER_POINTS } from '../logic/longSmallVetting.js';
import { TIERS } from './tierList.js';

const PER_TIER = 5;
const state = { loading: false, loaded: 0, total: 0, results: null, selected: null };
const MARK = { ok: "✓", fail: "✗", warn: "!", open: "?" };

function candidates() {
  return activeResearchCandidates(data.candidates || []).filter(isLongAndSmall);
}

async function loadAll() {
  const list = candidates();
  state.loading = true; state.loaded = 0; state.total = list.length; state.results = [];
  render();
  const queue = [...list];
  async function worker() {
    while (queue.length) {
      const candidate = queue.shift();
      let detail = {};
      try {
        const response = await fetch(`./${candidate.detailsPath}`);
        if (response.ok) detail = await response.json();
      } catch { /* detail missing: its checks stay open */ }
      const checks = evaluateChecks(candidate, detail);
      state.results.push({ candidate, checks, ...scoreChecks(checks) });
      state.loaded += 1;
      if (state.loaded % 25 === 0) render();
    }
  }
  await Promise.all(Array.from({ length: 6 }, worker));
  state.loading = false;
  render();
}

function chip(result, rank) {
  const c = result.candidate;
  return `<button class="tier-chip" type="button" data-ls-tic="${Number(c.tic)}" title="${tr("Prüfliste zeigen", "Show checklist", "Afficher la liste")}">
      <span class="tier-chip-rank">${rank}</span><strong>TIC ${Number(c.tic)}</strong>
      <span class="tier-chip-meta">${result.points}/${result.maxPoints} · ${periodOf(c).toFixed(0)} d · ${radiusOf(c).toFixed(2)} R⊕</span></button>`;
}

function checklist(result) {
  const c = result.candidate;
  const rows = Object.entries(CHECKS).map(([name, check]) => {
    const value = result.checks[name];
    return `<tr class="ls-${value}"><td class="ls-mark">${MARK[value]}</td><td>${tr(...check.label)}</td>
      <td class="mini">${check.scenario[0] ? tr(...check.scenario) : ""}</td><td>${check.weight}</td></tr>`;
  }).join("");
  return `<div class="ls-checklist">
      <div class="ls-checklist-head"><strong>TIC ${Number(c.tic)}</strong> · ${periodOf(c).toFixed(1)} d · ${radiusOf(c).toFixed(2)} R⊕ · E ${Number(c.evidenceScore || 0).toFixed(1)}
        <button class="small-button" type="button" data-select-tic="${Number(c.tic)}">${tr("Im Dashboard auswählen", "Select in dashboard", "Sélectionner")}</button></div>
      <table><thead><tr><th></th><th>${tr("Prüfung", "Check", "Contrôle")}</th><th>${tr("schließt aus", "excludes", "exclut")}</th><th>${tr("Gewicht", "Weight", "Poids")}</th></tr></thead><tbody>${rows}</tbody></table>
      <p class="mini">✓ ${tr("ausgeschlossen", "excluded", "exclu")} · ✗ ${tr("spricht dagegen", "speaks against", "plaide contre")} · ! ${tr("Zweifel", "doubt", "doute")} · ? ${tr("nicht gemessen (kein Minuspunkt)", "not measured (no penalty)", "non mesuré (sans pénalité)")}</p>
    </div>`;
}

export function renderAdminLongSmall() {
  render();
}

function render() {
  const mount = document.getElementById("adminLongSmall");
  if (!mount) return;
  const intro = `<h3>${tr("Test: Lang & klein (nach Venner et al. 2026)", "Test: long & small (after Venner et al. 2026)", "Test : longue période & petite taille (d’après Venner et al. 2026)")}</h3>
    <p class="mini">${tr(
      `Periode ≥ 50 d oder Einzel-/Doppeltransit, Radius ≤ 2 R⊕. Bewertet wird, welche Fehlalarm-Szenarien andere Methoden ausschließen (Radialgeschwindigkeit, Gaia, Lichtschwerpunkt, Form); die Lichtkurve zählt wenig. Ein ✗ in einer harten Prüfung → D. Stufen nach Punkten: S ≥ ${TIER_POINTS.S}, A ≥ ${TIER_POINTS.A}, B ≥ ${TIER_POINTS.B}, C ≥ ${TIER_POINTS.C}. Nur für den Admin, kein Beleg; die öffentliche Tier-Liste bleibt unverändert.`,
      `Period ≥ 50 d or single/duo transit, radius ≤ 2 R⊕. Scored by which false-positive scenarios other methods exclude (radial velocity, Gaia, centroid, shape); the light curve counts little. A ✗ in a hard check → D. Tiers by points: S ≥ ${TIER_POINTS.S}, A ≥ ${TIER_POINTS.A}, B ≥ ${TIER_POINTS.B}, C ≥ ${TIER_POINTS.C}. Admin only, not evidence; the public tier list is unchanged.`,
      `Période ≥ 50 j ou transit unique/double, rayon ≤ 2 R⊕. Noté selon les scénarios de faux positif exclus par d’autres méthodes (vitesse radiale, Gaia, centroïde, forme) ; la courbe de lumière compte peu. Un ✗ dans un contrôle strict → D. Tiers par points : S ≥ ${TIER_POINTS.S}, A ≥ ${TIER_POINTS.A}, B ≥ ${TIER_POINTS.B}, C ≥ ${TIER_POINTS.C}. Admin uniquement, pas une preuve.`
    )}</p>`;
  if (!state.results) {
    setHtml(mount, `${intro}<button class="small-button" type="button" data-ls-load>${tr(`${formatNumber(candidates().length)} Kandidaten laden und bewerten`, `Load and score ${formatNumber(candidates().length)} candidates`, `Charger et noter ${formatNumber(candidates().length)} candidats`)}</button>`);
    return;
  }
  const progress = state.loading ? `<p class="mini">${tr("Lade", "Loading", "Chargement")} ${state.loaded}/${state.total} …</p>` : "";
  const byTier = new Map(TIERS.map((tier) => [tier.id, []]));
  state.results.forEach((result) => byTier.get(result.tier).push(result));
  const board = TIERS.map((tier) => {
    const members = byTier.get(tier.id).sort((a, b) => (b.points - a.points) || (Number(b.candidate.evidenceScore || 0) - Number(a.candidate.evidenceScore || 0)));
    const chips = members.slice(0, PER_TIER).map((result, index) => chip(result, index + 1)).join("");
    return `<div class="tier-row"><div class="tier-label" style="--tier:${tier.color}"><strong>${tier.id}</strong><span class="tier-count">${formatNumber(members.length)}</span></div>
      <div class="tier-items">${chips || `<span class="tier-empty">–</span>`}</div></div>`;
  }).join("");
  const fails = {};
  state.results.forEach((result) => result.hardFails.forEach((name) => { fails[name] = (fails[name] || 0) + 1; }));
  const failText = Object.entries(fails).map(([name, n]) => `${tr(...CHECKS[name].label)}: ${n}`).join(" · ");
  const selected = state.results.find((result) => result.candidate.tic === state.selected);
  setHtml(mount, `${intro}${progress}<div class="tier-board">${board}</div>
    ${failText ? `<p class="mini">${tr("In D wegen ✗", "In D because of ✗", "En D à cause de ✗")}: ${failText}</p>` : ""}
    ${selected ? checklist(selected) : `<p class="mini">${tr("Klick auf einen Kandidaten zeigt seine Prüfliste.", "Click a candidate to see its checklist.", "Cliquez sur un candidat pour voir sa liste.")}</p>`}`);
}

// the admin view is rendered on every admin refresh (every 30 s): replace it only when it changed
function setHtml(mount, html) {
  if (mount.dataset.html !== html) { mount.innerHTML = html; mount.dataset.html = html; }
}

export function handleAdminLongSmallClick(event) {
  if (event.target.closest("[data-ls-load]")) { if (!state.loading) loadAll(); return true; }
  const tic = event.target.closest("[data-ls-tic]");
  if (tic) { state.selected = Number(tic.dataset.lsTic); render(); return true; }
  return false;
}
