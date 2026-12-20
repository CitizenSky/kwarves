// Admin test view "automatic pre-vetting": warning flags for every active HZ candidate from
// special/deep_validation/batch_vet.py (data: data/hz-deep-search/batch-vetting.json). Admin only, experimental:
// a flag is a reason to look, not a verdict; evidence, colour and the public tier list stay unchanged.
import { tr, formatNumber } from '../i18n.js';
import { HZ_SCENARIOS } from '../logic/hzMethodTier.js';

export const STATUS = {
  SAUBER: { label: ["Sauber", "Clean", "Propre"], color: "#1f8a4c" },
  PRUEFEN: { label: ["Prüfen", "Review", "À vérifier"], color: "#c98a1b" },
  AUFFAELLIG: { label: ["Auffällig", "Flagged", "Signalé"], color: "#b3261e" },
  NICHT_PRUEFBAR: { label: ["Nicht prüfbar", "Not checkable", "Non vérifiable"], color: "#6b7280" },
};
const ORDER = ["SAUBER", "PRUEFEN", "AUFFAELLIG", "NICHT_PRUEFBAR"];
const SHOW = 60;
const MARK = { excluded: "✓", partial: "½", open: "?", refuted: "✗" };

function methodCell(r) {
  if (!r.hzTier) return "–";
  const marks = Object.entries(HZ_SCENARIOS).map(([key, label]) => {
    const sc = r.scenarios?.[key];
    if (!sc) return "";
    const why = [...(sc.basis || []), ...(sc.missing?.length ? [`${tr("fehlt", "missing", "manque")}: ${sc.missing.join(", ")}`] : [])].join("; ");
    return `<span class="bv-sc ls-${sc.state}" title="${tr(...label)}: ${why}"><span class="ls-mark">${MARK[sc.state] || "?"}</span></span>`;
  }).join("");
  return `<strong>${r.hzTier}</strong> <span class="bv-sc-row">${marks}</span>`;
}
const state = { loading: false, payload: null, error: null, filter: "SAUBER" };

// Count per status and the candidates of one status, best evidence first (pure, tested).
export function summarize(rows = []) {
  const counts = Object.fromEntries(ORDER.map((s) => [s, 0]));
  const flagCounts = {};
  rows.forEach((row) => {
    counts[row.status] = (counts[row.status] || 0) + 1;
    (row.flags || []).forEach((flag) => { flagCounts[flag] = (flagCounts[flag] || 0) + 1; });
  });
  return { counts, flagCounts };
}

export function rowsOf(rows = [], status = "SAUBER") {
  return rows.filter((row) => status === "ALL" || row.status === status)
    .sort((a, b) => (a.hard ?? 99) - (b.hard ?? 99) || (a.soft ?? 99) - (b.soft ?? 99) || Number(b.evidence || 0) - Number(a.evidence || 0));
}

async function load() {
  state.loading = true; state.error = null; render();
  try {
    const response = await fetch(`./hz-deep-search/batch-vetting.json?v=${Date.now()}`);
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    state.payload = await response.json();
  } catch (error) {
    state.error = String(error.message || error);
  }
  state.loading = false; render();
}

function flagChip(flag, rules) {
  const hard = Boolean(rules.hard?.[flag]);
  const title = rules.hard?.[flag] || rules.soft?.[flag] || flag;
  return `<span class="bv-flag ${hard ? "bv-hard" : "bv-soft"}" title="${title}">${flag}</span>`;
}

function row(r, rules) {
  const status = STATUS[r.status] || STATUS.NICHT_PRUEFBAR;
  const flags = (r.flags || []).map((flag) => flagChip(flag, rules)).join(" ") || (r.reason ? `<span class="mini">${r.reason}</span>` : "–");
  const n = r.notes || {};
  const info = [
    n.sap_deficit_sigma !== undefined ? `SAP ${n.sap_measured_ppm}/${n.sap_expected_ppm} ppm` : "",
    n.tic_contratio !== undefined ? `${tr("Fremdlicht", "contamination", "contamination")} ${n.tic_contratio}` : "",
    n.t14_h !== undefined ? `T14 ${n.t14_h}/${n.t14_max_h} h` : "",
    n.gap_events ? `${tr("Lücken", "gaps", "lacunes")} ${n.gap_events}` : "",
  ].filter(Boolean).join(" · ");
  return `<tr>
      <td><button class="link-button" type="button" data-select-tic="${Number(r.tic)}">TIC ${Number(r.tic)}</button></td>
      <td>${Number(r.evidence || 0).toFixed(1)}</td>
      <td>${r.period ? Number(r.period).toFixed(1) : "–"}</td>
      <td>${r.rp_earth ? Number(r.rp_earth).toFixed(1) : "–"}</td>
      <td>${r.n_dip ?? "–"}</td>
      <td>${methodCell(r)}</td>
      <td><span class="bv-status" style="--bv:${status.color}">${tr(...status.label)}</span></td>
      <td>${flags}${info ? `<div class="mini">${info}</div>` : ""}</td>
    </tr>`;
}

export function renderAdminBatchVet() {
  render();
}

function render() {
  const mount = document.getElementById("adminBatchVet");
  if (!mount) return;
  const intro = `<h3>${tr("Test: automatische Vorprüfung der HZ-Kandidaten", "Test: automatic pre-vetting of HZ candidates", "Test : pré-vérification automatique des candidats ZH")}</h3>
    <p class="mini">${tr(
      "Für jeden aktiven HZ-Kandidaten lief die vertiefte Prüfung (deep_check.py). Die Regeln stammen aus den Handprüfungen vom 18.–20.12.2026: Jedes bekannte Falsch-Positiv schlägt an, TOI-2493.01 bleibt sauber. Harte Warnzeichen (rot) sprechen meist für einen Fehlalarm, weiche (gelb) sind Hinweise. Ein Warnzeichen ist ein Grund zum Hinsehen, kein Urteil; fehlende Daten erzeugen kein Warnzeichen. Nur für den Admin; Evidenz, Farbe und öffentliche Tier-Liste bleiben unverändert.",
      "The deep check (deep_check.py) ran for every active HZ candidate. The rules come from the manual checks of 18–20 Dec 2026: every known false positive is flagged, TOI-2493.01 stays clean. Hard flags (red) mostly indicate a false alarm, soft ones (yellow) are hints. A flag is a reason to look, not a verdict; missing data raise no flag. Admin only; evidence, colour and the public tier list are unchanged.",
      "La vérification approfondie (deep_check.py) a été exécutée pour chaque candidat ZH actif. Les règles proviennent des vérifications manuelles du 18 au 20.12.2026 : chaque faux positif connu est signalé, TOI-2493.01 reste propre. Les signaux forts (rouges) indiquent le plus souvent une fausse alerte, les faibles (jaunes) sont des indices. Un signal est une raison de regarder, pas un verdict ; les données manquantes n’en créent aucun. Admin uniquement."
    )}</p>`;
  if (!state.payload) {
    const body = state.loading ? `<p class="mini">${tr("Lade …", "Loading …", "Chargement …")}</p>`
      : `${state.error ? `<p class="mini">${tr("Noch keine Ergebnisse", "No results yet", "Pas encore de résultats")} (${state.error})</p>` : ""}<button class="small-button" type="button" data-bv-load>${tr("Ergebnisse laden", "Load results", "Charger les résultats")}</button>`;
    setHtml(mount, `${intro}${body}`);
    return;
  }
  const rows = state.payload.candidates || [];
  const rules = state.payload.rules || {};
  const { counts, flagCounts } = summarize(rows);
  const tabs = ORDER.map((s) => `<button class="tier-tab${state.filter === s ? " active" : ""}" type="button" data-bv-filter="${s}" style="--tile:${STATUS[s].color}">${tr(...STATUS[s].label)} <strong>${formatNumber(counts[s] || 0)}</strong></button>`).join("");
  const list = rowsOf(rows, state.filter);
  const table = list.length ? `<div class="bv-table-wrap"><table class="bv-table"><thead><tr>
      <th>TIC</th><th>E</th><th>P (d)</th><th>Rp (R⊕)</th><th>${tr("Ereignisse", "Events", "Événements")}</th><th title="${tr("Doppelstern auf dem Stern · im Hintergrund · Dreifachsystem · Systematik", "On-target binary · background binary · triple · systematics", "Binaire sur la cible · d’arrière-plan · triple · systématique")}">${tr("HZ-Stufe (Methoden)", "HZ tier (methods)", "Tier ZH (méthodes)")}</th><th>Status</th><th>${tr("Warnzeichen", "Flags", "Signaux")}</th></tr></thead>
      <tbody>${list.slice(0, SHOW).map((r) => row(r, rules)).join("")}</tbody></table></div>
      ${list.length > SHOW ? `<p class="mini">${tr(`Gezeigt: ${SHOW} von ${formatNumber(list.length)} (sortiert nach Warnzeichen, dann Evidenz)`, `Shown: ${SHOW} of ${formatNumber(list.length)} (sorted by flags, then evidence)`, `Affichés : ${SHOW} sur ${formatNumber(list.length)}`)}</p>` : ""}`
    : `<p class="mini">–</p>`;
  const ruleList = (kind) => Object.entries(rules[kind] || {}).map(([flag, text]) => `<li>${flagChip(flag, rules)} ${text} <span class="mini">(${formatNumber(flagCounts[flag] || 0)})</span></li>`).join("");
  setHtml(mount, `${intro}
    <p class="mini">${tr("Stand", "As of", "État")}: ${state.payload.generatedAt || "–"} · ${formatNumber(rows.length)} ${tr("Kandidaten", "candidates", "candidats")}</p>
    <div class="tier-tab-group bv-tabs">${tabs}</div>
    ${table}
    <details class="bv-rules"><summary>${tr("Regeln", "Rules", "Règles")}</summary>
      <p class="mini"><strong>${tr("Hart", "Hard", "Forts")}</strong></p><ul class="bv-rule-list">${ruleList("hard")}</ul>
      <p class="mini"><strong>${tr("Weich", "Soft", "Faibles")}</strong></p><ul class="bv-rule-list">${ruleList("soft")}</ul>
      <p class="mini">${tr("Sauber: kein Warnzeichen · Prüfen: genau ein weiches · Auffällig: ein hartes oder mindestens zwei weiche.", "Clean: no flag · Review: exactly one soft · Flagged: one hard or at least two soft.", "Propre : aucun signal · À vérifier : un seul faible · Signalé : un fort ou au moins deux faibles.")}</p>
      <p class="mini">${tr("HZ-Stufe nach unabhängigen Methoden (Venner et al. 2026), Reihenfolge der Zeichen: Doppelstern auf dem Stern (Radialgeschwindigkeit; Astrometrie zählt halb) · im Hintergrund (PRF und Aufnahmen; Lichtschwerpunkt zählt halb) · Dreifachsystem (Astrometrie, Radialgeschwindigkeit, Aufnahmen) · Systematik (Lichtkurven-Vorprüfung). ✓ ausgeschlossen · ½ teilweise · ? nicht gemessen (kein Minuspunkt) · ✗ widerlegt. S nur, wenn alle vier ausgeschlossen sind; eine saubere Lichtkurve allein reicht höchstens für B.",
        "HZ tier from independent methods (Venner et al. 2026), order of the marks: on-target binary (radial velocity; astrometry counts half) · background (PRF and imaging; centroid counts half) · triple (astrometry, radial velocity, imaging) · systematics (light-curve pre-vetting). ✓ excluded · ½ partial · ? not measured (no penalty) · ✗ refuted. S only if all four are excluded; a clean light curve alone reaches at most B.",
        "Tier ZH selon des méthodes indépendantes (Venner et al. 2026) : binaire sur la cible · d’arrière-plan · triple · systématique. ✓ exclu · ½ partiel · ? non mesuré · ✗ réfuté. S seulement si les quatre sont exclus ; une courbe de lumière propre seule mène au plus à B.")}</p>
    </details>`);
}

// the admin view is rendered on every admin refresh (every 30 s): replace it only when it changed
function setHtml(mount, html) {
  if (mount.dataset.html !== html) { mount.innerHTML = html; mount.dataset.html = html; }
}

export function handleAdminBatchVetClick(event) {
  if (event.target.closest("[data-bv-load]")) { if (!state.loading) load(); return true; }
  const filter = event.target.closest("[data-bv-filter]");
  if (filter) { state.filter = filter.dataset.bvFilter; render(); return true; }
  return false;
}
