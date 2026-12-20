// Admin test view "RV archive": public archive radial velocities (DACE) of the brighter survey K dwarfs
// (special/rv_archive/rv_archive_search.py, data: data/hz-deep-search/rv-archive.json). Per star: signals, trends,
// and the minimum mass the RVs exclude in the star's habitable zone. Admin only, experimental: an RV peak is a hint,
// not a planet (activity and rotation produce peaks too); missing RVs are no evidence against a planet.
import { tr, formatNumber } from '../i18n.js';

export const RV_STATUS = {
  SIGNAL_IN_HZ: { label: ["Signal in der HZ", "Signal in the HZ", "Signal dans la ZH"], color: "#1f6fb2" },
  SIGNAL: { label: ["Signal", "Signal", "Signal"], color: "#5c8cf6" },
  BEKANNTER_PLANET: { label: ["Bekannter Planet", "Known planet", "Planète connue"], color: "#7a4cc2" },
  TREND: { label: ["Trend", "Trend", "Tendance"], color: "#c98a1b" },
  BEGLEITER_HINWEIS: { label: ["Begleiter (km/s)", "Companion (km/s)", "Compagnon (km/s)"], color: "#b3261e" },
  RUHIG: { label: ["Ruhig", "Quiet", "Calme"], color: "#1f8a4c" },
  ZU_WENIGE_RV: { label: ["Zu wenige RVs", "Too few RVs", "Trop peu de VR"], color: "#6b7280" },
};
const ORDER = ["SIGNAL_IN_HZ", "SIGNAL", "BEKANNTER_PLANET", "TREND", "BEGLEITER_HINWEIS", "RUHIG", "ZU_WENIGE_RV"];
const SHOW = 60;
const state = { loading: false, payload: null, error: null, filter: "SIGNAL_IN_HZ" };

export function countByStatus(stars = []) {
  const counts = Object.fromEntries(ORDER.map((s) => [s, 0]));
  stars.forEach((s) => { if (s.status in counts) counts[s.status] += 1; });
  return counts;
}

// stars of one status: the most informative first (lowest HZ mass limit, then most RVs)
export function starsOf(stars = [], status = "SIGNAL_IN_HZ") {
  return stars.filter((s) => s.status === status)
    .sort((a, b) => (a.hz_msini_limit_median ?? 1e9) - (b.hz_msini_limit_median ?? 1e9) || Number(b.n || 0) - Number(a.n || 0));
}

async function load() {
  state.loading = true; state.error = null; render();
  try {
    const response = await fetch(`./hz-deep-search/rv-archive.json?v=${Date.now()}`);
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    state.payload = await response.json();
  } catch (error) {
    state.error = String(error.message || error);
  }
  state.loading = false; render();
}

const fap = (v) => (v == null ? "–" : v < 1e-4 ? "<0,0001" : Number(v).toFixed(4));

function row(s) {
  const hz = s.hz_best ? `${s.hz_best.period} d (FAP ${fap(s.hz_best.fap)})` : "–";
  return `<tr>
      <td><button class="link-button" type="button" data-select-tic="${Number(s.tic)}">TIC ${Number(s.tic)}</button><div class="mini">${s.target || ""}${(s.known_planets || []).length ? ` · ${s.known_planets.map((k) => k.name).join(", ")}` : ""}</div></td>
      <td>${s.tmag != null ? Number(s.tmag).toFixed(1) : "–"}</td>
      <td>${s.n ?? "–"}</td>
      <td>${s.baseline_d != null ? formatNumber(Math.round(s.baseline_d)) : "–"}</td>
      <td>${s.rms_ms ?? "–"}</td>
      <td>${s.best_period_d ?? "–"} d<div class="mini">FAP ${fap(s.best_fap)}</div></td>
      <td>${hz}<div class="mini">${(s.hz_range_d || []).map((v) => Math.round(v)).join("–")} d</div></td>
      <td>${s.hz_msini_limit_median != null ? `${s.hz_msini_limit_median} M⊕` : "–"}</td>
    </tr>`;
}

export function renderAdminRvArchive() {
  render();
}

function render() {
  const mount = document.getElementById("adminRvArchive");
  if (!mount) return;
  const intro = `<h3>${tr("Test: Radialgeschwindigkeiten aus öffentlichen Archiven", "Test: radial velocities from public archives", "Test : vitesses radiales des archives publiques")}</h3>
    <p class="mini">${tr(
      "Öffentliche RVs (DACE: HARPS, HARPS-N, ESPRESSO, CORALIE …) der helleren Survey-K-Zwerge (Tmag < 10). Je Stern: Nullpunkt pro Messreihe, Trend, Periodogramm der Reste mit Fehlalarmwahrscheinlichkeit (FAP) und die Mindestmasse (M sin i), die die Daten in der HZ des Sterns ausschließen (Injektion bei 1 % FAP). Ein RV-Signal ist ein Hinweis, kein Planet: Aktivität und Rotation erzeugen ebenfalls Signale. Fehlende RVs sind kein Beleg gegen einen Planeten. Nur für den Admin.",
      "Public RVs (DACE: HARPS, HARPS-N, ESPRESSO, CORALIE …) of the brighter survey K dwarfs (Tmag < 10). Per star: zero point per series, trend, periodogram of the residuals with false-alarm probability (FAP) and the minimum mass (M sin i) the data exclude in the star's HZ (injection at 1 % FAP). An RV signal is a hint, not a planet: activity and rotation produce signals too. Missing RVs are no evidence against a planet. Admin only.",
      "VR publiques (DACE : HARPS, HARPS-N, ESPRESSO, CORALIE …) des naines K les plus brillantes du relevé (Tmag < 10). Par étoile : point zéro par série, tendance, périodogramme des résidus avec probabilité de fausse alarme (FAP) et masse minimale (M sin i) exclue dans la ZH (injection à 1 % FAP). Un signal VR est un indice, pas une planète. Admin uniquement."
    )}</p>`;
  if (!state.payload) {
    const body = state.loading ? `<p class="mini">${tr("Lade …", "Loading …", "Chargement …")}</p>`
      : `${state.error ? `<p class="mini">${tr("Noch keine Ergebnisse", "No results yet", "Pas encore de résultats")} (${state.error})</p>` : ""}<button class="small-button" type="button" data-rv-load>${tr("Ergebnisse laden", "Load results", "Charger les résultats")}</button>`;
    setHtml(mount, `${intro}${body}`);
    return;
  }
  const stars = state.payload.stars || [];
  const counts = countByStatus(stars);
  const tabs = ORDER.map((s) => `<button class="tier-tab${state.filter === s ? " active" : ""}" type="button" data-rv-filter="${s}" style="--tile:${RV_STATUS[s].color}">${tr(...RV_STATUS[s].label)} <strong>${formatNumber(counts[s] || 0)}</strong></button>`).join("");
  const list = starsOf(stars, state.filter);
  const table = list.length ? `<div class="bv-table-wrap"><table class="bv-table"><thead><tr>
      <th>TIC</th><th>Tmag</th><th>RVs</th><th>${tr("Basis (d)", "Baseline (d)", "Base (j)")}</th><th>${tr("Rest (m/s)", "rms (m/s)", "rms (m/s)")}</th>
      <th>${tr("Stärkste Periode", "Strongest period", "Période la plus forte")}</th><th>${tr("Stärkste in der HZ", "Strongest in the HZ", "La plus forte en ZH")}</th>
      <th>${tr("HZ ausgeschlossen ab", "HZ excluded above", "ZH exclue au-delà de")}</th></tr></thead>
      <tbody>${list.slice(0, SHOW).map(row).join("")}</tbody></table></div>
      ${list.length > SHOW ? `<p class="mini">${tr(`Gezeigt: ${SHOW} von ${formatNumber(list.length)}`, `Shown: ${SHOW} of ${formatNumber(list.length)}`, `Affichés : ${SHOW} sur ${formatNumber(list.length)}`)}</p>` : ""}`
    : `<p class="mini">–</p>`;
  setHtml(mount, `${intro}
    <p class="mini">${tr("Stand", "As of", "État")}: ${state.payload.generatedAt || "–"} · ${formatNumber(state.payload.checked || 0)} ${tr("Sterne abgefragt", "stars queried", "étoiles interrogées")} · ${formatNumber((state.payload.counts || {}).KEINE_RV || 0)} ${tr("ohne öffentliche RVs", "without public RVs", "sans VR publiques")}</p>
    <div class="tier-tab-group bv-tabs">${tabs}</div>${table}`);
}

function setHtml(mount, html) {
  if (mount.dataset.html !== html) { mount.innerHTML = html; mount.dataset.html = html; }
}

export function handleAdminRvArchiveClick(event) {
  if (event.target.closest("[data-rv-load]")) { if (!state.loading) load(); return true; }
  const filter = event.target.closest("[data-rv-filter]");
  if (filter) { state.filter = filter.dataset.rvFilter; render(); return true; }
  return false;
}
