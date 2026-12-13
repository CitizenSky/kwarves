// HZ Deep Search page: experimental research area, separate data (hz-deep-search/targets.json) and no
// access to production state. Locked with a password as a privacy screen only.
import { verifyAdminLogin } from '../logic/adminAuth.js';
import { HZ_DEEP_CREDENTIAL } from './credential.js';
import { LABEL, STATUS, STR_CLASS, TEXT } from './text.js';

const LANGUAGE_KEY = "kwarves_ui_language_v1"; // shared with the main dashboard (src/state.js)
const UNLOCK_KEY = "kwarves_hz_deep_unlocked_v1";
const LANGS = ["de", "en", "fr"];
let lang = LANGS.includes(read(localStorage, LANGUAGE_KEY)) ? read(localStorage, LANGUAGE_KEY) : "de";
let payload = null;

function read(store, key) {
  try { return store.getItem(key); } catch { return null; }
}
function write(store, key, value) {
  try { store.setItem(key, value); } catch { /* private mode: works without storage */ }
}
const t = (key) => (TEXT[key] || [key])[LANGS.indexOf(lang)] ?? key;
const label = (key) => (LABEL[key] || [key, key, key])[LANGS.indexOf(lang)] ?? key;
const status = (key) => (STATUS[key] || [key, key, key])[LANGS.indexOf(lang)] ?? key;
const esc = (value) => String(value ?? "–").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const num = (value, digits = 2) => (Number.isFinite(Number(value)) ? Number(value).toLocaleString(lang, { maximumFractionDigits: digits }) : "–");

function applyStaticText() {
  document.documentElement.lang = lang;
  document.querySelectorAll("[data-t]").forEach((node) => { node.textContent = t(node.dataset.t); });
  document.getElementById("hzdLang").value = lang;
}

function rows(pairs) {
  return `<dl>${pairs.map(([name, value]) => `<dt>${esc(label(name))}</dt><dd>${value}</dd>`).join("")}</dl>`;
}

function renderKpcd(k) {
  if (!k) return "";
  const rows = k.aliases.map((a) => `<tr><td>${num(a.factor, 2)}×</td><td>${num(a.period, 2)} d</td><td>${a.covered}</td>
    <td>${a.statistic == null ? "–" : num(a.statistic, 1)}</td><td>${a.chi2 == null ? "–" : `${num(a.chi2, 1)}/${a.dof}`}</td>
    <td>${a.transits.map((x) => num(x.depth * 1e6, 0)).join(", ")}</td></tr>`).join("");
  return `<h4>${t("kpcd")}</h4><p class="hzd-small">${t("kpcdNote")}</p><div style="overflow-x:auto"><table class="hzd-table">
    <thead><tr><th>${label("Faktor")}</th><th>P</th><th>${label("in Daten")}</th><th>S</th><th>χ²/dof</th><th>${label("Tiefen je Transit")}</th></tr></thead>
    <tbody>${rows}</tbody></table></div>`;
}

function renderTarget(target) {
  const p = target.production, hz = target.hz, ph = target.physics;
  const masses = ph.masses.map((m) => `<tr><td>${num(m.massEarth, 0)} M⊕</td><td>${num(m.rvSemiAmplitudeMs)} m/s</td>
    <td class="${m.rv === "MEASURABLE" ? "hzd-ok" : "hzd-no"}">${status(m.rv)}</td><td>${num(m.astrometricSignalUas)} µas</td>
    <td class="${m.astrometry === "MEASURABLE" ? "hzd-ok" : "hzd-no"}">${status(m.astrometry)}</td></tr>`).join("");
  return `<article class="hzd-card">
    <h3>TIC ${esc(target.tic)}</h3>
    ${target.finding ? `<p class="hzd-notice"><strong>${t("finding")}:</strong> ${esc(target.finding[LANGS.indexOf(lang)])}</p>` : ""}
    <p><strong>${t("question")}:</strong> ${esc(Array.isArray(target.question) ? target.question[LANGS.indexOf(lang)] : target.question)}</p>
    <div class="hzd-grid">
      <div><h4>${t("production")}</h4>${rows([
        ["HZ", esc(p.hz)], ["P", `${num(p.period, 4)} d`], ["Rp", `${num(p.radius)} R⊕`], ["SNR", num(p.snr, 1)],
        ["Transits", `${esc(p.visibleTransits)}/${esc(p.transits)}`], ["Sektoren", esc(p.observedSectorCount)],
        ["Score", `${num(p.evidenceScore, 1)} / Signal ${num(p.localSignalScore, 0)}`], ["Matrix", esc(p.matrixStatus)],
        ["Form", esc(p.transitShape)], ["Einzeltransit-Suche", esc(p.singleTransitSearchStatus)]])}</div>
      <div><h4>${t("hz")}</h4>${rows([
        ["Klasse", esc(hz.class)], ["1σ-Bereich", esc((hz.classRange || []).join(" – "))],
        ["Teff", `${num(p.teff, 0)} K`], ["L", `${num(hz.luminositySun, 3)} L☉`], ["M", `${num(hz.massSun)} M☉`],
        ["a", `${num(hz.semiMajorAxisAu, 3)} AU`], ["S", `${num(hz.insolationEarth)} S⊕ (±${num(hz.insolationSigmaRel * 100, 0)} %)`],
        ["Konservativ", `${num(hz.consInnerDays, 0)}–${num(hz.consOuterDays, 0)} d`], ["Parameter", esc(hz.parameterStatus)]])}</div>
      <div><h4>${t("physics")}</h4>${rows([
        ["Tiefe erwartet/gemessen", `${num(ph.expectedDepthPpm, 0)} / ${num(ph.measuredDepthPpm, 0)} ppm`],
        ["Dauer zentral/gemessen", `${num(ph.centralDurationHours, 1)} / ${num(ph.measuredDurationHours, 1)} h`],
        ["Stoßparameter b", num(ph.impactParameterIfCircular)], ["a/R*", num(ph.aOverRstar, 0)],
        ["Transitwahrscheinlichkeit", `${num(ph.transitProbability * 100)} %`]])}</div>
    </div>
    <h4>${t("measurable")}</h4>
    <table class="hzd-table"><thead><tr><th>${label("Masse")}</th><th>RV K</th><th>RV</th><th>${label("Astrometrie")}</th><th>Gaia</th></tr></thead><tbody>${masses}</tbody></table>
    <p class="hzd-small">${t("notMeasurableNote")}</p>
    ${renderKpcd(payload.kpcd?.[target.tic])}
    <h4>${t("lightcurve")}</h4>
    ${p.lightcurveImg ? `<img src="${esc(p.lightcurveImg)}" alt="Lichtkurve TIC ${esc(target.tic)}" loading="lazy" />` : ""}
    ${p.individualTransitPlotPath ? `<img src="${esc(p.individualTransitPlotPath)}" alt="Einzeltransits TIC ${esc(target.tic)}" loading="lazy" />` : ""}
  </article>`;
}

function render() {
  applyStaticText();
  if (!payload) return;
  document.getElementById("hzdTargets").innerHTML = payload.targets.map(renderTarget).join("");
  renderStrReview(payload.strReview);
  document.getElementById("hzdCompare").innerHTML = renderCompare(payload.compare);
  document.getElementById("hzdCalibration").innerHTML = renderCalibration(payload.calibration);
  document.getElementById("hzdMethods").innerHTML = `<table class="hzd-table"><tbody>${payload.methods
    .map((m) => `<tr><td>${esc(m.id)}</td><td>${esc(label(m.family))}</td><td>${status(m.status)}</td></tr>`).join("")}</tbody></table>`;
}

function renderCalibration(calibration) {
  const runs = calibration?.runs || [];
  if (!runs.length) return "";
  return runs.slice(-3).reverse().map((run) => run.results.map((r) => {
    const bins = Object.entries(r.completenessByRadius || {});
    const head = run.thresholds.map((thr) => `<th>SNR ≥ ${num(thr, 0)}</th>`).join("");
    const rows = bins.map(([bin, v]) => `<tr><td>${esc(bin)} R⊕ (${v.trials})</td>${run.thresholds.map((thr) => `<td>${num(v[`snr${thr}`] * 100, 0)} %</td>`).join("")}</tr>`).join("");
    const alarms = run.thresholds.map((thr) => { const x = r.rates[`snr${thr}`]; return `<td>${x.falseAlarmsMirrored} / ${x.falseAlarmsShifted}</td>`; }).join("");
    return `<article class="hzd-card"><h3>${esc(r.method)} · TIC ${esc(r.tic)}</h3>
      <p class="hzd-small">${esc(run.run)} · ${r.trials} · ${num(r.secondsPerSearch)} s</p>
      <table class="hzd-table"><thead><tr><th>${label("Radius")}</th>${head}</tr></thead>
      <tbody>${rows}<tr><td>${label("Fehlalarme")}</td>${alarms}</tr></tbody></table></article>`;
  }).join("")).join("");
}

function renderCompare(compare) {
  const run = compare?.runs?.at(-1);
  if (!run) return "";
  return run.results.map((r) => {
    const fapHead = run.faps.map((fap) => `<th colspan="5">FAP ${num(fap * 100, 0)} %</th>`).join("");
    const subHead = run.faps.map(() => `<th>${label("Schwellwert")}</th><th>${label("Gesamt")}</th><th>0,5–1</th><th>1–1,5</th><th>1,5–2 R⊕</th>`).join("");
    const rows = Object.entries(r.methods).map(([name, m]) => `<tr><td>${esc(name)}</td>${run.faps.map((fap) => {
      const x = m.fap[String(fap)];
      return `<td>${num(x.threshold, 1)}</td><td>${num(x.completeness * 100, 0)} %</td>${Object.values(x.byRadius).map((v) => `<td>${num(v * 100, 0)} %</td>`).join("")}`;
    }).join("")}</tr>`).join("");
    return `<article class="hzd-card"><h3>TIC ${esc(r.tic)}</h3><p class="hzd-small">${esc(run.run)} · ${r.trials} / ${r.controls}</p>
      <div style="overflow-x:auto"><table class="hzd-table"><thead><tr><th>${label("Methode")}</th>${fapHead}</tr><tr><th></th>${subHead}</tr></thead><tbody>${rows}</tbody></table></div></article>`;
  }).join("");
}

let strFilter = "SINGLE_TRANSIT_CANDIDATE";
const strClass = (key) => (STR_CLASS[key] || [key, key, key])[LANGS.indexOf(lang)] ?? key;

// Single-transit review table (special/hz_deep_search/single_transit_review.py): previous vs new assessment.
function renderStrReview(review) {
  const filter = document.getElementById("hzdStrFilter");
  const out = document.getElementById("hzdStr");
  if (!review || !filter || !out) return;
  const classes = ["SINGLE_TRANSIT_CANDIDATE", "LONG_PERIOD_HINT", "PERIODIC_CANDIDATE", "NO_SIGNAL", "INSUFFICIENT_DATA"];
  filter.innerHTML = [...classes, "ALL"].map((c) => `<button type="button" class="hzd-chip${c === strFilter ? " is-on" : ""}" data-str="${c}">
    ${c === "ALL" ? label("Alle") : strClass(c)} (${c === "ALL" ? review.stars.length : review.counts[c] || 0})</button>`).join("");
  const rows = review.stars.filter((s) => strFilter === "ALL" || s.class === strFilter)
    .map((s) => ({ s, e: (s.events || []).find((e) => !e.flags.length) || (s.events || [])[0] }))
    .sort((a, b) => ((b.e?.snrRed || 0) / (b.s.threshold || 1)) - ((a.e?.snrRed || 0) / (a.s.threshold || 1)));
  out.innerHTML = `<div style="overflow-x:auto"><table class="hzd-table"><thead><tr><th>TIC</th><th>${label("Bisher")}</th><th>${label("Neu")}</th>
    <th>${label("Dauer")}</th><th>${label("Tiefe")}</th><th>${label("SNR rot / Schwelle")}</th><th>CDPP 1 h</th><th>Rp</th>
    <th>${label("Periode")}</th><th>${label("Rp min")}</th><th>${label("Kennzeichen")}</th></tr></thead><tbody>${rows.map(({ s, e }) => {
      const p = s.production || {};
      const per = e?.period?.status === "DISTRIBUTION" ? `${num(e.period.p16, 0)}–${num(e.period.p84, 0)} d` : "–";
      return `<tr><td>${esc(s.tic)}</td><td>${esc(p.matrixStatus)} · ${num(p.evidence, 0)} · ${esc(p.singleTransitStatus)}</td>
        <td><strong>${strClass(s.class)}</strong></td><td>${e ? num(e.durationDays * 24, 1) + " h" : "–"}</td>
        <td>${e ? `${num(e.depthPpm, 0)} ± ${num(e.depthErrorPpm, 0)} ppm` : "–"}</td>
        <td>${e ? `${num(e.snrRed, 1)} / ${num(s.threshold, 1)}` : `– / ${num(s.threshold, 1)}`}</td>
        <td>${s.cdpp1hPpm ? num(s.cdpp1hPpm, 0) + " ppm" : "–"}</td>
        <td>${e?.radiusEarth ? `${num(e.radiusEarth, 1)} ± ${num(e.radiusErrorEarth, 1)} R⊕` : "–"}</td>
        <td>${per}</td><td>${s.rpMinEarth ? num(s.rpMinEarth, 1) + " R⊕" : "–"}</td><td>${esc((e?.flags || []).join(", ") || "–")}</td></tr>`;
    }).join("")}</tbody></table></div>`;
}

document.addEventListener("click", (event) => {
  const chip = event.target.closest("[data-str]");
  if (!chip || !payload) return;
  strFilter = chip.dataset.str;
  renderStrReview(payload.strReview);
});

async function unlock() {
  document.getElementById("hzdLock").hidden = true;
  document.getElementById("hzdContent").hidden = false;
  const response = await fetch(`./hz-deep-search/targets.json?v=${Date.now()}`);
  payload = await response.json();
  payload.kpcd = {};
  for (const target of payload.targets) {
    payload.kpcd[target.tic] = await fetch(`./hz-deep-search/kpcd_TIC_${target.tic}.json?v=${Date.now()}`).then((r) => (r.ok ? r.json() : null)).catch(() => null);
  }
  payload.strReview = await fetch(`./hz-deep-search/single_transit_review.json?v=${Date.now()}`).then((r) => (r.ok ? r.json() : null)).catch(() => null);
  payload.compare = await fetch(`./hz-deep-search/compare.json?v=${Date.now()}`).then((r) => (r.ok ? r.json() : null)).catch(() => null);
  payload.calibration = await fetch(`./hz-deep-search/calibration.json?v=${Date.now()}`).then((r) => (r.ok ? r.json() : null)).catch(() => null);
  render();
}

document.getElementById("hzdLang").addEventListener("change", (event) => {
  lang = event.target.value;
  write(localStorage, LANGUAGE_KEY, lang);
  render();
});

document.getElementById("hzdLock").addEventListener("submit", async (event) => {
  event.preventDefault();
  const ok = await verifyAdminLogin(HZ_DEEP_CREDENTIAL.user, document.getElementById("hzdPassword").value, HZ_DEEP_CREDENTIAL);
  document.getElementById("hzdError").hidden = ok;
  if (ok) {
    write(sessionStorage, UNLOCK_KEY, "1");
    unlock();
  }
});

applyStaticText();
if (read(sessionStorage, UNLOCK_KEY) === "1") unlock();
