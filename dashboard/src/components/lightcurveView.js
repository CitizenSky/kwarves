import { state } from '../state.js';
import { t, formatNumber, formatMaybe, tr } from '../i18n.js';
import { els, data, isSpcPrepCandidate, colorName, countWhere, DASHBOARD_UI_VERSION, isHabitableZoneCandidate } from '../dataLoader.js';
import { matchesCandidate } from './candidateList.js';
import { transitWindowCoverage } from '../logic/transitCoverage.js';

export function curveMatchesFilter(candidate, filter = state.curveFilter) {
  if (filter === "all") return true;
  if (filter === "violet") return isHabitableZoneCandidate(candidate);
  if (filter === "spc-prep") return isSpcPrepCandidate(candidate);
  if (filter === "orange") return candidate.color === "yellow" && !isSpcPrepCandidate(candidate);
  return candidate.color === filter;
}

export function filteredCurves() {
  const term = els.curveSearch ? els.curveSearch.value.trim().toLowerCase() : "";
  return data.lightcurveCandidates.filter((candidate) => {
    const matchesFilter = curveMatchesFilter(candidate, state.curveFilter);
    return matchesFilter && matchesCandidate(candidate, term);
  });
}

export function candidateHasCurveSource(candidate) {
  if (!candidate) return false;
  return Boolean(
    String(candidate.lightcurveImgDeploy || "").trim() ||
    String(candidate.lightcurveImg || "").trim() ||
    String(candidate.lightcurveImgLocal || "").trim() ||
    String(candidate.folder || "").trim()
  );
}

let curveLoadToken = 0;

export function curveForCandidate(candidate) {
  if (!candidate) return null;
  return data.lightcurveCandidates.find((item) => item.tic === candidate.tic) ||
    (candidateHasCurveSource(candidate) ? candidate : null);
}

export function curveFilterCount(filter) {
  return countWhere(data.lightcurveCandidates || [], (candidate) => curveMatchesFilter(candidate, filter));
}

export function renderCurveFilterCounts() {
  document.querySelectorAll("[data-curve-filter]").forEach((button) => {
    const filter = button.dataset.curveFilter;
    const baseLabel = t(`curves_filter_${filter.replace("-", "_")}`);
    button.textContent = `${baseLabel} (${formatNumber(curveFilterCount(filter))})`;
  });
}

export function scrollSelectedCurveIntoView(behavior = "smooth") {
  if (!els.curveList) return;
  const active = els.curveList.querySelector(".curve-item.active");
  if (!active) return;
  const targetTop = active.offsetTop - els.curveList.offsetTop - (els.curveList.clientHeight - active.offsetHeight) / 2;
  els.curveList.scrollTo({
    top: Math.max(0, targetTop),
    behavior
  });
}

export function renderCurves(reset = true, syncScroll = false) {
  const curves = filteredCurves();
  const activeCandidate = state.selectedCandidate || state.selected;
  const selectedFallback = curveForCandidate(activeCandidate);
  if (!activeCandidate) {
    state.selectedCurve = null;
  }
  if (reset || !state.selectedCurve || !curves.some((item) => item.tic === state.selectedCurve.tic)) {
    state.selectedCurve = activeCandidate
      ? curves.find((item) => item.tic === activeCandidate.tic) || selectedFallback || null
      : null;
  }
  if (els.curveList) {
    els.curveList.innerHTML = curves.map((candidate) => `
      <button class="curve-item ${state.selectedCurve && state.selectedCurve.tic === candidate.tic ? "active" : ""}" type="button" data-curve-tic="${candidate.tic}">
        <strong>TIC ${candidate.tic}</strong>
        <span>${colorName(candidate)} · ${candidate.hz || t("not_hz")} · SNR ${candidate.snr}</span>
      </button>
    `).join("");
  }
  renderCurveViewer();
  if (syncScroll && els.curveList) {
    window.requestAnimationFrame(() => scrollSelectedCurveIntoView());
  }
}

export function renderCurveViewer() {
  const candidate = state.selectedCurve;
  if (!candidate) {
    els.curveTitle.textContent = tr("Bitte Kandidaten auswählen", "Please select a candidate", "Veuillez sélectionner un candidat");
    els.curveMeta.textContent = "";
    els.curveImageWrap.innerHTML = `<div class="notice">${tr("Bitte einen Kandidaten auswählen, um die Lichtkurve zu sehen.", "Select a candidate to see its light curve.", "Sélectionnez un candidat pour voir sa courbe de lumière.")}</div>`;
    return;
  }

  function collectCurveSources(item) {
    const sources = [];
    const bustToken = encodeURIComponent(String(data.generatedAt || DASHBOARD_UI_VERSION || Date.now()));
    const push = (src) => {
      const value = String(src || "").trim();
      if (!value) return;
      const sep = value.includes("?") ? "&" : "?";
      const withBust = `${value}${sep}v=${bustToken}`;
      if (!sources.includes(withBust)) sources.push(withBust);
      if (!sources.includes(value)) sources.push(value);
    };
    push(item.lightcurveImgDeploy);
    push(item.lightcurveImg);
    push(item.lightcurveImgLocal);
    const folder = String(item.folder || "").trim();
    if (folder) {
      push(`${folder}/lichtkurven_png/LICHTKURVE_COMBINED.png`);
      push(`../${folder}/lichtkurven_png/LICHTKURVE_COMBINED.png`);
      push(`../../${folder}/lichtkurven_png/LICHTKURVE_COMBINED.png`);
    }
    return sources;
  }

  function coverageNotice(item) {
    if (transitWindowCoverage(item).status !== "NOT_COVERED") return "";
    return tr(
      "Kein erwarteter Transit ist in den Messdaten ausreichend abgedeckt (mit Messpunkten vor, während und nach dem Transit). Im gefalteten Fenster sind deshalb höchstens Teilstücke zu sehen. Eine fehlende Absenkung ist hier kein Hinweis gegen ein Signal.",
      "No expected transit is covered well enough by the measurements (with points before, during and after the transit). The folded window can therefore show partial data at most. A missing dip here is not evidence against a signal.",
      "Aucun transit attendu n’est suffisamment couvert par les mesures (avec des points avant, pendant et après le transit). La fenêtre repliée ne peut donc montrer que des données partielles. L’absence de baisse n’est pas ici une preuve contre un signal."
    );
  }

  function renderMissingCurve(item, triedSources) {
    const triedList = triedSources
      .map((src) => `<li><code>${src}</code></li>`)
      .join("");
    els.curveImageWrap.innerHTML = `
      <div class="notice">
        ${t("curve_load_failed")}<br />
        TIC ${item.tic} · ${item.folder || t("folder_missing")}<br />
        <ul style="margin:8px 0 0 18px; padding:0;">${triedList}</ul>
      </div>
    `;
  }

  els.curveTitle.textContent = `TIC ${candidate.tic}`;
  els.curveMeta.textContent = `${colorName(candidate)} · ${candidate.hz || t("not_hz")} · ${candidate.distance} ly · P ${candidate.period} d`;
  const sources = collectCurveSources(candidate);
  if (!sources.length) {
    renderMissingCurve(candidate, []);
    return;
  }
  els.curveImageWrap.innerHTML = `<div class="notice">${t("loading_curve")}</div>`;
  const tried = [];
  // only the newest selection may change the image: a slower load of a previously selected star is ignored
  const token = ++curveLoadToken;
  const tryLoad = (index) => {
    if (token !== curveLoadToken) return;
    if (index >= sources.length) {
      renderMissingCurve(candidate, tried);
      return;
    }
    const src = sources[index];
    tried.push(src);
    const img = document.createElement("img");
    img.alt = tr(`TIC ${candidate.tic}: TESS-Helligkeitsverlauf, Phasenfaltung und Transitvergrößerung`, `TIC ${candidate.tic}: TESS brightness curve, phase fold and transit zoom`, `TIC ${candidate.tic} : courbe de luminosité TESS, repliement en phase et zoom sur le transit`);
    img.title = tr("Zum Vergrößern anklicken", "Click to enlarge", "Cliquer pour agrandir");
    img.style.cursor = "zoom-in";
    img.addEventListener("click", () => window.open(src, "_blank", "noopener,noreferrer"));
    img.loading = "eager";  // main content of the card; a lazy image off screen would hit the timeout
    let settled = false;
    const settle = (ok) => {
      if (settled || token !== curveLoadToken) return;
      settled = true;
      clearTimeout(timer);
      if (!ok) {
        tryLoad(index + 1);
        return;
      }
      const notice = coverageNotice(candidate);
      if (notice) {
        const box = document.createElement("div");
        box.className = "notice curve-coverage-notice";
        box.textContent = notice;
        els.curveImageWrap.appendChild(box);
      }
    };
    img.onerror = () => settle(false);
    img.onload = () => settle(true);
    els.curveImageWrap.innerHTML = "";
    els.curveImageWrap.appendChild(img);
    const timer = setTimeout(() => settle(false), 15000);
    try {
      img.src = src;
    } catch (_) {
      tryLoad(index + 1);
    }
  };
  try {
    tryLoad(0);
  } catch (_) {
    renderMissingCurve(candidate, tried);
  }
}
