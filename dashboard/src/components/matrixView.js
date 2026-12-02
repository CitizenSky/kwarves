import { state } from '../state.js';
import { t, formatNumber, formatMaybe, formatFloat, formatSectorList, formatDate, formatMonthYear, labelLegend, labelLegendLocalized, tr } from '../i18n.js';
import { els, data, countWhere, expectedTransits, countBuckets, matrixText, isSpcArt, isSpcPrepCandidate, isSpc, isSpcStrong, isRvNeeded, matrixStatusBucket, visibleMatrixTransits, coveragePercent, isHabitableZoneCandidate } from '../dataLoader.js';
import { publicCandidatePool, publicVisibleCandidates } from './candidateList.js';
import { candidateChip } from './candidateCard.js';
import { singleTransitView, isSingleTransitDetection } from '../logic/singleTransit.js';
import { gaiaReleaseView, hasGaiaReleaseFlag } from '../logic/gaiaReleases.js';
import { isPlatoTarget, platoView } from '../logic/plato.js';
import { earthSimilarityView, earthSimilarityIndex, hzDisplayLabel, isEarthLike } from '../logic/earthSimilarity.js';

export function renderStatRows(rows, maxValue) {
  const max = Math.max(1, maxValue ?? Math.max(...rows.map((row) => row.count), 1));
  return rows.map((row) => `
    <div class="matrix-stat-row">
      <span>${row.label}</span>
      <strong>${formatNumber(row.count)}</strong>
      <span class="matrix-bar"><span style="width:${Math.min(100, (row.count / max) * 100)}%"></span></span>
    </div>
  `).join("");
}

export function renderVisitorTimeline() {
  const candidates = publicVisibleCandidates();
  const observed = countWhere(candidates, (c) => Number(c.observedSectorCount || 0) > 0 || Number(c.matrixSectors || 0) > 0);
  const year8 = countWhere(candidates, (c) => (c.plannedSectors || []).length > 0);
  const newSectors = countWhere(candidates, (c) => Number(c.newSectors?.length || 0) > 0);
  const timelineCopy = {
    de: [
      ["Vorhandene Sektoren", observed, "Kandidaten mit Sektor-/Matrixdaten"],
      ["LIVE_NOW", countWhere(candidates, (c) => c.recheckStatus === "LIVE_NOW"), "aktueller laufender Sektor"],
      ["UPCOMING", countWhere(candidates, (c) => c.recheckStatus === "UPCOMING"), "kommende Beobachtung geplant"],
      ["WAITING_DATA", countWhere(candidates, (c) => c.recheckStatus === "WAITING_DATA"), "Datenveröffentlichung abwarten"],
      ["FFI_DATA_AVAILABLE", countWhere(candidates, (c) => c.recheckStatus === "FFI_DATA_AVAILABLE"), "Stern nur in Vollbild-Daten (FFI), nicht in unserer 2-Minuten-Analyse"],
      ["Sektoren ab S97 im Blickfeld", year8, "Kamera-Footprint laut tess-point"],
      ["Neue Sektoren", newSectors, "später für Rechecks nutzbar"]
    ],
    en: [
      ["Existing sectors", observed, "candidates with sector/matrix data"],
      ["LIVE_NOW", countWhere(candidates, (c) => c.recheckStatus === "LIVE_NOW"), "current running sector"],
      ["UPCOMING", countWhere(candidates, (c) => c.recheckStatus === "UPCOMING"), "upcoming observation planned"],
      ["WAITING_DATA", countWhere(candidates, (c) => c.recheckStatus === "WAITING_DATA"), "waiting for data release"],
      ["FFI_DATA_AVAILABLE", countWhere(candidates, (c) => c.recheckStatus === "FFI_DATA_AVAILABLE"), "star only in full-frame images (FFI), not in our 2-min analysis"],
      ["Sectors from S97 on silicon", year8, "camera footprint from tess-point"],
      ["New sectors", newSectors, "usable for later rechecks"]
    ],
    fr: [
      ["Secteurs existants", observed, "candidats avec données de secteur/matrice"],
      ["LIVE_NOW", countWhere(candidates, (c) => c.recheckStatus === "LIVE_NOW"), "secteur actuellement en cours"],
      ["UPCOMING", countWhere(candidates, (c) => c.recheckStatus === "UPCOMING"), "observation à venir planifiée"],
      ["WAITING_DATA", countWhere(candidates, (c) => c.recheckStatus === "WAITING_DATA"), "attente de la publication des données"],
      ["FFI_DATA_AVAILABLE", countWhere(candidates, (c) => c.recheckStatus === "FFI_DATA_AVAILABLE"), "étoile seulement dans les images plein champ (FFI), hors de notre analyse 2 min"],
      ["Secteurs dès S97 sur le capteur", year8, "empreinte des caméras selon tess-point"],
      ["Nouveaux secteurs", newSectors, "utilisables pour des revérifications ultérieures"]
    ]
  };
  const cards = timelineCopy[state.lang] || timelineCopy.de;
  els.visitorTimeline.innerHTML = cards.map(([label, value, note]) => `
    <article class="timeline-card"><span>${label}</span><strong>${formatNumber(value)}</strong><p class="mini">${note}</p></article>
  `).join("");
}

export function renderLabelLegend() {
  const meanings = labelLegendLocalized[state.lang] || labelLegendLocalized.de;
  els.labelLegendRows.innerHTML = labelLegend.map(([label, meaning]) => `
    <tr><td><strong>${label}</strong></td><td>${meanings[label] || meaning}</td></tr>
  `).join("");
}

export function renderMatrixStats() {
  const candidates = publicCandidatePool();
  const copy = {
    de: {
      kpis: {
        total_scanned: "gesamt gescannt",
        total_candidates: "Kandidaten gesamt",
        total_spc: "SPC",
        total_spc_strong: "starke SPC",
        total_spc_prep_yellow: "SPC Prep gelb",
        total_hz: "HZ gesamt",
        total_earth_like: "erdähnlich (falls Planet)",
        total_single_transit: "Einzel-/Doppeltransits",
        total_gaia_flag: "Gaia DR3/DR4-Hinweise",
        total_plato: "im PLATO-Feld",
        total_rv_needed: "RV benötigt",
        total_rejected: "abgelehnt",
        total_needs_more_data: "mehr Daten nötig"
      },
      pipeline: "Pipeline-Funnel",
      status: "Status-Verteilung",
      hz: "HZ-Statistik",
      falsePositive: "False-Positive-Gründe",
      distance: "Entfernungsklassen",
      radius: "Planetengrößen",
      top: "Top Kandidaten",
      earth: "Erdähnlichste Kandidaten (ESI, falls Planet)",
      single: "Einzel-/Doppeltransits (lange Perioden, Folgeziele)",
      gaia: "Gaia DR3/DR4-Abgleich (Prüffälle)",
      plato: "Im PLATO-Feld LOPS2 (Katalog, Start 2027)",
      tess: "TESS-Abdeckung",
      distanceColumn: "Distanz",
      noHits: "Keine Treffer",
      spcArtHigh: "SPC_ART hoher Score"
    },
    en: {
      kpis: {
        total_scanned: "total scanned",
        total_candidates: "total candidates",
        total_spc: "SPC",
        total_spc_strong: "strong SPC",
        total_spc_prep_yellow: "yellow SPC prep",
        total_hz: "HZ total",
        total_earth_like: "Earth-like (if planet)",
        total_single_transit: "single/duo transits",
        total_gaia_flag: "Gaia DR3/DR4 hints",
        total_plato: "in PLATO field",
        total_rv_needed: "RV needed",
        total_rejected: "rejected",
        total_needs_more_data: "needs more data"
      },
      pipeline: "Pipeline funnel",
      status: "Status distribution",
      hz: "HZ statistics",
      falsePositive: "False-positive reasons",
      distance: "Distance classes",
      radius: "Planet sizes",
      top: "Top candidates",
      earth: "Most Earth-like candidates (ESI, if planet)",
      single: "Single/duo transits (long periods, follow-up targets)",
      gaia: "Gaia DR3/DR4 comparison (review cases)",
      plato: "In PLATO field LOPS2 (catalogue, launch 2027)",
      tess: "TESS coverage",
      distanceColumn: "Distance",
      noHits: "No matches",
      spcArtHigh: "High-score SPC_ART"
    },
    fr: {
      kpis: {
        total_scanned: "total analysé",
        total_candidates: "candidats au total",
        total_spc: "SPC",
        total_spc_strong: "SPC forts",
        total_spc_prep_yellow: "SPC prep jaune",
        total_hz: "total HZ",
        total_earth_like: "analogues terrestres (si planète)",
        total_single_transit: "transits uniques/doubles",
        total_gaia_flag: "indices Gaia DR3/DR4",
        total_plato: "dans le champ PLATO",
        total_rv_needed: "RV requis",
        total_rejected: "rejetés",
        total_needs_more_data: "données supplémentaires requises"
      },
      pipeline: "Entonnoir du pipeline",
      status: "Distribution des statuts",
      hz: "Statistiques HZ",
      falsePositive: "Raisons de faux positif",
      distance: "Classes de distance",
      radius: "Tailles planétaires",
      top: "Top candidats",
      earth: "Candidats les plus proches de la Terre (ESI, si planète)",
      single: "Transits uniques/doubles (longues périodes, cibles de suivi)",
      gaia: "Comparaison Gaia DR3/DR4 (cas à examiner)",
      plato: "Dans le champ PLATO LOPS2 (catalogue, lancement 2027)",
      tess: "Couverture TESS",
      distanceColumn: "Distance",
      noHits: "Aucun résultat",
      spcArtHigh: "SPC_ART à score élevé"
    }
  }[state.lang] || {};
  const statusLabels = ["SPC_STRONG", "SPC_FOLLOWUP_READY", "SPC", "SPC_ART", "NEEDS_MORE_DATA", "EB_RISK", "REJECTED", "IGNORE"];
  const hzLabels = ["ZU_HEISS", "OPT_HZ_INNEN", "KONSERVATIVE_HZ", "OPT_HZ_AUSSEN", "ZU_KALT"];
  const distanceRows = countBuckets(candidates, ["0-25 ly", "25-50 ly", "50-75 ly", "75-100 ly", "100-150 ly", "150-200 ly"], (candidate) => {
    const distance = Number(candidate.distance || 0);
    if (distance < 25) return "0-25 ly";
    if (distance < 50) return "25-50 ly";
    if (distance < 75) return "50-75 ly";
    if (distance < 100) return "75-100 ly";
    if (distance < 150) return "100-150 ly";
    if (distance < 200) return "150-200 ly";
    return "";
  });
  const radiusRows = countBuckets(candidates, ["<1 R_E", "1-1.5 R_E", "1.5-2 R_E", "2-4 R_E", "4-6 R_E", ">6 R_E"], (candidate) => {
    const radius = Number(candidate.radius || 0);
    if (radius < 1) return "<1 R_E";
    if (radius < 1.5) return "1-1.5 R_E";
    if (radius < 2) return "1.5-2 R_E";
    if (radius < 4) return "2-4 R_E";
    if (radius < 6) return "4-6 R_E";
    return ">6 R_E";
  });
  const falsePositiveRows = [
    { label: "Odd-Even", count: countWhere(candidates, (c) => /BAD|MISMATCH|ODD_EVEN/.test(`${c.oddEvenResult} ${matrixText(c)}`.toUpperCase())) },
    { label: tr("SAP/PDCSAP-Abweichung", "SAP/PDCSAP mismatch", "Écart SAP/PDCSAP"), count: countWhere(candidates, (c) => /MISMATCH|SAP_PDCSAP/.test(`${c.sapPdcsapMatch} ${matrixText(c)}`.toUpperCase())) },
    { label: "Rotation", count: countWhere(candidates, (c) => /ROTATION|ALIAS/.test(`${c.rotationRisk} ${matrixText(c)}`.toUpperCase())) },
    { label: "BY Dra", count: countWhere(candidates, (c) => matrixText(c).includes("BY_DRA")) },
    { label: tr("Datenlücken", "Data gaps", "Lacunes de données"), count: countWhere(candidates, (c) => /HIGH|MEDIUM|GAP|LUECK/.test(`${c.dataGapRisk} ${matrixText(c)}`.toUpperCase())) },
    { label: tr("EB-Risiko", "EB risk", "Risque EB"), count: countWhere(candidates, (c) => matrixText(c).includes("EB_RISK")) },
    { label: tr("Sekundäre Bedeckung", "Secondary eclipse", "Éclipse secondaire"), count: countWhere(candidates, (c) => /SECONDARY|ECLIPSE/.test(`${c.secondaryEclipse} ${matrixText(c)}`.toUpperCase()) && String(c.secondaryEclipse || "").toUpperCase() !== "NO") },
    { label: "V-Shape", count: countWhere(candidates, (c) => /V_SHAPE|V-SHAPE/.test(matrixText(c))) }
  ];
  const statusRows = countBuckets(candidates, statusLabels, matrixStatusBucket);
  const hzRows = countBuckets(candidates, hzLabels, (candidate) => candidate.hz || "");
  const funnelRows = [
    { label: "scanned_stars", count: data.summary?.total || candidates.length },
    { label: "stars_with_tess_data", count: countWhere(candidates, (c) => expectedTransits(c) > 0 || Number(c.matrixSectors || 0) > 0) },
    { label: "detected_signals", count: countWhere(candidates, (c) => Number(c.period || 0) > 0 && Number(c.snr || 0) > 0) },
    { label: "transit_candidates", count: countWhere(candidates, (c) => expectedTransits(c) > 0) },
    { label: "SPC_ART", count: countWhere(candidates, isSpcArt) },
    { label: "SPC_FOLLOWUP_READY", count: countWhere(candidates, isSpcPrepCandidate) },
    { label: "SPC", count: countWhere(candidates, isSpc) },
    { label: "SPC_STRONG", count: countWhere(candidates, isSpcStrong) },
    { label: "RV_NEEDED", count: countWhere(candidates, isRvNeeded) },
    { label: "REJECTED", count: countWhere(candidates, (c) => matrixStatusBucket(c) === "REJECTED" || c.color === "red") }
  ];
  const top20 = [...candidates]
    .sort((a, b) => {
      const hzRank = { KONSERVATIVE_HZ: 0, OPT_HZ_INNEN: 1, OPT_HZ_AUSSEN: 2, ZU_KALT: 3, ZU_HEISS: 4 };
      return (Number(b.evidenceScore || 0) - Number(a.evidenceScore || 0))
        || ((hzRank[a.hz] ?? 9) - (hzRank[b.hz] ?? 9))
        || (Number(a.distance || 0) - Number(b.distance || 0));
    })
    .slice(0, 20);
  const earthTop = candidates
    .filter(isEarthLike)
    .sort((a, b) => (earthSimilarityIndex(b) ?? -1) - (earthSimilarityIndex(a) ?? -1))
    .slice(0, 20);
  const singleRows = candidates
    .filter(isSingleTransitDetection)
    .sort((a, b) => (Number(b.singleTransitSearch?.hzProbabilityOptimistic) || 0) - (Number(a.singleTransitSearch?.hzProbabilityOptimistic) || 0)
      || (Number(b.singleTransitSearch?.snr) || 0) - (Number(a.singleTransitSearch?.snr) || 0))
    .slice(0, 30);
  const gaiaRows = candidates.filter(hasGaiaReleaseFlag).slice(0, 40);
  // HZ candidates first, then by forecast Earth-size SNR
  const platoRows = candidates.filter(isPlatoTarget)
    .sort((a, b) => (Number(isHabitableZoneCandidate(b)) - Number(isHabitableZoneCandidate(a)))
      || (Number(b.platoPic?.earthTransitSnr) || 0) - (Number(a.platoPic?.earthTransitSnr) || 0))
    .slice(0, 40);
  const coverageTop = [...candidates]
    .filter((candidate) => expectedTransits(candidate) > 0)
    .sort((a, b) => Number(b.evidenceScore || 0) - Number(a.evidenceScore || 0))
    .slice(0, 12);
  const followups = [
    ["SPC_RV_NEEDED", candidates.filter(isRvNeeded).slice(0, 12)],
    ["SPC_FOLLOWUP_READY", candidates.filter((c) => matrixText(c).includes("FOLLOWUP_READY")).slice(0, 12)],
    ["HZ_RECHECK", candidates.filter((c) => isHabitableZoneCandidate(c) && /RECHECK|REVISIT|TESS/.test(matrixText(c))).slice(0, 12)],
    ["NEEDS_MORE_DATA", candidates.filter((c) => matrixStatusBucket(c) === "NEEDS_MORE_DATA").slice(0, 12)],
    [copy.spcArtHigh, candidates.filter((c) => isSpcArt(c) && Number(c.evidenceScore || 0) >= 65).slice(0, 12)]
  ];
  const kpis = [
    ["total_scanned", data.summary?.total || candidates.length],
    ["total_candidates", countWhere(candidates, (c) => expectedTransits(c) > 0)],
    ["total_spc", countWhere(candidates, isSpc)],
    ["total_spc_strong", countWhere(candidates, isSpcStrong)],
    ["total_spc_prep_yellow", countWhere(candidates, isSpcPrepCandidate)],
    ["total_hz", countWhere(candidates, isHabitableZoneCandidate)],
    ["total_earth_like", countWhere(candidates, isEarthLike)],
    ["total_single_transit", countWhere(candidates, isSingleTransitDetection)],
    ["total_gaia_flag", countWhere(candidates, hasGaiaReleaseFlag)],
    ["total_plato", countWhere(candidates, isPlatoTarget)],
    ["total_rv_needed", countWhere(candidates, isRvNeeded)],
    ["total_rejected", countWhere(candidates, (c) => matrixStatusBucket(c) === "REJECTED" || c.color === "red")],
    ["total_needs_more_data", countWhere(candidates, (c) => matrixStatusBucket(c) === "NEEDS_MORE_DATA")]
  ];

  els.matrixStats.innerHTML = `
    <div class="matrix-stat-kpis">
      ${kpis.map(([label, value]) => `<div class="matrix-stat-card"><span>${copy.kpis?.[label] || label}</span><strong>${formatNumber(value)}</strong></div>`).join("")}
    </div>
    <div class="matrix-stat-grid">
      <article class="matrix-stat-box"><h3>${copy.pipeline}</h3><div class="matrix-stat-list">${renderStatRows(funnelRows)}</div></article>
      <article class="matrix-stat-box"><h3>${copy.status}</h3><div class="matrix-stat-list">${renderStatRows(statusRows)}</div></article>
      <article class="matrix-stat-box"><h3>${copy.hz}</h3><div class="matrix-stat-list">${renderStatRows(hzRows)}</div></article>
      <article class="matrix-stat-box"><h3>${copy.falsePositive}</h3><div class="matrix-stat-list">${renderStatRows(falsePositiveRows)}</div></article>
      <article class="matrix-stat-box"><h3>${copy.distance}</h3><div class="matrix-stat-list">${renderStatRows(distanceRows)}</div></article>
      <article class="matrix-stat-box"><h3>${copy.radius}</h3><div class="matrix-stat-list">${renderStatRows(radiusRows)}</div></article>
    </div>
    <div class="matrix-followup-grid">
      <article class="matrix-stat-box">
        <h3>${copy.top}</h3>
        <div class="table-wrap">
          <table class="docs-table">
            <thead><tr><th>TIC</th><th>${tr("Evidenz", "Evidence", "Preuves")}</th><th>HZ</th><th>${copy.distanceColumn}</th><th>${tr("Status", "Status", "Statut")}</th></tr></thead>
            <tbody>${top20.map((c) => `<tr><td><strong>TIC ${c.tic}</strong></td><td>${formatMaybe(c.evidenceScore, 0)}</td><td>${hzDisplayLabel(c)}</td><td>${c.distance} ly</td><td>${formatMaybe(c.matrixClass, c.matrixStatus)}</td></tr>`).join("")}</tbody>
          </table>
        </div>
      </article>
      <article class="matrix-stat-box">
        <h3>${copy.tess}</h3>
        <div class="table-wrap">
          <table class="docs-table">
            <thead><tr><th>TIC</th><th>expected_transits</th><th>visible_transits</th><th>coverage_percent</th></tr></thead>
            <tbody>${coverageTop.map((c) => `<tr><td><strong>TIC ${c.tic}</strong></td><td>${expectedTransits(c)}</td><td>${visibleMatrixTransits(c)}</td><td>${coveragePercent(c)}%</td></tr>`).join("")}</tbody>
          </table>
        </div>
      </article>
    </div>
    <div class="matrix-followup-grid">
      <article class="matrix-stat-box">
        <h3>${copy.earth}</h3>
        <div class="table-wrap">
          <table class="docs-table">
            <thead><tr><th>TIC</th><th>ESI</th><th>R⊕</th><th>${tr("Einstrahlung", "Insolation", "Insolation")}</th><th>HZ</th><th>${copy.distanceColumn}</th></tr></thead>
            <tbody>${earthTop.length ? earthTop.map((c) => {
              const view = earthSimilarityView(c);
              return `<tr><td><strong>TIC ${c.tic}</strong></td><td>${view.esiText}</td><td>${formatMaybe(c.earthSimilarity?.planetRadiusEarth)}</td><td>${view.insolationText}</td><td>${hzDisplayLabel(c)}</td><td>${c.distance} ly</td></tr>`;
            }).join("") : `<tr><td colspan="6" class="muted">${copy.noHits}</td></tr>`}</tbody>
          </table>
        </div>
      </article>
      <article class="matrix-stat-box">
        <h3>${copy.single}</h3>
        <div class="table-wrap">
          <table class="docs-table">
            <thead><tr><th>TIC</th><th>${tr("Typ", "Type", "Type")}</th><th>${tr("Periode", "Period", "Période")}</th><th>HZ</th><th>${tr("Tiefe", "Depth", "Profondeur")}</th><th>R⊕</th></tr></thead>
            <tbody>${singleRows.length ? singleRows.map((c) => {
              const view = singleTransitView(c);
              const search = c.singleTransitSearch || {};
              const hz = view.hz !== null ? `${Math.round(view.hz * 100)} %` : "-";
              return `<tr title="${view.title}"><td><strong>TIC ${c.tic}</strong></td><td>${view.label}</td><td>${view.periodText}</td><td>${hz}</td><td>${search.depthPpm ?? "-"} ppm</td><td>${formatMaybe(search.planetRadiusEarth)}</td></tr>`;
            }).join("") : `<tr><td colspan="6" class="muted">${copy.noHits}</td></tr>`}</tbody>
          </table>
        </div>
      </article>
      <article class="matrix-stat-box">
        <h3>${copy.gaia}</h3>
        <div class="table-wrap">
          <table class="docs-table">
            <thead><tr><th>TIC</th><th>DR3</th><th>DR4</th><th>${tr("Abgleich", "Comparison", "Comparaison")}</th></tr></thead>
            <tbody>${gaiaRows.length ? gaiaRows.map((c) => {
              const view = gaiaReleaseView(c);
              return `<tr title="${view.title}"><td><strong>TIC ${c.tic}</strong></td><td>${view.dr3Label}</td><td>${view.dr4Label}</td><td>${[view.label, ...view.flags].join(" · ")}</td></tr>`;
            }).join("") : `<tr><td colspan="4" class="muted">${copy.noHits}</td></tr>`}</tbody>
          </table>
        </div>
      </article>
      <article class="matrix-stat-box">
        <h3>${copy.plato}</h3>
        <div class="table-wrap">
          <table class="docs-table">
            <thead><tr><th>TIC</th><th>HZ</th><th>${tr("Kameras", "Cameras", "Caméras")}</th><th>ppm/√h</th><th>${tr("Erde SNR", "Earth SNR", "SNR Terre")}</th><th>${tr("Hinweise", "Notes", "Remarques")}</th></tr></thead>
            <tbody>${platoRows.length ? platoRows.map((c) => {
              const view = platoView(c);
              const pic = c.platoPic || {};
              return `<tr title="${view.title}"><td><strong>TIC ${c.tic}</strong></td><td>${hzDisplayLabel(c)}</td><td>${pic.cameras ?? "-"}</td><td>${pic.nsrPpmSqrtHour ? Math.round(pic.nsrPpmSqrtHour) : "-"}</td><td>${pic.earthTransitSnr ?? "-"}</td><td>${[...view.flags, ...view.hints].join(" · ") || "-"}</td></tr>`;
            }).join("") : `<tr><td colspan="6" class="muted">${copy.noHits}</td></tr>`}</tbody>
          </table>
        </div>
      </article>
    </div>
    <div class="matrix-followup-grid">
      ${followups.map(([label, items]) => `<article class="matrix-stat-box"><h3>${label}</h3><div class="matrix-mini-list">${items.length ? items.map(candidateChip).join("") : `<span class="muted">${copy.noHits}</span>`}</div></article>`).join("")}
    </div>
  `;
}
