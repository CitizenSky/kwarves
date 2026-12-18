// Admin test view "long & small": tier list for long-period, small candidates judged per false-positive
// scenario (excluded / partial / open / refuted) (logic/longSmallVetting.js, after Venner et al. 2026). Admin only; the public tier
// list stays unchanged. Detail files are loaded on request (a few hundred, admin only).
import { data } from '../dataLoader.js';
import { tr, formatNumber } from '../i18n.js';
import { activeResearchCandidates } from '../logic/candidateLifecycle.js';
import { SCENARIOS, evaluateScenarios, isLongAndSmall, periodOf, radiusOf, tierOf } from '../logic/longSmallVetting.js';
import { TIERS } from './tierList.js';

const PER_TIER = 5;
const state = { loading: false, loaded: 0, total: 0, results: null, selected: null };
const MARK = { excluded: "✓", partial: "½", open: "?", refuted: "✗" };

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
      const scenarios = evaluateScenarios(candidate, detail);
      state.results.push({ candidate, scenarios, ...tierOf(scenarios) });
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
      <span class="tier-chip-meta">${result.excluded}✓ ${result.partial}½ · ${periodOf(c).toFixed(0)} d · ${radiusOf(c).toFixed(2)} R⊕</span></button>`;
}

function checklist(result) {
  const c = result.candidate;
  const rows = Object.entries(SCENARIOS).map(([name, info]) => {
    const sc = result.scenarios[name];
    const basis = sc.basis.length ? `<span class="mini">${tr("Beleg", "Evidence", "Preuve")}: ${sc.basis.join(", ")}</span>` : "";
    const missing = sc.state !== "excluded" && sc.state !== "refuted" && sc.missing.length ? `<span class="mini">${tr("fehlt", "missing", "manque")}: ${sc.missing.join(", ")}</span>` : "";
    return `<li class="ls-${sc.state}"><span class="ls-mark">${MARK[sc.state]}</span><span class="ls-text"><span>${tr(...info.label)}</span>
      <span class="mini">${tr("Papier", "Paper", "Article")}: ${tr(...info.paper)}</span>${basis}${missing}</span></li>`;
  }).join("");
  return `<div class="ls-checklist">
      <div class="ls-checklist-head"><strong>TIC ${Number(c.tic)}</strong> · ${periodOf(c).toFixed(1)} d · ${radiusOf(c).toFixed(2)} R⊕ · E ${Number(c.evidenceScore || 0).toFixed(1)}
        <button class="small-button" type="button" data-select-tic="${Number(c.tic)}">${tr("Im Dashboard auswählen", "Select in dashboard", "Sélectionner")}</button></div>
      <ul class="ls-list">${rows}</ul>
      <p class="mini">✓ ${tr("ausgeschlossen", "excluded", "exclu")} · ½ ${tr("teilweise belegt", "partly supported", "en partie étayé")} · ? ${tr("nicht gemessen (kein Minuspunkt)", "not measured (no penalty)", "non mesuré (sans pénalité)")} · ✗ ${tr("widerlegt: spricht für Fehlalarm", "refuted: points to a false positive", "réfuté : indique un faux positif")}</p>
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
      "Periode ≥ 50 d oder Einzel-/Doppeltransit, Radius ≤ 2 R⊕. Wie im Papier: keine Punkte, sondern pro Fehlalarm-Szenario (Doppelstern auf dem Stern, im Hintergrund, Dreifachsystem, Systematik) die Frage, ob die dafür nötige Methode es ausschließt. S nur, wenn alle vier ausgeschlossen sind (Planetenkandidat im Sinne des Papiers); sonst A–C nach ausgeschlossenen Szenarien (teilweise belegt zählt halb); ein widerlegtes Szenario → D. Nur für den Admin, kein Beleg; die öffentliche Tier-Liste bleibt unverändert.",
      "Period ≥ 50 d or single/duo transit, radius ≤ 2 R⊕. As in the paper: no points, but for each false-positive scenario (on-target binary, background binary, triple, systematics) whether the method it needs excludes it. S only if all four are excluded (a planet candidate in the paper's sense); otherwise A–C by excluded scenarios (partly supported counts half); a refuted scenario → D. Admin only, not evidence; the public tier list is unchanged.",
      "Période ≥ 50 j ou transit unique/double, rayon ≤ 2 R⊕. Comme dans l’article : pas de points, mais pour chaque scénario de faux positif (binaire sur la cible, d’arrière-plan, triple, systématique) la question de savoir si la méthode requise l’exclut. S seulement si les quatre sont exclus ; sinon A–C selon les scénarios exclus (en partie étayé compte pour moitié) ; un scénario réfuté → D. Admin uniquement, pas une preuve."
    )}</p>`;
  if (!state.results) {
    setHtml(mount, `${intro}<button class="small-button" type="button" data-ls-load>${tr(`${formatNumber(candidates().length)} Kandidaten laden und bewerten`, `Load and score ${formatNumber(candidates().length)} candidates`, `Charger et noter ${formatNumber(candidates().length)} candidats`)}</button>`);
    return;
  }
  const progress = state.loading ? `<p class="mini">${tr("Lade", "Loading", "Chargement")} ${state.loaded}/${state.total} …</p>` : "";
  const byTier = new Map(TIERS.map((tier) => [tier.id, []]));
  state.results.forEach((result) => byTier.get(result.tier).push(result));
  const board = TIERS.map((tier) => {
    const members = byTier.get(tier.id).sort((a, b) => (b.score - a.score) || (Number(b.candidate.evidenceScore || 0) - Number(a.candidate.evidenceScore || 0)));
    const chips = members.slice(0, PER_TIER).map((result, index) => chip(result, index + 1)).join("");
    return `<div class="tier-row"><div class="tier-label" style="--tier:${tier.color}"><strong>${tier.id}</strong><span class="tier-count">${formatNumber(members.length)}</span></div>
      <div class="tier-items">${chips || `<span class="tier-empty">–</span>`}</div></div>`;
  }).join("");
  const fails = {};
  state.results.forEach((result) => Object.entries(result.scenarios).forEach(([name, sc]) => { if (sc.state === "refuted") fails[name] = (fails[name] || 0) + 1; }));
  const failText = Object.entries(fails).map(([name, n]) => `${tr(...SCENARIOS[name].label)}: ${n}`).join(" · ");
  const selected = state.results.find((result) => result.candidate.tic === state.selected);
  setHtml(mount, `${intro}${progress}<div class="tier-board">${board}</div>
    ${failText ? `<p class="mini">${tr("Widerlegt (→ D)", "Refuted (→ D)", "Réfuté (→ D)")}: ${failText}</p>` : ""}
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
