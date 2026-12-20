// Admin test view "PLATO target list": survey K dwarfs in the first PLATO long-duration field LOPS2, ranked for small
// habitable-zone planets (special/plato/plato_hz_targets.py, data: data/hz-deep-search/plato-targets.json).
// A forecast from the PLATO Input Catalogue, not an observation (launch 2027). Admin only.
import { tr, formatNumber } from '../i18n.js';

export const PLATO_STATUS = {
  SAUBER: { label: ["Sauber", "Clean", "Propre"], color: "#1f8a4c" },
  EINGESCHRAENKT: { label: ["Mit Hinweisen", "With caveats", "Avec réserves"], color: "#c98a1b" },
  AUSGESCHLOSSEN: { label: ["Begleiter", "Companion", "Compagnon"], color: "#b3261e" },
};
const ORDER = ["SAUBER", "EINGESCHRAENKT", "AUSGESCHLOSSEN"];
const SHOW = 50;
const state = { loading: false, payload: null, error: null, filter: "SAUBER" };

export function targetsOf(targets = [], status = "SAUBER") {
  return targets.filter((t) => t.status === status).sort((a, b) => (a.rank ?? 1e9) - (b.rank ?? 1e9));
}

async function load() {
  state.loading = true; state.error = null; render();
  try {
    const response = await fetch(`./hz-deep-search/plato-targets.json?v=${Date.now()}`);
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    state.payload = await response.json();
  } catch (error) {
    state.error = String(error.message || error);
  }
  state.loading = false; render();
}

const pct = (v) => (v == null ? "–" : `${Math.round(v * 100)} %`);

function row(t) {
  const extra = [
    t.prime_sample ? tr("Hauptstichprobe", "prime sample", "échantillon principal") : "",
    (t.known_planets || []).length ? tr(`bekannt: ${t.known_planets.join(", ")}`, `known: ${t.known_planets.join(", ")}`, `connues : ${t.known_planets.join(", ")}`) : "",
    t.candidate_hz_class && t.candidate_status === "ACTIVE" ? tr(`TESS-Kandidat (${t.candidate_hz_class})`, `TESS candidate (${t.candidate_hz_class})`, `candidat TESS (${t.candidate_hz_class})`) : "",
  ].filter(Boolean).join(" · ");
  const rv = t.rv_status ? `${t.rv_status}${t.rv_n ? ` (${t.rv_n})` : ""}${t.rv_hz_limit_msini ? ` · ≥ ${t.rv_hz_limit_msini} M⊕` : ""}` : "–";
  return `<tr>
      <td>${t.rank}</td>
      <td><button class="link-button" type="button" data-select-tic="${Number(t.tic)}">TIC ${Number(t.tic)}</button>${extra ? `<div class="mini">${extra}</div>` : ""}</td>
      <td>${t.tmag != null ? Number(t.tmag).toFixed(1) : "–"}</td>
      <td>${t.cameras ?? "–"}</td>
      <td>${(t.hz_cons_days || []).map((v) => Math.round(v)).join("–")} d<div class="mini">${tr("2 Transits", "2 transits", "2 transits")}: ${pct(t.hz_2_transits)} · 3: ${pct(t.hz_3_transits)}</div></td>
      <td><strong>${t.min_radius_hz_inner ?? "–"}</strong> / ${t.min_radius_hz_mid ?? "–"} R⊕</td>
      <td>${rv}</td>
      <td>${(t.flags || []).map((f) => `<span class="bv-flag bv-soft">${f}</span>`).join(" ") || "–"}</td>
    </tr>`;
}

export function renderAdminPlatoTargets() {
  render();
}

function render() {
  const mount = document.getElementById("adminPlatoTargets");
  if (!mount) return;
  const intro = `<h3>${tr("Test: PLATO-Zielliste für kleine HZ-Planeten", "Test: PLATO target list for small HZ planets", "Test : liste de cibles PLATO pour petites planètes en ZH")}</h3>
    <p class="mini">${tr(
      "Unsere K-Zwerge im ersten PLATO-Langzeitfeld LOPS2 (PLATO-Eingangskatalog LOPS2PIC2.2.0.1). Je Stern: Anteil der konservativen HZ mit mindestens 2 bzw. 3 Transits in zwei Jahren und der kleinste Planetenradius, den PLATO dort mit SNR 7,1 findet (innerer Rand / Mitte der HZ; aus dem PIC-Rauschen, mittlere Transitdauer). Sauber: Gaia ohne Begleiter, PIC ohne Doppelstern-, Blend- oder Variabilitätshinweis, keine Begleiter oder starke Aktivität in Archiv-RVs. Prognose aus Katalogdaten, keine Messung; PLATO startet 2027. Nur für den Admin.",
      "Our K dwarfs in PLATO's first long-duration field LOPS2 (PLATO Input Catalogue LOPS2PIC2.2.0.1). Per star: share of the conservative HZ with at least 2 or 3 transits in two years and the smallest planet radius PLATO finds there at SNR 7.1 (inner edge / middle of the HZ; from the PIC noise, mean transit duration). Clean: Gaia without companion, PIC without binary, blend or variability flag, no companion or strong activity in archive RVs. A forecast from catalogue data, not a measurement; PLATO launches in 2027. Admin only.",
      "Nos naines K dans le premier champ longue durée de PLATO, LOPS2 (catalogue d’entrée LOPS2PIC2.2.0.1). Par étoile : part de la ZH conservatrice avec au moins 2 ou 3 transits en deux ans et le plus petit rayon planétaire détectable à SNR 7,1. Prévision à partir du catalogue, pas une mesure ; lancement 2027. Admin uniquement."
    )}</p>`;
  if (!state.payload) {
    const body = state.loading ? `<p class="mini">${tr("Lade …", "Loading …", "Chargement …")}</p>`
      : `${state.error ? `<p class="mini">${tr("Noch keine Ergebnisse", "No results yet", "Pas encore de résultats")} (${state.error})</p>` : ""}<button class="small-button" type="button" data-plato-load>${tr("Zielliste laden", "Load target list", "Charger la liste")}</button>`;
    setHtml(mount, `${intro}${body}`);
    return;
  }
  const targets = state.payload.targets || [];
  const counts = Object.fromEntries(ORDER.map((s) => [s, targetsOf(targets, s).length]));
  const tabs = ORDER.map((s) => `<button class="tier-tab${state.filter === s ? " active" : ""}" type="button" data-plato-filter="${s}" style="--tile:${PLATO_STATUS[s].color}">${tr(...PLATO_STATUS[s].label)} <strong>${formatNumber(counts[s])}</strong></button>`).join("");
  const list = targetsOf(targets, state.filter);
  const table = list.length ? `<div class="bv-table-wrap"><table class="bv-table"><thead><tr>
      <th>#</th><th>TIC</th><th>Tmag</th><th>${tr("Kameras", "Cameras", "Caméras")}</th><th>${tr("Konservative HZ", "Conservative HZ", "ZH conservatrice")}</th>
      <th>${tr("Kleinster Radius", "Smallest radius", "Plus petit rayon")}</th><th>${tr("Archiv-RVs", "Archive RVs", "VR d’archive")}</th><th>${tr("Hinweise", "Caveats", "Réserves")}</th></tr></thead>
      <tbody>${list.slice(0, SHOW).map(row).join("")}</tbody></table></div>
      ${list.length > SHOW ? `<p class="mini">${tr(`Gezeigt: ${SHOW} von ${formatNumber(list.length)}`, `Shown: ${SHOW} of ${formatNumber(list.length)}`, `Affichés : ${SHOW} sur ${formatNumber(list.length)}`)}</p>` : ""}`
    : `<p class="mini">–</p>`;
  setHtml(mount, `${intro}
    <p class="mini">${tr("Stand", "As of", "État")}: ${state.payload.generatedAt || "–"} · PIC ${state.payload.picRelease || ""} · ${formatNumber(state.payload.earthInHz || 0)} ${tr("saubere Sterne mit nachweisbarer Erde in der HZ", "clean stars with a detectable Earth in the HZ", "étoiles propres avec Terre détectable en ZH")}</p>
    <div class="tier-tab-group bv-tabs">${tabs}</div>${table}`);
}

function setHtml(mount, html) {
  if (mount.dataset.html !== html) { mount.innerHTML = html; mount.dataset.html = html; }
}

export function handleAdminPlatoTargetsClick(event) {
  if (event.target.closest("[data-plato-load]")) { if (!state.loading) load(); return true; }
  const filter = event.target.closest("[data-plato-filter]");
  if (filter) { state.filter = filter.dataset.platoFilter; render(); return true; }
  return false;
}
