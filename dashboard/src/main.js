import { ADMIN_CREDENTIAL } from './adminCredential.js';
import { adminLoginConfigured, verifyAdminLogin } from './logic/adminAuth.js';
import { state, mapZoom, mapPan, resetMapPan, analytics, tessMission, emptyAnalyticsStore, ensureCountryBucket, saveAnalyticsStore, loadSelfFilterPreference, applyMapZoom, setAdminLoggedIn, setupGlobalAnalytics, loadTessCompareCollapsed, collapseButtonState, updateMapZoomLabel, loadSelectedCardCollapsed, SELECTED_CARD_COLLAPSE_KEY } from './state.js';
import { t, tr, setLanguage, setText, setTitle, setLegendText, buildTessScheduleState, formatNumber, currentLocale, projectFlowStepsI18n, projectLevelsI18n, projectScripts, localizeScriptText, localizeScriptLevel } from './i18n.js';
import { projectOverviewI18n } from './projectOverview.js';
import { applyStaticTexts } from './staticText.js';
import { localizeText } from './logic/displayText.js';
import { els, data, loadData, loadCandidateDetails, points2d, DASHBOARD_UI_VERSION, numericBucket, chartRows, matrixStatusBucket, expectedTransits } from './dataLoader.js';
import { renderCurveFilterCounts, curveMatchesFilter, curveForCandidate } from './components/lightcurveView.js';
import { renderManualTiles, toggleManualTile } from './components/manualTilesView.js';
import { selectTierTab, loadPrevetting, renderTierList } from './components/tierList.js';
import { loadReferenceCandidates, renderReferenceCandidates } from './components/completedPlanets.js';
import { setToiCrossmatch } from './logic/toiCrossmatch.js';
import { handleAdminLongSmallClick } from './components/adminLongSmall.js';
import { handleAdminBatchVetClick } from './components/adminBatchVet.js';
import { handleAdminRvArchiveClick } from './components/adminRvArchive.js';
import { handleAdminPlatoTargetsClick } from './components/adminPlatoTargets.js';
import { loadManualTiles, setPendingAssignment } from './logic/manualTiles.js';
import { githubToken, saveManualTile, setGithubToken, setSessionGithubToken } from './logic/githubSave.js';
import { ADMIN_GITHUB_TOKEN } from './adminToken.js';
import { openToken } from './logic/adminAuth.js';
import { draw2dMap } from './components/starMap2D.js';
import { init3dMap, update3dData, update3dSelection, resize3d, update3dCameraZoom, map3dUnitsPerPixel } from './components/starMap3D.js';
import { setupColorFilterControls } from './logic/colorFilterControls.js';
import { renderTable, renderTopCandidates, renderFollowupCandidates, renderVisitorKpis, renderKpis, filteredCandidates, publicCandidatePool, publicVisibleCandidates, setFollowupCollapsed } from './components/candidateList.js';
import { renderSelected, renderYellowReasonPanel } from './components/candidateCard.js';
import { renderMatrixStats, renderVisitorTimeline, renderLabelLegend } from './components/matrixView.js';
import { renderCurves } from './components/lightcurveView.js';
import { renderTess, drawTessSector2d, updateTessSector3dData, initTessSector3d, resizeTessSector3d, setTessCompareCollapsed } from './components/tessMissionControl.js';
import { renderAdmin } from './components/followupPanel.js';
import { showToast, openNotifications, closeNotifications, initPanelCollapseControls, renderNotifications, renderNotificationBadge, setPanelCollapsed } from './ui.js';
import { renderStatRows } from './logic/renderHelpers.js';
import { currentMapNoticeText } from './logic/colorFor.js';
import { applyCandidateSelectionSnapshot, createCandidateSelectionSnapshot, synchronizeCandidateSelectionPanels } from './logic/candidateSelection.js';
import { startAnalyticsTracking, finalizeAnalyticsSession, setSelfFilterEnabled } from './analytics.js';

let visitorCharts = [];
const mobileOverviewQuery = window.matchMedia("(max-width: 768px)");

export function setNavButtonActive(panelId) {
  document.querySelectorAll("[data-nav-target]").forEach((button) => {
    button.classList.toggle("active", button.dataset.navTarget === panelId);
  });
}

export function scrollToPanel(panelId) {
  const panel = document.getElementById(panelId);
  if (!panel) return;
  // hidden panels (compact-hidden, e.g. the analysis tree) open as well, otherwise the nav button did nothing
  if (panel.classList.contains("is-collapsed") || panel.classList.contains("compact-hidden")) {
    setPanelCollapsed(panelId, false, true);
  }
  panel.scrollIntoView({ behavior: "smooth", block: "start" });
}

export function updateDate() {
  const dateStr = new Intl.DateTimeFormat(currentLocale(), {
    weekday: "short",
    day: "2-digit",
    month: "2-digit",
    hour: "2-digit",
    minute: "2-digit"
  }).format(new Date());
  document.getElementById("dateLabel").textContent = dateStr;
  const dashDate = document.getElementById("dashboardDateLabel");
  if (dashDate) dashDate.textContent = dateStr;
}

export function candidateFromUrl() {
  const tic = Number(new URLSearchParams(window.location.search).get("tic"));
  if (!Number.isFinite(tic)) return null;
  return data.candidates.find((candidate) => candidate.tic === tic) || null;
}

export function syncCandidateUrl(candidate, replace = false) {
  const url = new URL(window.location.href);
  if (candidate?.tic) {
    url.searchParams.set("tic", String(candidate.tic));
  } else {
    url.searchParams.delete("tic");
  }
  const method = replace ? "replaceState" : "pushState";
  window.history[method]({}, "", url);
}

export function setSelectedCardCollapsed(collapsed, persist = false) {
  if (!els.selectedCardSection) return;
  els.selectedCardSection.classList.toggle("is-collapsed", Boolean(collapsed));
  if (els.toggleSelectedCard) {
    els.toggleSelectedCard.setAttribute("aria-expanded", collapsed ? "false" : "true");
  }
  if (persist) {
    try {
      localStorage.setItem(SELECTED_CARD_COLLAPSE_KEY, collapsed ? "1" : "0");
    } catch (_) {}
  }
}

export function ensureMobileSelectionVisible() {
  if (!window.matchMedia("(max-width: 900px)").matches) return;
  setSelectedCardCollapsed(false, false);
}

// After a selection the light curve comes first: scroll to the light-curve card when the candidate has one
// (always on phones, on wide screens only if it is out of view); otherwise to the candidate card.
export function scrollSelectedCandidateIntoView() {
  const mobile = window.matchMedia("(max-width: 900px)").matches;
  const curve = state.selected && curveForCandidate(state.selected) ? document.querySelector(".curve-detail-card") : null;
  const target = curve || document.getElementById("selectedCardSection");
  if (!target) return;
  const rect = target.getBoundingClientRect();
  if (!mobile && (!curve || (rect.top >= 0 && rect.bottom <= window.innerHeight))) return;
  const topbar = document.querySelector(".topbar");
  const offset = (mobile ? topbar?.getBoundingClientRect().height || 0 : 0) + 10;
  window.scrollTo({ top: Math.max(0, rect.top + window.scrollY - offset), behavior: "smooth" });
}

export function syncMobileOverviewPlacement() {
  const kpis = document.querySelector(".kpis");
  const mobileMount = document.getElementById("mobileOverviewMount");
  const selectedCardSection = document.getElementById("selectedCardSection");
  const desktopCell = selectedCardSection?.parentElement;
  if (!kpis || !mobileMount || !selectedCardSection || !desktopCell) return;

  if (mobileOverviewQuery.matches) {
    mobileMount.hidden = false;
    if (kpis.parentElement !== mobileMount) {
      mobileMount.appendChild(kpis);
    }
    return;
  }

  if (kpis.parentElement !== desktopCell) {
    desktopCell.insertBefore(kpis, selectedCardSection);
  }
  mobileMount.hidden = true;
}

export async function selectCandidate(candidate, source = "table", options = {}) {
  if (!candidate) return;
  const { updateUrl = true, replaceUrl = false, scrollToDetail = source === "table" } = options;
  ensureMobileSelectionVisible();
  const detailedCandidate = await loadCandidateDetails(candidate);
  const snapshot = createCandidateSelectionSnapshot(candidate, {
    detailedCandidate,
    source,
    currentCurveFilter: state.curveFilter,
    curveForCandidate,
    curveMatchesFilter
  });
  resetMapPan();
  applyCandidateSelectionSnapshot(state, snapshot);
  if (snapshot?.resetCurveFilter) {
    document.querySelectorAll("[data-curve-filter]").forEach((button) => {
      button.classList.toggle("active", button.dataset.curveFilter === state.curveFilter);
    });
  }
  synchronizeCandidateSelectionPanels({
    renderSelected,
    renderYellowReasonPanel,
    renderTable,
    draw2dMap,
    update3dSelection,
    renderTess,
    renderCurves
  }, {
    syncCurveScroll: Boolean(snapshot?.selectedCurve)
  });
  if (updateUrl) syncCandidateUrl(snapshot?.selectedCandidate || candidate, replaceUrl);
  if (scrollToDetail) {
    window.requestAnimationFrame(() => scrollSelectedCandidateIntoView());
  }
  return snapshot;
}

export function renderAll() {
  console.log('[kwarves] renderAll called, candidates:', data.candidates?.length || 0);
  if (!data.candidates || data.candidates.length === 0) {
    console.error('[kwarves] renderAll: no candidates, skipping render');
    return;
  }
  updateMapZoomLabel();
  renderKpis();
  renderManualTiles();
  renderVisitorKpis();
  renderLabelLegend();
  renderTopCandidates();
  renderVisitorTimeline();
  renderYellowReasonPanel();
  renderMatrixStats();
  renderTree();
  renderDocs();
  renderTess();
  renderAdmin();
  
  renderSelected();
  renderTable();
  renderCurveFilterCounts();
  renderCurves(false);
  renderNotificationBadge();
  draw2dMap();
  update3dData();
  renderVisitorCharts();
  if (window.lucide) window.lucide.createIcons();
}

export function renderVisitorCharts() {
  const statsPanel = document.getElementById("statisticsPanel");
  if (statsPanel?.classList.contains("is-collapsed")) {
    visitorCharts.forEach((chart) => chart.destroy());
    visitorCharts = [];
    return;
  }
  const chartDefs = [
    ["chartEvidence", chartRows(["0-39", "40-59", "60-74", "75-89", "90-100"], (c) => numericBucket(c.evidenceScore, [{ label: "0-39", min: 0, max: 40 }, { label: "40-59", min: 40, max: 60 }, { label: "60-74", min: 60, max: 75 }, { label: "75-89", min: 75, max: 90 }, { label: "90-100", min: 90, max: 101 }]))],
    ["chartTransits", chartRows(["0-2", "3-4", "5-9", "10-19", "20+"], (c) => numericBucket(expectedTransits(c), [{ label: "0-2", min: 0, max: 3 }, { label: "3-4", min: 3, max: 5 }, { label: "5-9", min: 5, max: 10 }, { label: "10-19", min: 10, max: 20 }, { label: "20+", min: 20, max: 9999 }]))],
    ["chartDistance", chartRows(["0-25", "25-50", "50-75", "75-100", "100-150", "150+"], (c) => numericBucket(c.distance, [{ label: "0-25", min: 0, max: 25 }, { label: "25-50", min: 25, max: 50 }, { label: "50-75", min: 50, max: 75 }, { label: "75-100", min: 75, max: 100 }, { label: "100-150", min: 100, max: 150 }, { label: "150+", min: 150, max: 9999 }]))],
    ["chartHz", chartRows(["ZU_HEISS", "OPT_HZ_INNEN", "KONSERVATIVE_HZ", "OPT_HZ_AUSSEN", "ZU_KALT"], (c) => c.hz || "UNKNOWN")],
    ["chartLabels", chartRows(["SPC_STRONG", "SPC", "SPC_ART", "NEEDS_MORE_DATA", "EB_RISK", "REJECTED", "IGNORE"], matrixStatusBucket)],
    ["chartSectors", chartRows(["0", "1", "2", "3-4", "5+"], (c) => numericBucket(c.matrixSectors ?? c.observedSectorCount ?? 0, [{ label: "0", min: 0, max: 1 }, { label: "1", min: 1, max: 2 }, { label: "2", min: 2, max: 3 }, { label: "3-4", min: 3, max: 5 }, { label: "5+", min: 5, max: 9999 }]))]
  ];
  document.querySelectorAll(".chart-fallback").forEach((node) => node.remove());
  if (!window.Chart) {
    chartDefs.forEach(([id, rows]) => {
      const canvas = document.getElementById(id);
      if (!canvas) return;
      const wrap = document.createElement("div");
      wrap.className = "chart-fallback";
      wrap.innerHTML = renderStatRows(rows);
      canvas.replaceWith(wrap);
    });
    return;
  }
  visitorCharts.forEach((chart) => chart.destroy());
  visitorCharts = [];
  chartDefs.forEach(([id, rows]) => {
    const canvas = document.getElementById(id);
    if (!canvas) return;
    visitorCharts.push(new Chart(canvas, {
      type: "bar",
      data: {
        labels: rows.map((row) => row.label),
        datasets: [{ data: rows.map((row) => row.count), backgroundColor: "#16846f", borderRadius: 5 }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        resizeDelay: 120,
        plugins: { legend: { display: false } },
        scales: { y: { beginAtZero: true, ticks: { precision: 0 } } }
      }
    }));
  });
}

export function renderTree() {
  if (!els.tree) return;
  els.tree.innerHTML = data.tree.map((node) => `
    <article class="tree-node">
      <div class="tree-node-main">
        <div class="tree-icon"><i data-lucide="git-branch"></i></div>
        <div>
          <h3>${localizeText(node.title)}</h3>
          <p class="muted">${localizeText(node.description)}</p>
        </div>
      </div>
      <div class="tree-children">
        ${node.children.map((child) => `
          <div class="tree-child">
            <strong>${localizeText(child.label)}<span>${formatNumber(child.count)}</span></strong>
            <span>${localizeText(child.meaning)}</span>
          </div>
        `).join("")}
      </div>
    </article>
  `).join("");
  if (window.lucide) window.lucide.createIcons();
}

export function renderDocs() {
  const flowSteps = projectFlowStepsI18n[state.lang] || projectFlowStepsI18n.de;
  const levels = projectLevelsI18n[state.lang] || projectLevelsI18n.de;
  const overview = projectOverviewI18n[state.lang] || projectOverviewI18n.de;

  document.getElementById("docsOverviewTitle").textContent = overview.title;
  document.getElementById("docsOverviewSub").textContent = overview.subtitle;
  document.getElementById("docsLevelTitle").textContent = overview.levelTitle;

  els.docsFlow.innerHTML = flowSteps
    .map((step) => `<span class="docs-step">${step}</span>`)
    .join("");

  els.docsFunctionOverview.innerHTML = overview.areas
    .map((area, index) => `
      <details class="docs-function" ${index < 2 ? "open" : ""}>
        <summary>
          <span class="docs-function-icon"><i data-lucide="${area.icon}"></i></span>
          <span class="docs-function-copy">
            <strong>${area.title}</strong>
            <span>${area.summary}</span>
          </span>
          <i class="docs-function-chevron" data-lucide="chevron-down"></i>
        </summary>
        <div class="docs-function-body">
          <div>
            <h4>${overview.checksLabel}</h4>
            <ul>${area.checks.map((item) => `<li>${item}</li>`).join("")}</ul>
          </div>
          <div>
            <h4>${overview.outputsLabel}</h4>
            <div class="docs-output-list">${area.outputs.map((item) => `<code>${item}</code>`).join("")}</div>
          </div>
        </div>
      </details>
    `)
    .join("");

  els.docsLevels.innerHTML = levels
    .map((level) => `
      <article class="docs-level">
        <strong>${level.name}</strong>
        <p>${level.text}</p>
        ${level.details ? `<ul>${level.details.map((detail) => `<li>${detail}</li>`).join("")}</ul>` : ""}
      </article>
    `)
    .join("");

  els.docsScriptRows.innerHTML = projectScripts
    .map((item) => `
      <tr>
        <td><span class="script-id">${item.script}</span></td>
        <td>${localizeScriptText(item.does)}</td>
        <td>${localizeScriptText(item.why)}</td>
        <td>${localizeScriptLevel(item.level)}</td>
      </tr>
    `)
    .join("");

  if (window.lucide) window.lucide.createIcons();
}

let qualityControlReport = null;
function renderQualityControlStatus() {
  const label = document.getElementById('qualityControlStatus');
  const monthly = document.getElementById('monthlyQualityLink');
  const words = {de:['Freigabeprüfung bestanden','Prüfbericht nicht verfügbar','Monatliche Kontrolle'], en:['Release checks passed','Quality report unavailable','Monthly checks'], fr:['Contrôles réussis','Rapport indisponible','Contrôle mensuel']}[state.lang] || ['Release checks passed','Quality report unavailable','Monthly checks'];
  if (monthly) monthly.textContent = words[2];
  if (label) label.textContent = qualityControlReport?.status === 'PASS'
    ? `${words[0]} · ${new Date(qualityControlReport.checked_at_utc).toLocaleDateString(currentLocale())}` : words[1];
}

export function applyLanguageToUi() {
  applyStaticTexts();
  resize3d();
  renderQualityControlStatus();
  document.documentElement.lang = state.lang;
  document.title = t("app_title");

  const labels = state.lang === "en"
    ? {
      brandSub: "Planethunting",
      navAria: "Dashboard sections",
      eyebrow: "Exoplanet Candidate Explorer",
      treeTitle: "Decision Tree",
      treeSub: "From first color to next action.",
      treeRefresh: "Refresh tree",
      mapTitle: "2D/3D Star Map",
      mapSub: "Project points: color = status, larger 2D markers = better SNR. Click to select candidates.",
      mapSelected: "Selected candidate (white ring/point)",
      mapObserved: "Observed sectors so far",
      mapNext: "Next observation / recheck",
      mapVisible: "Visible points after filter",
      mapLc: "Light curves with PNG",
      mapData: "Data timestamp",
      tessCompareTitle: "3D TESS Sector Map",
      tessMiniSelected: "selected candidate",
      tessMiniHistory: "sector history",
      tessMiniOverlap: "Year-8 overlap",
      tessMiniCurrent: "current/next mission sector",
      tessMiniCoverage: "candidates with sector history",
      selectedCurveTitle: "Show light curve",
      tessPanelTitle: "TESS Mission and Sectors",
      tessPanelSub: "Live orientation: current sector, next planning, and sector arrangement.",
      tessRefresh: "Refresh TESS section",
      tessKpiCurrent: "Current sector",
      tessKpiWindow: "Time window",
      tessKpiTotal: "Numbered sectors",
      tessKpiPrime: "Prime mission",
      tessNoticeStatus: "Status today:",
      tessNoticeYear8: "Year 8 structure:",
      tessNoticeGeometry: "Geometry:",
      tessTableSector: "Sector",
      tessTableStart: "Start",
      tessTableEnd: "End",
      tessTableStatus: "Status",
      tessTableArrangement: "Arrangement",
      tessSource1: "HEASARC sector windows",
      tessSource2: "MIT Year 8 plan",
      curvesTitle: "Light Curves",
      curvesSub: "All candidates are selectable on the left; the combined curve appears on the right.",
      curveSearch: "Search light curve",
      curveOpenCandidate: "Mark candidate",
      tableTitle: "Candidate Matrix",
      tableSub: "Public matrix view lists candidates by visible risk color. ExoFOP readiness is shown only in the restricted review area.",
      tableHeaders: ["TIC", "Status", "E", "Dist", "Prio"],
      docsTitle: "Project Logic and Scripts",
      docsSub: "How each level checks candidates, which scripts support it, and why the evidence remains provisional.",
      docsRefresh: "Refresh docs",
      docsScriptsTitle: "Python Scripts",
      docsScriptsSub: "Technical script overview. Tap to expand; tap the sticky header again to collapse.",
      docsScriptsClose: "Collapse scripts",
      docsHeaders: ["Script", "What does it do?", "Why useful?", "Level / Area"],
      legalTitle: "Legal and Notes",
      legalSub: "Project status, responsibility, and privacy notes.",
      adminTitle: "Restricted ExoFOP Review",
      adminSub: "Login-protected candidate list for possible ExoFOP upload preparation.",
      adminRefresh: "Refresh admin",
      adminLoginTitle: "Login",
      adminLoginSub: "Access for ExoFOP review, upload preparation, and internal statistics.",
      adminUser: "Username",
      adminPass: "Password",
      adminLoginBtn: "Login",
      adminReset: "Reset statistics",
      adminLogout: "Logout",
      adminGlobal: "Global analytics:",
      adminDetails: "Details:",
      adminDashboard: "Dashboard:",
      adminSelfFilter: "Self filter:",
      adminViews: "Local views",
      adminSessions: "Local sessions",
      adminAvg: "Local avg. duration",
      adminLast: "Local last visit",
      adminCountry: "Current country:",
      adminSource: "Source:",
      adminNoteLabel: "Note:",
      adminHint: "Local fallback only. These rows are not GoatCounter data; use GoatCounter for global public analytics.",
      adminCountryHeaders: ["Country", "Local views", "Local sessions", "Local duration", "Avg/local session"],
      aboutHtml: `
        <h3>Scientific Notice</h3>
        <p>Kwarves is an independent citizen-science project analyzing publicly available TESS and Gaia data.</p>
        <p>Displayed candidates, ratings, and classifications are generated automatically and are partly in an early research stage.</p>
        <p>Not all available observations, follow-up measurements, archive data, or scientific publications are fully included.</p>
        <p>New data can lead to re-evaluation, confirmation, or rejection of a candidate.</p>
        <p>Displayed results are not a confirmation of an exoplanet and do not claim completeness or scientific finality.</p>
      `,
      impressumHtml: `
        <h3>Legal Notice</h3>
        <p><strong>Responsible for content:</strong><br />Konrad Gottschalk</p>
        <p>Kwarves is an independent citizen-science project analyzing publicly available astronomical data.</p>
        <p><strong>Contact:</strong><br /><a href="mailto:astroproject725@gmail.com">astroproject725@gmail.com</a></p>
        <p>If you have improvements, ideas, or notes, please send an email or leave a comment.</p>
      `,
      privacyHtml: `
        <h3>Privacy</h3>
        <p>This website uses a dashboard with local browser statistics and optional external audience measurement.</p>
        <p>Analytics data is used only to improve the project and does not replace scientific publication.</p>
      `,
      aboutProjectHtml: `
        <h3>Methodology</h3>
        <p>From Gaia stellar parameters to provisional SPC/SPC_ART classification.</p>
        <p>Gaia provides stellar parameters and distance. TESS provides light curves and sector windows. BLS/TLS searches for periodic transit signals. The overall score includes signal screening and completed validation; it is not a planet probability. SPC means strong planet candidate; SPC_ART means strong candidate with artifact or systematics concern.</p>
        <h3>Notice</h3>
        <p>Kwarves is an independent citizen-science project analyzing publicly available TESS and Gaia data. Displayed results are not a confirmation of an exoplanet and do not claim completeness or scientific finality.</p>
      `
    }
    : state.lang === "fr"
      ? {
        brandSub: "Planethunting",
        navAria: "Sections du dashboard",
        eyebrow: "Exoplanet Candidate Explorer",
        treeTitle: "Arbre de Décision",
        treeSub: "De la première couleur à l'action suivante.",
        treeRefresh: "Actualiser l'arbre",
        mapTitle: "Carte Stellaire 2D/3D",
        mapSub: "Points du projet: couleur = statut, grands points 2D = meilleur SNR. Cliquez pour sélectionner un candidat.",
        mapSelected: "Candidat sélectionné (anneau/point blanc)",
        mapObserved: "Secteurs déjà observés",
        mapNext: "Prochaine observation / revérification",
        mapVisible: "Points visibles après filtre",
        mapLc: "Courbes avec PNG",
        mapData: "Horodatage des données",
        tessCompareTitle: "Carte 3D des Secteurs TESS",
        tessMiniSelected: "candidat sélectionné",
        tessMiniHistory: "historique secteurs",
        tessMiniOverlap: "recouvrement Year-8",
        tessMiniCurrent: "secteur mission actuel/prochain",
        tessMiniCoverage: "candidats avec historique secteurs",
        selectedCurveTitle: "Afficher la courbe",
        tessPanelTitle: "Mission TESS et Secteurs",
        tessPanelSub: "Orientation en direct: secteur actuel, planification suivante et organisation des secteurs.",
        tessRefresh: "Actualiser la section TESS",
        tessKpiCurrent: "Secteur actuel",
        tessKpiWindow: "Fenêtre temporelle",
        tessKpiTotal: "Secteurs numérotés",
        tessKpiPrime: "Mission prime",
        tessNoticeStatus: "Statut aujourd'hui:",
        tessNoticeYear8: "Structure Year 8:",
        tessNoticeGeometry: "Géométrie:",
        tessTableSector: "Secteur",
        tessTableStart: "Début",
        tessTableEnd: "Fin",
        tessTableStatus: "Statut",
        tessTableArrangement: "Disposition",
        tessSource1: "Fenêtres secteurs HEASARC",
        tessSource2: "Planification MIT Year 8",
        curvesTitle: "Courbes de Lumière",
        curvesSub: "Tous les candidats sont sélectionnables à gauche; la courbe combinée apparaît à droite.",
        curveSearch: "Rechercher une courbe",
        curveOpenCandidate: "Marquer le candidat",
        tableTitle: "Matrice des candidats",
        tableSub: "La matrice publique liste les candidats par couleur de risque visible. La readiness ExoFOP reste dans la zone restreinte.",
        tableHeaders: ["TIC", "Statut", "E", "Dist", "Prio"],
        docsTitle: "Logique Projet et Scripts",
        docsSub: "Comment chaque niveau vérifié les candidats, quels scripts le soutiennent, et pourquoi l'evidence reste provisoire.",
        docsRefresh: "Actualiser la doc",
        docsScriptsTitle: "Scripts Python",
        docsScriptsSub: "Vue technique des scripts. Toucher pour ouvrir; retoucher l'en-tete fixe pour refermer.",
        docsScriptsClose: "Refermer les scripts",
        docsHeaders: ["Script", "Que fait-il?", "Pourquoi utile?", "Niveau / Zone"],
        legalTitle: "Mentions Légales et Notes",
        legalSub: "Statut du projet, responsabilité et notes de confidentialité.",
        adminTitle: "Review ExoFOP restreint",
        adminSub: "Liste protégée pour préparer de possibles dépôts ExoFOP.",
        adminRefresh: "Actualiser admin",
        adminLoginTitle: "Connexion",
        adminLoginSub: "Accès au review ExoFOP, à la préparation d'upload et aux statistiques internes.",
        adminUser: "Nom d'utilisateur",
        adminPass: "Mot de passe",
        adminLoginBtn: "Connexion",
        adminReset: "Réinitialiser statistiques",
        adminLogout: "Déconnexion",
        adminGlobal: "Analytics global:",
        adminDetails: "Détails:",
        adminDashboard: "Dashboard:",
        adminSelfFilter: "Filtre propre:",
        adminViews: "Vues locales",
        adminSessions: "Sessions locales",
        adminAvg: "Durée moyenne locale",
        adminLast: "Dernière visite locale",
        adminCountry: "Pays actuel:",
        adminSource: "Source:",
        adminNoteLabel: "Note:",
        adminHint: "Fallback local uniquement. Ces lignes ne sont pas des données GoatCounter; utilisez GoatCounter pour les statistiques publiques globales.",
        adminCountryHeaders: ["Pays", "Vues locales", "Sessions locales", "Durée locale", "Moyenne/session locale"],
        aboutHtml: `
          <h3>Note Scientifique</h3>
          <p>Kwarves est un projet citizen-science indépendant pour l'analyse de données TESS et Gaia publiquement disponibles.</p>
          <p>Les candidats, évaluations et classifications affiches sont générés automatiquement et se trouvent en partie à un stade de recherche précoce.</p>
          <p>Toutes les observations disponibles, mesures de suivi, données d'archives ou publications scientifiques ne sont pas prises en compte de façon exhaustive.</p>
          <p>De nouvelles données peuvent conduire à une réévaluation, une confirmation ou un rejet d'un candidat.</p>
          <p>Les résultats affiches ne constituent pas une confirmation d'exoplanète et ne prétendent ni à l'exhaustivité ni à une finalité scientifique.</p>
        `,
        impressumHtml: `
          <h3>Mentions Légales</h3>
          <p><strong>Responsable du contenu:</strong><br />Konrad Gottschalk</p>
          <p>Kwarves est un projet citizen-science indépendant pour l'analyse de données astronomiques publiquement disponibles.</p>
          <p><strong>Contact:</strong><br /><a href="mailto:astroproject725@gmail.com">astroproject725@gmail.com</a></p>
          <p>Pour des améliorations, idées ou remarques, envoyez volontiers un e-mail ou laissez un commentaire.</p>
        `,
        privacyHtml: `
          <h3>Confidentialité</h3>
          <p>Ce site utilise un dashboard avec statistiques locales navigateur et mesure d'audience externe optionnelle.</p>
        <p>Les données d'analyse servent uniquement à améliorer le projet et ne remplacent pas une publication scientifique.</p>
      `,
      aboutProjectHtml: `
        <h3>Méthodologie</h3>
        <p>Des paramètres stellaires Gaia à la classification provisoire SPC/SPC_ART.</p>
        <p>Gaia fournit les paramètres stellaires et la distance. TESS fournit les courbes de lumière et les fenêtres de secteurs. BLS/TLS cherche des signaux de transit périodiques. Le score global inclut le signal et les validations terminées; ce n'est pas une probabilité planétaire. SPC signifie candidat planétaire fort; SPC_ART signifie candidat fort avec suspicion d'artefact ou de systématique.</p>
        <h3>Avis</h3>
        <p>Kwarves est un projet citizen-science indépendant pour l'analyse de données TESS et Gaia publiquement disponibles. Les résultats affiches ne constituent pas une confirmation d'exoplanète et ne prétendent ni à l'exhaustivité ni à une finalité scientifique.</p>
      `
      }
      : {
        brandSub: "Planethunting",
        navAria: "Dashboard Bereiche",
        eyebrow: "Exoplanet Candidate Explorer",
        treeTitle: "Baumstruktur der Entscheidung",
        treeSub: "Von der ersten Farbe bis zur nächsten Aktion.",
        treeRefresh: "Baum aktualisieren",
        mapTitle: "2D/3D Sternkarte",
        mapSub: "Punkte aus dem Projekt: Farbe = Status, größere 2D-Kugeln = bessere SNR. Klicken wählt Kandidaten aus.",
        mapSelected: "Ausgewählter Kandidat (weisser Ring/Punkt)",
        mapObserved: "Bisher beobachtete Sektoren",
        mapNext: "Nächste Beobachtung / Recheck",
        mapVisible: "sichtbare Punkte nach Filter",
        mapLc: "Lichtkurven mit PNG",
        mapData: "Datenstand",
        tessCompareTitle: "3D TESS-Sektorenkarte",
        tessMiniSelected: "ausgewählter Kandidat",
        tessMiniHistory: "Sektorhistorie",
        tessMiniOverlap: "Year-8-Abgleich",
        tessMiniCurrent: "aktueller/naechster Mission-Sektor",
        tessMiniCoverage: "Kandidaten mit Sektorhistorie",
        selectedCurveTitle: "Lichtkurve zeigen",
        tessPanelTitle: "TESS Mission und Sektoren",
        tessPanelSub: "Live-Orientierung: aktueller Sektor, nächste Planung und Anordnung der Sektoren.",
        tessRefresh: "TESS-Bereich aktualisieren",
        tessKpiCurrent: "Aktueller Sektor",
        tessKpiWindow: "Zeitfenster",
        tessKpiTotal: "Nummerierte Sektoren",
        tessKpiPrime: "Prime Mission",
        tessNoticeStatus: "Status heute:",
        tessNoticeYear8: "Year 8 Struktur:",
        tessNoticeGeometry: "Geometrie:",
        tessTableSector: "Sektor",
        tessTableStart: "Start",
        tessTableEnd: "Ende",
        tessTableStatus: "Status",
        tessTableArrangement: "Anordnung",
        tessSource1: "HEASARC Sektorzeiten",
        tessSource2: "MIT Year 8 Planung",
        curvesTitle: "Lichtkurven",
        curvesSub: "Alle Kandidaten sind links auswählbar; rechts erscheint die kombinierte Kurve.",
        curveSearch: "Lichtkurve suchen",
        curveOpenCandidate: "Kandidat markieren",
        tableTitle: "Kandidaten-Matrix",
        tableSub: "Die öffentliche Matrix zeigt Kandidaten nach sichtbarer Risikofarbe. ExoFOP-Readiness steht nur im eingeschränkten Review-Bereich.",
        tableHeaders: ["TIC", "Status", "E", "Dist", "Prio"],
        docsTitle: "Projektlogik und Skripte",
        docsSub: "Wie jedes Level Kandidaten prüft, welche Skripte es stützen und warum die Evidenz vorläufig bleibt.",
        docsRefresh: "Dokuseite aktualisieren",
        docsScriptsTitle: "Python-Skripte",
        docsScriptsSub: "Technische Skriptübersicht. Antippen zum Oeffnen; den festen Kopf erneut antippen zum Zuklappen.",
        docsScriptsClose: "Skripte zuklappen",
        docsHeaders: ["Skript", "Was macht es?", "Warum sinnvoll?", "Level / Bereich"],
        legalTitle: "Impressum und Hinweise",
        legalSub: "Projektstatus, Verantwortlichkeit und Datenschutz-Hinweise.",
        adminTitle: "Restricted ExoFOP Review",
        adminSub: "Login-geschuetzte Kandidatenliste für mögliche ExoFOP-Upload-Vorbereitung.",
        adminRefresh: "Admin aktualisieren",
        adminLoginTitle: "Login",
        adminLoginSub: "Zugang für ExoFOP-Review, Upload-Vorbereitung und interne Statistik.",
        adminUser: "Benutzername",
        adminPass: "Passwort",
        adminLoginBtn: "Login",
        adminReset: "Statistik zurücksetzen",
        adminLogout: "Logout",
        adminGlobal: "Globale Analytics:",
        adminDetails: "Details:",
        adminDashboard: "Dashboard:",
        adminSelfFilter: "Eigenfilter:",
        adminViews: "Lokale Aufrufe",
        adminSessions: "Lokale Sitzungen",
        adminAvg: "Lokale durchschn. Dauer",
        adminLast: "Lokaler letzter Besuch",
        adminCountry: "Aktuelles Land:",
        adminSource: "Quelle:",
        adminNoteLabel: "Hinweis:",
        adminHint: "Nur lokaler Fallback. Diese Zeilen sind keine GoatCounter-Daten; für globale öffentliche Analytics bitte GoatCounter nutzen.",
        adminCountryHeaders: ["Land", "Lokale Aufrufe", "Lokale Sitzungen", "Lokale Dauer", "Durchschnitt/lokale Sitzung"],
        aboutHtml: `
          <h3>Wissenschaftlicher Hinweis</h3>
          <p>Kwarves ist ein unabhängiges Citizen-Science-Projekt zur Analyse öffentlich verfügbarer TESS- und Gaia-Daten.</p>
          <p>Die dargestellten Kandidaten, Bewertungen und Klassifizierungen werden automatisiert erzeugt und befinden sich teilweise in einem frühen Forschungsstadium.</p>
          <p>Nicht alle verfügbaren Beobachtungen, Follow-up-Messungen, Archivdaten oder wissenschaftlichen Veröffentlichungen werden vollständig berücksichtigt.</p>
          <p>Neue Daten können zu einer Neubewertung, Bestätigung oder Ablehnung eines Kandidaten führen.</p>
          <p>Die dargestellten Ergebnisse stellen keine Bestätigung eines Exoplaneten dar und erheben keinen Anspruch auf Vollständigkeit oder wissenschaftliche Endgültigkeit.</p>
        `,
        impressumHtml: `
          <h3>Impressum</h3>
          <p><strong>Verantwortlich für den Inhalt:</strong><br />Konrad Gottschalk</p>
          <p>Kwarves ist ein unabhängiges Citizen-Science-Projekt zur Analyse öffentlich verfügbarer astronomischer Daten.</p>
          <p><strong>Kontakt:</strong><br /><a href="mailto:astroproject725@gmail.com">astroproject725@gmail.com</a></p>
          <p>Bei Verbesserungen, Ideen oder Hinweisen gern per E-Mail melden oder einen Kommentar hinterlassen.</p>
        `,
        privacyHtml: `
          <h3>Privacy</h3>
          <p>Diese Webseite nutzt ein Dashboard mit lokalen Browser-Statistiken und optional externer Reichweitenmessung.</p>
        <p>Analysedaten dienen nur der Projektverbesserung und ersetzen keine wissenschaftliche Publikation.</p>
      `,
      aboutProjectHtml: `
        <h3>Methodik</h3>
        <p>Von Gaia-Sternparametern bis zur vorläufigen SPC/SPC_ART-Klassifikation.</p>
        <p>Gaia liefert Sternparameter und Distanz. TESS liefert Lichtkurven und Sektorfenster. BLS/TLS sucht periodische Transit-Signale. Die Gesamtbewertung berücksichtigt Signalprüfung und abgeschlossene Validierungen; sie ist keine Planetenwahrscheinlichkeit. SPC bedeutet starker Planetenkandidat; SPC_ART bedeutet starker Kandidat mit Artefakt- oder Systematikverdacht.</p>
        <h3>Hinweis</h3>
        <p>Kwarves ist ein unabhängiges Citizen-Science-Projekt zur Analyse öffentlich verfügbarer TESS- und Gaia-Daten. Die dargestellten Ergebnisse stellen keine Bestätigung eines Exoplaneten dar und erheben keinen Anspruch auf Vollständigkeit oder wissenschaftliche Endgültigkeit.</p>
      `
      };

  const setNav = (panel, text) => {
    setText(`[data-nav-target="${panel}"] span`, text);
    setTitle(`[data-nav-target="${panel}"]`, text);
  };

  document.querySelector(".brand span").textContent = labels.brandSub;
  document.querySelector(".nav").setAttribute("aria-label", labels.navAria);
  setNav("tablePanel", t("nav_kandidaten"));
  setNav("treePanel", t("nav_analyse"));
  setText("[data-nav-search] span", t("nav_suche"));
  setTitle("[data-nav-search]", t("nav_suche"));
  setNav("tessPanel", t("nav_tess"));
  setNav("docsPanel", t("nav_projekt"));

  setText(".sidebar-note strong", t("sidebar_rule_title"));
  setText(".sidebar-note span", t("sidebar_rule_text"));
  setText("#refreshData span", t("refresh_data"));
  setTitle("#refreshData", t("refresh_data"));
  setText(".eyebrow", labels.eyebrow);
  setText(".lede", t("lede"));
  setText("#focusHzLabel", t("hz_focus"));
  const aboutContent = document.getElementById("aboutProjectContent");
  if (aboutContent) {
    aboutContent.innerHTML = labels.aboutProjectHtml || "";
  }
  const visitorCopy = state.lang === "en"
    ? {
      introEyebrow: "Citizen-science Exoplanet Screening",
      introClaim: "Independent citizen-science dashboard for TESS/Gaia based exoplanet candidate screening.",
      introText: "We analyze publicly available Gaia and TESS data, filter nearby K dwarfs, and rate possible transit candidates by data quality, signal stability, and habitable-zone context. The matrix does not just collect light-curve dips; it performs multi-stage pre-vetting against artifacts, weak observing windows, and eclipsing-binary risks.",
      disclaimer: "<strong>Transparency:</strong> CitizenSky/Kwarves is an independent citizen-science project. Results are preliminary automated screenings based on public Gaia and TESS data. Candidate classifications are not confirmed planets. The analysis is incomplete and requires manual vetting, additional data, and professional follow-up.",
      statusTitle: "Project Status & Short Logic",
      statusSub: "Candidate state, color code, and follow-up rules at a glance.",
      decisionCards: [
        ["Orange", "Ordinary recheck candidates: interesting, but not follow-up-ready yet."],
        ["Yellow / SPC Prep", "Internal follow-up candidates. Track actively, but not automatically ExoFOP-ready."],
        ["Violet", "HZ focus as an additional marker. Violet does not replace the traffic-light color."],
        ["ExoFOP", "Upload only after strict green release; orange and yellow remain internal."]
      ],
      methodTitle: "Methodology",
      methodSub: "From Gaia stellar parameters to provisional SPC/SPC_ART classification.",
      methodNotice: "Gaia provides stellar parameters and distance. TESS provides light curves and sector windows. BLS/TLS searches for periodic transit signals. The overall score includes signal screening and completed validation; it is not a planet probability. SPC means strong planet candidate; SPC_ART means strong candidate with artifact or systematics concern.",
      methodSteps: [
        ["Gaia DR3", "Stellar parameters, distance, and astrometry."],
        ["K-dwarf filter", "Select nearby K dwarfs only (3900–5300 K)."],
        ["TESS sectors", "Check light curves and observing windows."],
        ["BLS/TLS search", "Search for periodic transit signals."],
        ["Overall score", "Rate signal screening and completed validation."],
        ["SPC / SPC_ART", "Separate strong candidates from artifact risks."],
        ["HZ review", "Prioritize habitable-zone context and follow-up."]
      ],
      labelTitle: "Candidate Labels",
      labelSub: "Short reading guide for the most important Kwarves status values.",
      labelHeaders: ["Label", "Meaning"],
      topTitle: "Top Candidates",
      topSub: "Compact decision list. Details open in the candidate profile.",
      topHeaders: ["Rank", "TIC", "Distance ly", "Period days", "HZ class", "Overall /100", "Label", "Next step"],
      followupTitle: "Follow-up Candidates",
      followupSub: "Internal follow-up cases, separated from ordinary orange.",
      statsTitle: "Statistics Plots",
      statsSub: "Distributions from existing matrix and candidate fields.",
      chartTitles: ["Overall score /100", "Transit count", "Distance", "HZ classes", "Label distribution", "TESS sectors"],
      signalTitle: "Data Coverage vs. Signal",
      signalSub: "Why strong signals can still remain yellow when the data basis is uncertain.",
      signalCells: [
        ["", "Weak signal", "Medium signal", "Strong signal"],
        ["Good data", ["Good + weak", "Observe / recheck", "Signal is not yet enough for follow-up."], ["Good + medium", "SPC_ART / review", "Manual vetting decides."], ["Good + strong", "SPC / follow-up", "Best public candidate list."]],
        ["Medium data", ["Medium + weak", "Low recheck", "New sectors may help."], ["Medium + medium", "SPC_ART", "Artifact or systematics risk remains open."], ["Medium + strong", "SPC_ART / more data", "Not green without stable data coverage."]],
        ["Poor data", ["Poor + weak", "Ignore / low priority", "No robust evidence."], ["Poor + medium", "NEEDS_MORE_TESS_DATA", "Too little coverage."], ["Poor + strong", "SPC_ART / more data needed", "Strong signal, but not clean enough yet."]]
      ],
      timelineTitle: "TESS Observation Timeline",
      timelineSub: "Prepared view for sector history, Year-8 hits, and recheck planning.",
      timelineNotice: "Year-8 hit does not mean the target was not observed for eight years. It means the candidate position overlaps with expected or planned Year-8 TESS coverage geometry and should be checked against official sector products. The geometry is currently a robust mission overview, not an exact sky projection.",
      footerMini: "Independent citizen-science project. No official NASA/ESA affiliation. Data sources: Gaia DR3/DR4, TESS/MAST, PLATO (input catalogue). Non-commercial research and learning project."
    }
    : state.lang === "fr"
      ? {
        introEyebrow: "Screening exoplanétaire citizen-science",
        introClaim: "Dashboard citizen-science indépendant pour la présélection de candidats exoplanètes avec TESS/Gaia.",
        introText: "Nous analysons des données Gaia et TESS publiques, filtrons des naines K proches et évaluons les candidats de transit possibles selon la qualité des données, la stabilité du signal et le contexte de zone habitable. La matrice ne collecte pas seulement des creux de courbe de lumière; elle applique un pré-vetting multi-étapes contre les artefacts, les fenêtres d'observation faibles et les risques de binaires à éclipses.",
        disclaimer: "<strong>Transparence:</strong> CitizenSky/Kwarves est un projet citizen-science indépendant. Les résultats sont des screenings automatisés préliminaires bases sur les données publiques Gaia et TESS. Les classifications ne sont pas des planètes confirmées. L'analyse est incomplete et requiert un vetting manuel, des données supplémentaires et un suivi professionnel.",
        statusTitle: "Statut du projet & logique courte",
        statusSub: "État des candidats, code couleur et règles de suivi en bref.",
        decisionCards: [
          ["Orange", "Candidats de revérification ordinaires: intéressants, mais pas encore prêts pour le suivi."],
          ["Jaune / SPC Prep", "Candidats internes de suivi. A suivre activement, mais pas automatiquement ExoFOP-ready."],
          ["Violet", "Focus HZ comme marqueur additionnel. Violet ne remplace pas la couleur principale."],
          ["ExoFOP", "Dépôt seulement après validation verte stricte; orange et jaune restent internes."]
        ],
        methodTitle: "Méthodologie",
        methodSub: "Des paramètres stellaires Gaia à la classification provisoire SPC/SPC_ART.",
        methodNotice: "Gaia fournit les paramètres stellaires et la distance. TESS fournit les courbes de lumière et les fenêtres de secteurs. BLS/TLS cherche des signaux de transit périodiques. Le score global inclut le signal et les validations terminées; ce n'est pas une probabilité planétaire. SPC signifie candidat planétaire fort; SPC_ART signifie candidat fort avec suspicion d'artefact ou de systématique.",
        methodSteps: [
          ["Gaia DR3", "Paramètres stellaires, distance et astrométrie."],
          ["Filtre naines K", "Sélectionner uniquement les naines K proches (3900–5300 K)."],
          ["Secteurs TESS", "Vérifier courbes de lumière et fenêtres d'observation."],
          ["Recherche BLS/TLS", "Chercher des signaux de transit périodiques."],
          ["Score global", "Évaluer le signal et les validations terminées."],
          ["SPC / SPC_ART", "Séparer candidats forts et risques d'artefacts."],
          ["Revue HZ", "Prioriser zone habitable et suivi."]
        ],
        labelTitle: "Labels des candidats",
        labelSub: "Guide court pour les principaux statuts Kwarves.",
        labelHeaders: ["Label", "Signification"],
        topTitle: "Top candidats",
        topSub: "Liste compacte pour décider. Les détails s'ouvrent dans le profil candidat.",
        topHeaders: ["Rang", "TIC", "Distance al", "Période jours", "Classe HZ", "Global /100", "Label", "Prochaine étape"],
        followupTitle: "Candidats de suivi",
        followupSub: "Cas internes de suivi, séparés de l'orange ordinaire.",
        statsTitle: "Graphiques statistiques",
        statsSub: "Distributions issues des champs matrice et candidats existants.",
        chartTitles: ["Score global /100", "Nombre de transits", "Distance", "Classes HZ", "Distribution labels", "Secteurs TESS"],
        signalTitle: "Données vs signal",
        signalSub: "Pourquoi un signal fort peut rester jaune lorsque la base de données est incertaine.",
        signalCells: [
          ["", "Signal faible", "Signal moyen", "Signal fort"],
          ["Bonnes données", ["Bonnes + faible", "Observer / recheck", "Signal pas encore suffisant pour le suivi."], ["Bonnes + moyen", "SPC_ART / revue", "Le vetting manuel décide."], ["Bonnes + fort", "SPC / suivi", "Meilleure liste publique de candidats."]],
          ["Données moyennes", ["Moyen + faible", "Low recheck", "De nouveaux secteurs peuvent aider."], ["Moyen + moyen", "SPC_ART", "Risque artefact ou systématique ouvert."], ["Moyen + fort", "SPC_ART / plus de données", "Pas vert sans données stables."]],
          ["Mauvaises données", ["Mauvais + faible", "Ignorer / basse priorité", "Pas d'evidence robuste."], ["Mauvais + moyen", "NEEDS_MORE_TESS_DATA", "Couverture trop faible."], ["Mauvais + fort", "SPC_ART / plus de données", "Signal fort, mais pas encore propre."]]
        ],
        timelineTitle: "Timeline d'observation TESS",
        timelineSub: "Vue préparée pour historique des secteurs, hits Year-8 et planification recheck.",
        timelineNotice: "Un hit Year-8 ne signifie pas que la cible n'a pas été observée pendant huit ans. Cela signifie que la position du candidat recoupe la géométrie de couverture TESS Year-8 attendue ou planifiée et doit être vérifiée avec les produits officiels des secteurs. La géométrie est actuellement une vue mission robuste, pas une projection céleste exacte.",
        footerMini: "Projet citizen-science indépendant. Aucune affiliation officielle NASA/ESA. Sources : Gaia DR3/DR4, TESS/MAST, PLATO (catalogue d’entrée). Projet non commercial de recherche et d'apprentissage."
      }
      : {
        introEyebrow: "Citizen-Science Exoplaneten-Screening",
        introClaim: "Unabhängiges Citizen-Science-Dashboard für die TESS/Gaia-basierte Vorprüfung von Exoplaneten-Kandidaten.",
        introText: "Wir analysieren öffentlich verfügbare Gaia- und TESS-Daten, filtern nahe K-Zwerge und bewerten mögliche Transit-Kandidaten nach Datenqualität, Signalstabilität und Habitable-Zone-Kontext. Die Matrix sammelt nicht nur Lichtkurven-Dips, sondern nutzt eine mehrstufige Vorprüfung gegen Artefakte, schwache Datenfenster und EB-Risiken.",
        disclaimer: "<strong>Transparenz:</strong> CitizenSky/Kwarves ist ein unabhängiges Citizen-Science-Projekt. Ergebnisse sind vorläufige automatisierte Screenings auf Basis öffentlicher Gaia- und TESS-Daten. Kandidatenklassifikationen sind keine bestätigten Planeten. Die Analyse ist unvollständig und erfordert manuelles Vetting, weitere Daten und professionelles Follow-up.",
        statusTitle: "Projektstatus & Kurzlogik",
        statusSub: "Kandidatenlage, Farbcode und Follow-up-Regeln auf einen Blick.",
        decisionCards: [
          ["Orange", "Normale Recheck-Kandidaten: interessant, aber noch nicht Follow-up-ready."],
          ["Gelb / SPC Prep", "Interne Follow-up-Kandidaten. Aktiv weiterverfolgen, aber nicht automatisch ExoFOP-ready."],
          ["Violett", "HZ-Fokus als Zusatzmarker. Violett ersetzt keine Ampelfarbe."],
          ["ExoFOP", "Upload erst bei strenger grüner Freigabe; orange und gelb bleiben intern."]
        ],
        methodTitle: "Methodik",
        methodSub: "Von Gaia-Sternparametern bis zur vorläufigen SPC/SPC_ART-Klassifikation.",
        methodNotice: "Gaia liefert Sternparameter und Distanz. TESS liefert Lichtkurven und Sektorfenster. BLS/TLS sucht periodische Transit-Signale. Die Gesamtbewertung berücksichtigt Signalprüfung und abgeschlossene Validierungen; sie ist keine Planetenwahrscheinlichkeit. SPC bedeutet starker Planetenkandidat; SPC_ART bedeutet starker Kandidat mit Artefakt- oder Systematikverdacht.",
        methodSteps: [
          ["Gaia DR3", "Sternparameter, Distanz und Astrometrie."],
          ["K-Zwerg Filter", "Nur nahe K-Zwerge (3900–5300 K) auswählen."],
          ["TESS-Sektoren", "Lichtkurven und Datenfenster prüfen."],
          ["BLS/TLS-Suche", "Periodische Transit-Signale suchen."],
          ["Gesamtbewertung", "Signal und abgeschlossene Validierungen bewerten."],
          ["SPC / SPC_ART", "Starke Kandidaten von Artefakt-Risiken trennen."],
          ["HZ-Review", "Habitable-Zone-Kontext und Follow-up priorisieren."]
        ],
        labelTitle: "Kandidatenlabels",
        labelSub: "Kurze Leseregel für die wichtigsten Kwarves-Statuswerte.",
        labelHeaders: ["Label", "Bedeutung"],
        topTitle: "Top Kandidaten",
        topSub: "Kompakte Entscheidungsliste. Details stehen im Kandidatenprofil.",
        topHeaders: ["Rang", "TIC", "Distanz ly", "Periode Tage", "HZ-Klasse", "Gesamt /100", "Label", "Nächster Schritt"],
        followupTitle: "Follow-up Kandidaten",
        followupSub: "Alle internen Follow-up-Faelle, getrennt von normalem Orange.",
        statsTitle: "Statistik-Plots",
        statsSub: "Verteilungen aus den vorhandenen Matrix- und Kandidatenfeldern.",
        chartTitles: ["Gesamtbewertung /100", "Transitanzahl", "Distanz", "HZ-Klassen", "Label-Verteilung", "TESS-Sektoren"],
        signalTitle: "Datenlage vs. Signal",
        signalSub: "Warum starke Signale trotzdem gelb bleiben können, wenn die Datenlage unsicher ist.",
        signalCells: [
          ["", "Signal schwach", "Signal mittel", "Signal stark"],
          ["Daten gut", ["Gute Daten + schwach", "Beobachten / Recheck", "Signal reicht noch nicht für Follow-up."], ["Gute Daten + mittel", "SPC_ART / Review", "Manuelle Prüfung entscheidet."], ["Gute Daten + stark", "SPC / Follow-up", "Beste öffentliche Kandidatenliste."]],
          ["Daten mittel", ["Mittel + schwach", "Low Recheck", "Neue Sektoren können helfen."], ["Mittel + mittel", "SPC_ART", "Artefakt- oder Systematikrisiko offen."], ["Mittel + stark", "SPC_ART / mehr Daten", "Nicht grün ohne stabile Datenlage."]],
          ["Daten schlecht", ["Schlecht + schwach", "Ignorieren / niedrige Priorität", "Keine belastbare Evidenz."], ["Schlecht + mittel", "NEEDS_MORE_TESS_DATA", "Zu wenig Abdeckung."], ["Schlecht + stark", "SPC_ART / mehr Daten nötig", "Starkes Signal, aber noch nicht sicher."]]
        ],
        timelineTitle: "TESS-Beobachtungsplan",
        timelineSub: "Vorbereitung für Sektorverlauf, Year-8-Treffer und Recheck-Planung.",
        timelineNotice: "Ein Year-8-Treffer bedeutet nicht, dass das Ziel acht Jahre lang nicht beobachtet wurde. Er bedeutet, dass die Kandidatenposition mit erwarteter oder geplanter TESS-Year-8-Abdeckungsgeometrie überlappt und gegen offizielle Sektorprodukte geprüft werden sollte. Die Geometrie ist aktuell eine robuste Missionsansicht, aber keine exakte Himmelsprojektion.",
        footerMini: "Unabhängiges Citizen-Science-Projekt. Keine offizielle NASA/ESA-Verbindung. Datenquellen: Gaia DR3/DR4, TESS/MAST, PLATO (Eingangskatalog). Keine kommerzielle Nutzung; Forschungs- und Lernprojekt."
      };
  setText("#introEyebrow", visitorCopy.introEyebrow);
  setText("#introClaim", visitorCopy.introClaim);
  setText("#introText", visitorCopy.introText);
  const introDisclaimerEl = document.getElementById("introDisclaimer");
  if (introDisclaimerEl) introDisclaimerEl.innerHTML = visitorCopy.disclaimer;
  setText("#visitorStatusTitle", visitorCopy.statusTitle);
  setText("#visitorStatusSub", visitorCopy.statusSub);
  const decisionSummaryEl = document.getElementById("decisionSummary");
  if (decisionSummaryEl) decisionSummaryEl.innerHTML = visitorCopy.decisionCards.map(([title, text]) => `
    <article class="decision-card">
      <strong>${title}</strong>
      <p>${text}</p>
    </article>
  `).join("");
  setText("#methodTitle", visitorCopy.methodTitle);
  setText("#methodSub", visitorCopy.methodSub);
  setText("#methodNotice", visitorCopy.methodNotice);
  document.getElementById("methodSteps").innerHTML = visitorCopy.methodSteps.map((step, index) => `
    <article class="method-step"><span>${index + 1}</span><strong>${step[0]}</strong><p class="mini">${step[1]}</p></article>
  `).join("");
  setText("#labelLegendTitle", visitorCopy.labelTitle);
  setText("#labelLegendSub", visitorCopy.labelSub);
  document.getElementById("labelLegendHeader").innerHTML = visitorCopy.labelHeaders.map((value) => `<th>${value}</th>`).join("");
  setText("#topCandidatesTitle", visitorCopy.topTitle);
  setText("#topCandidatesSub", visitorCopy.topSub);
  document.getElementById("topCandidatesHead").innerHTML = `<tr>${visitorCopy.topHeaders.map((value) => `<th>${value}</th>`).join("")}</tr>`;
  setText("#followupCandidatesTitle", visitorCopy.followupTitle);
  setText("#followupCandidatesSub", visitorCopy.followupSub);
  setText("#statisticsTitle", visitorCopy.statsTitle);
  setText("#statisticsSub", visitorCopy.statsSub);
  document.querySelectorAll("#statisticsPanel .chart-card h3").forEach((node, index) => {
    node.textContent = visitorCopy.chartTitles[index] || node.textContent;
  });
  setText("#signalMatrixTitle", visitorCopy.signalTitle);
  setText("#signalMatrixSub", visitorCopy.signalSub);
  document.getElementById("signalMatrixGrid").innerHTML = `
    <div class="matrix-axis"></div>
    ${visitorCopy.signalCells[0].slice(1).map((value) => `<div class="matrix-axis">${value}</div>`).join("")}
    ${visitorCopy.signalCells.slice(1).map((row) => `
      <div class="matrix-axis">${row[0]}</div>
      ${row.slice(1).map((cell, index) => {
        const cls = row[0].includes("schlecht") || row[0].includes("Poor") || row[0].includes("Mauvais")
          ? (index === 0 ? "red" : "yellow")
          : (row[0].includes("gut") || row[0].includes("Good") || row[0].includes("Bonnes")) && index === 2
            ? "green"
            : "yellow";
        return `<article class="matrix-cell ${cls}"><span>${cell[0]}</span><strong>${cell[1]}</strong><p class="mini">${cell[2]}</p></article>`;
      }).join("")}
    `).join("")}
  `;
  setText("#observationTimelineTitle", visitorCopy.timelineTitle);
  setText("#observationTimelineSub", visitorCopy.timelineSub);
  setText("#observationTimelineNotice", visitorCopy.timelineNotice);
  setText("#footerMini", visitorCopy.footerMini);
  const yellowCopy = {
    de: {
      title: "Warum ist dieser Kandidat orange?",
      sub: "Orange bedeutet nicht schlecht: wissenschaftlich interessant, aber nicht sauber genug für automatisches Grün.",
      selected: "Ausgewählter oranger Kandidat",
      matrix: "Wert vs. Unsicherheitsgrund"
    },
    en: {
      title: "Why is this candidate orange?",
      sub: "Orange does not mean bad: scientifically interesting, but not clean enough for automatic green.",
      selected: "Selected orange candidate",
      matrix: "Value vs. uncertainty reason"
    },
    fr: {
      title: "Pourquoi ce candidat est-il orange ?",
      sub: "Orange ne signifie pas mauvais : scientifiquement intéressant, mais pas assez propre pour le vert automatique.",
      selected: "Candidat orange sélectionné",
      matrix: "Valeur vs raison d'incertitude"
    }
  }[state.lang] || {};
  setText("#yellowReasonTitle", yellowCopy.title);
  setText("#yellowReasonSub", yellowCopy.sub);
  setText("#yellowSelectedTitle", yellowCopy.selected);
  setText("#yellowMatrixTitle", yellowCopy.matrix);
  setTitle("#showHints", t("hint_button_title"));
  document.getElementById("globalSearch").placeholder = t("search_placeholder");
  if (els.curveSearch) els.curveSearch.placeholder = labels.curveSearch;

  const langSwitch = document.getElementById("langSwitch");
  if (langSwitch) {
    langSwitch.setAttribute("aria-label", t("lang_switch_label"));
    const langTitles = {
      de: state.lang === "fr" ? "Allemand" : state.lang === "en" ? "German" : "Deutsch",
      en: state.lang === "fr" ? "Anglais" : state.lang === "en" ? "English" : "Englisch",
      fr: state.lang === "fr" ? "Francais" : state.lang === "en" ? "French" : "Französisch"
    };
    langSwitch.querySelectorAll("[data-lang]").forEach((button) => {
      button.classList.toggle("active", button.dataset.lang === state.lang);
      const targetLang = button.dataset.lang || "de";
      button.title = langTitles[targetLang] || targetLang.toUpperCase();
      button.setAttribute("aria-label", langTitles[targetLang] || targetLang.toUpperCase());
    });
  }

  // labels follow the value element (#kpiSpcPrep, #kpiViolet, ...), not the tile position
  [["kpiTotal", "kpi_total_sub", "folder-tree"], ["kpiGreen", "kpi_green_sub", "arrow-up-right"], ["kpiYellow", "kpi_yellow_sub", "hourglass"],
   ["kpiSpcPrep", "kpi_spc_prep_sub", "list-checks"], ["kpiViolet", "kpi_violet_sub", "sun-medium"],
   ["kpiArchive", "kpi_archive_sub", "badge-check"]]
    .forEach(([id, key, icon]) => {
      const line = document.getElementById(id)?.closest(".card, .tier-tab")?.querySelector(".metric-line");
      if (line) line.innerHTML = `<i data-lucide="${icon}"></i> ${t(key)}`;
    });
  const fpLine = document.getElementById("kpiFpArchive")?.closest(".card")?.querySelector(".metric-line");
  if (fpLine) fpLine.innerHTML = `<i data-lucide="circle-x"></i> ${tr("Fehlalarm (Archiv)", "False positive (archive)", "Faux positif (archive)")}`;

  setText("#treePanel h2", labels.treeTitle);
  setText("#treePanel .panel-subtitle", labels.treeSub);
  setTitle("#refreshTree", labels.treeRefresh);

  setText("#mapPanel h2", labels.mapTitle);
  setText("#mapPanel > .panel-header .panel-subtitle", labels.mapSub);
  setText('[data-color-filter="all"]', t("filter_all"));
  setText('[data-color-filter="green"]', t("filter_green"));
  setText('[data-color-filter="yellow"]', t("filter_yellow"));
  setText('[data-color-filter="spc-prep"]', t("filter_spc_prep"));
  setText('[data-color-filter="vvt"]', t("filter_vvt"));
  setText('[data-color-filter="ttv"]', t("filter_ttv"));
  setText('[data-color-filter="red"]', t("filter_red"));
  setText('[data-color-filter="violet"]', t("filter_violet"));
  setText("#vvtQueueTitle", t("vvt_queue_title"));
  setText("#vvtQueueSub", t("vvt_queue_sub"));
  setLegendText('[data-map-legend-filter="darkgreen"]', t("map_legend_confirmed"));
  setLegendText('[data-map-legend-filter="green"]', t("map_legend_green"));
  setLegendText('[data-map-legend-filter="yellow"]', t("map_legend_yellow"));
  setLegendText('[data-map-legend-filter="spc-prep"]', t("map_legend_spc_prep"));
  setLegendText('[data-map-legend-filter="red"]', t("map_legend_red"));
  setLegendText('[data-map-legend-filter="needs-data"]', t("map_legend_violet"));
  setText('[data-map-legend-label="selected"]', t("map_legend_selected"));
  setLegendText('[data-map-legend-label="sun"]', t("map_legend_sun"));
  setText('[data-map-legend-filter="all"]', t('filter_all'));
  setLegendText('[data-map-legend-filter="violet"]', t('map_legend_hz'));
  setText("#mapPanel .map-side .notice", currentMapNoticeText());
  setText("#mapSelectedTic + span", labels.mapSelected);
  setText("#mapObservedSectors + span", labels.mapObserved);
  setText("#mapNextRecheck + span", labels.mapNext);
  if (!state.selected) {
    setText("#mapCoverageStatus", t("map_status_hint"));
  }
  setText("#visibleCount + span", labels.mapVisible);
  setText("#lcCount + span", labels.mapLc);
  setText("#generatedAt + span", labels.mapData);

  setText("#tessCompareCard h3", labels.tessCompareTitle);
  setText("#tessCompareCard h3 + p", t("tess_notice_symbolic"));
  setLegendText("#tessPanel .tess-sector-note .legend-item:nth-child(1)", t("tess_label_candidate_sector"));
  setLegendText("#tessPanel .tess-sector-note .legend-item:nth-child(2)", t("tess_label_observed"));
  setLegendText("#tessPanel .tess-sector-note .legend-item:nth-child(3)", t("tess_label_planned"));
  setLegendText("#tessPanel .tess-sector-note .legend-item:nth-child(4)", t("tess_label_background"));
  setText("#tessMiniOverlapLabel", labels.tessMiniOverlap);
  setText("#tessMiniCurrentLabel", labels.tessMiniCurrent);
  setText("#tessMiniCoverageLabel", labels.tessMiniCoverage);
  setText("#tessTimelineObservedLabel", t("timeline_observed"));
  setText("#tessTimelinePlannedLabel", t("timeline_planned"));
  setText("#tessTimelineNextLabel", t("timeline_next"));
  setText(".map-selected-head h3", t("selected_title"));
  setText(".map-selected-head p", t("selected_subtitle"));
  setTitle("#showSelectedCurve", labels.selectedCurveTitle);

  setText("#tessPanel h2", labels.tessPanelTitle);
  setText("#tessPanel .panel-subtitle", labels.tessPanelSub);
  const aboutPanelTitle = document.querySelector("#aboutProjectPanel .panel-header h2");
  if (aboutPanelTitle) aboutPanelTitle.textContent = t("about_project_title");
  setTitle("#refreshTess", labels.tessRefresh);
  setText("#tessPanel .tess-kpi:nth-child(1) span", labels.tessKpiCurrent);
  setText("#tessPanel .tess-kpi:nth-child(2) span", labels.tessKpiWindow);
  setText("#tessPanel .tess-kpi:nth-child(3) span", labels.tessKpiTotal);
  setText("#tessPanel .tess-kpi:nth-child(4) span", labels.tessKpiPrime);
  const tessNotice = document.querySelector("#tessPanel .panel-body .notice");
  if (tessNotice) {
    tessNotice.innerHTML = `<strong>${labels.tessNoticeStatus}</strong> <span id="tessCurrentStatus">-</span><br />
      <strong>${labels.tessNoticeYear8}</strong> <span id="tessYear8Info">-</span><br />
      <strong>${labels.tessNoticeGeometry}</strong> <span id="tessGeometryInfo">-</span>`;
    els.tessCurrentStatus = document.getElementById("tessCurrentStatus");
    els.tessYear8Info = document.getElementById("tessYear8Info");
    els.tessGeometryInfo = document.getElementById("tessGeometryInfo");
  }
  document.querySelectorAll("#tessPanel thead th").forEach((th, index) => {
    th.textContent = labels.tessTableSector;
    if (index === 1) th.textContent = labels.tessTableStart;
    if (index === 2) th.textContent = labels.tessTableEnd;
    if (index === 3) th.textContent = labels.tessTableStatus;
    if (index === 4) th.textContent = labels.tessTableArrangement;
  });
  setText("#tessPanel .tess-sources a:nth-child(1)", labels.tessSource1);
  setText("#tessPanel .tess-sources a:nth-child(2)", labels.tessSource2);

  setText("#curvesPanel h2", labels.curvesTitle);
  setText('[data-curve-filter="all"]', t("curves_filter_all"));
  setText('[data-curve-filter="violet"]', t("curves_filter_violet"));
  setText('[data-curve-filter="green"]', t("curves_filter_green"));
  setText('[data-curve-filter="spc-prep"]', t("curves_filter_spc_prep"));
  setText('[data-curve-filter="orange"]', t("curves_filter_orange"));
  setText('[data-curve-filter="red"]', t("curves_filter_red"));
  renderCurveFilterCounts();
  setTitle("#openCurveCandidate", labels.curveOpenCandidate);

  setText("#tablePanel h2", labels.tableTitle);
  setText("#tablePanel .panel-subtitle", labels.tableSub);
  document.querySelectorAll("#tablePanel thead th").forEach((th, index) => {
    th.textContent = labels.tableHeaders[index] || th.textContent;
  });

  setText("#docsPanel h2", labels.docsTitle);
  setText("#docsPanel .panel-subtitle", labels.docsSub);
  setTitle("#refreshDocs", labels.docsRefresh);
  setText("#docsScriptsTitle", labels.docsScriptsTitle);
  setText("#docsScriptsSub", labels.docsScriptsSub);
  setText("#docsScriptsCloseLabel", labels.docsScriptsClose);
  document.querySelectorAll("#docsPanel .docs-table thead th").forEach((th, index) => {
    th.textContent = labels.docsHeaders[index] || th.textContent;
  });

  setText("#impressumPanel h2", labels.legalTitle);
  setText("#impressumPanel .panel-subtitle", labels.legalSub);
  const about = document.getElementById("aboutSection");
  const impressum = document.getElementById("impressumSection");
  const privacy = document.getElementById("privacySection");
  if (about) about.innerHTML = labels.aboutHtml;
  if (impressum) impressum.innerHTML = labels.impressumHtml;
  if (privacy) privacy.innerHTML = labels.privacyHtml;

  setText("#adminPanel h2", labels.adminTitle);
  setText("#adminPanel .panel-subtitle", labels.adminSub);
  setTitle("#refreshAdmin", labels.adminRefresh);
  setText("#adminLoginCard h3", labels.adminLoginTitle);
  setText("#adminLoginCard .muted", labels.adminLoginSub);
  setText("#adminUserLabel", labels.adminUser);
  setText("#adminPassLabel", labels.adminPass);
  setText("#adminLoginButtonLabel", labels.adminLoginBtn);
  const adminResetBtn = document.getElementById("adminResetStats");
  if (adminResetBtn) adminResetBtn.innerHTML = `<i data-lucide="eraser"></i> ${labels.adminReset}`;
  const adminLogoutBtn = document.getElementById("adminLogout");
  if (adminLogoutBtn) adminLogoutBtn.innerHTML = `<i data-lucide="log-out"></i> ${labels.adminLogout}`;
  const adminGlobalNotice = document.querySelector("#adminStatsWrap .notice");
  if (adminGlobalNotice) {
    adminGlobalNotice.innerHTML = `<strong>${labels.adminGlobal}</strong> <span id="adminGlobalStatus">-</span><br />
      <strong>${labels.adminDetails}</strong> <span id="adminGlobalDetails">-</span><br />
      <strong>${labels.adminDashboard}</strong> <a id="adminGlobalDashboardLink" href="#" target="_blank" rel="noopener noreferrer">-</a><br />
      <strong>${labels.adminSelfFilter}</strong> <span id="adminSelfFilterStatus">-</span>`;
    els.adminGlobalStatus = document.getElementById("adminGlobalStatus");
    els.adminGlobalDetails = document.getElementById("adminGlobalDetails");
    els.adminGlobalDashboardLink = document.getElementById("adminGlobalDashboardLink");
    els.adminSelfFilterStatus = document.getElementById("adminSelfFilterStatus");
  }
  setText("#adminStatsWrap .admin-kpi:nth-child(1) span", labels.adminViews);
  setText("#adminStatsWrap .admin-kpi:nth-child(2) span", labels.adminSessions);
  setText("#adminStatsWrap .admin-kpi:nth-child(3) span", labels.adminAvg);
  setText("#adminStatsWrap .admin-kpi:nth-child(4) span", labels.adminLast);
  const adminCountryNotice = document.querySelectorAll("#adminStatsWrap .notice")[1];
  if (adminCountryNotice) {
    adminCountryNotice.innerHTML = `<strong>${labels.adminCountry}</strong> <span id="adminCurrentCountry">-</span><br />
      <strong>${labels.adminSource}</strong> <span id="adminCountrySource">-</span><br />
      <strong>${labels.adminNoteLabel}</strong> ${labels.adminHint}`;
    els.adminCurrentCountry = document.getElementById("adminCurrentCountry");
    els.adminCountrySource = document.getElementById("adminCountrySource");
  }
  document.querySelectorAll("#adminCountryTable thead th").forEach((th, index) => {
    th.textContent = labels.adminCountryHeaders[index] || th.textContent;
  });

  setText(".site-footer-alert", t("footer_alert"));
  setText('.site-footer-links a[href="#aboutSection"]', t("footer_about"));
  setText('.site-footer-links a[href="#impressumSection"]', t("footer_impressum"));
  setText('.site-footer-links a[href="#privacySection"]', t("footer_privacy"));
  setText('.site-footer-links a[href*="github.com"]', t("footer_github"));

  tessMission.year8Description = t("year8_description");
  tessMission.geometryDescription = t("geometry_description");
  if (!analytics.countryResolved) {
    analytics.countrySource = t("admin_country_source_unknown");
    if (!analytics.countryName || analytics.countryCode === "UN") {
      analytics.countryName = t("table_country_unknown");
    }
  }
  setTessCompareCollapsed(Boolean(els.tessCompareCard?.classList.contains("is-collapsed")), false);
  document.querySelectorAll(".panel-collapse-toggle").forEach((button) => {
    collapseButtonState(button, button.getAttribute("aria-expanded") === "false");
  });

  window.lucide?.createIcons();
}

document.querySelectorAll("[data-nav-target]").forEach((button) => {
  button.addEventListener("click", () => {
    const target = button.dataset.navTarget;
    setNavButtonActive(target);
    scrollToPanel(target);
  });
});

// search button in the nav: jump to the search field above the candidate list and put the cursor in it
document.querySelector("[data-nav-search]")?.addEventListener("click", () => {
  scrollToPanel("tablePanel");
  const field = document.getElementById("globalSearch");
  if (!field) return;
  field.scrollIntoView({ behavior: "smooth", block: "center" });
  field.focus({ preventScroll: true });
});

// each archive tile opens and closes its list right below it
[["kpiArchiveCard", "completedPlanetsArchive"], ["kpiFpArchiveCard", "falsePositiveArchive"]].forEach(([tileId, listId]) => {
  const tile = document.getElementById(tileId);
  const list = document.getElementById(listId);
  if (!tile || !list) return;
  tile.addEventListener("click", () => { list.open = !list.open; });
  list.addEventListener("toggle", () => {
    tile.setAttribute("aria-expanded", String(list.open));
    tile.classList.toggle("is-open", list.open);
  });
});

document.querySelectorAll("#langSwitch [data-lang]").forEach((button) => {
  button.addEventListener("click", () => {
    const lang = button.dataset.lang;
    if (!lang || lang === state.lang) return;
    setLanguage(lang, true);
    applyLanguageToUi();
    renderAll();
  });
});

document.querySelectorAll("[data-doc-anchor]").forEach((link) => {
  link.addEventListener("click", (event) => {
    const targetId = link.dataset.docAnchor;
    const panelTarget = link.dataset.panelTarget || "docsPanel";
    if (!targetId) return;
    event.preventDefault();
    setNavButtonActive(panelTarget);
    scrollToPanel(panelTarget);
    window.requestAnimationFrame(() => {
      const node = document.getElementById(targetId);
      if (node) node.scrollIntoView({ behavior: "smooth", block: "start" });
    });
    history.replaceState(null, "", `#${targetId}`);
  });
});

// tier tabs and list filters belong together: a KPI tab filters the candidate list, a list filter selects its tab
// (2026-12-18: with the HZ tab active, the unfiltered list still showed hot candidates at the top)
const TAB_FILTER = { total: "all", green: "green", yellow: "yellow", spcPrep: "spc-prep", violet: "violet" };
// "all" selects no tab, so an own tab (favourites, ...) that resets the list to "all" stays selected
const FILTER_TAB = Object.fromEntries(Object.entries(TAB_FILTER).filter(([, filter]) => filter !== "all").map(([tab, filter]) => [filter, tab]));

const colorFilterControls = setupColorFilterControls({
  root: document, state,
  onChange: () => {
    draw2dMap();
    update3dData();
    renderTable();
    if (FILTER_TAB[state.colorFilter]) selectTierTab(FILTER_TAB[state.colorFilter]);
  }
});

document.querySelectorAll("[data-map-mode]").forEach((button) => {
  button.addEventListener("click", () => {
    state.mapMode = button.dataset.mapMode;
    document.querySelectorAll("[data-map-mode]").forEach((item) => item.classList.remove("active"));
    button.classList.add("active");
    els.mapFrame.classList.toggle("mode-3d", state.mapMode === "3d");
    if (state.mapMode === "3d") {
      init3dMap();
      update3dData();
      resize3d();
    } else {
      draw2dMap();
    }
  });
});

function zoomMap(value) {
  applyMapZoom(value);
  if (state.mapMode === "3d") {
    resize3d();
  } else {
    draw2dMap();
  }
}

document.querySelectorAll("[data-map-zoom]").forEach((button) => {
  button.addEventListener("click", () => {
    const action = button.dataset.mapZoom;
    if (action === "in") zoomMap(mapZoom * 1.25);
    if (action === "out") zoomMap(mapZoom / 1.25);
    if (action === "reset") { resetMapPan(); zoomMap(1); }
  });
});

// Drag the 2D and 3D star maps. Mouse/pen: drag shifts the map. Touch: one finger scrolls the page as usual,
// two fingers shift and pinch-zoom the map (touch events below). A short tap still selects a star (click);
// after a real drag the click is ignored.
const mapPointers = new Map();
let mapDrag = null;
let suppressMapClick = false;

function mapPointerCentre() {
  const points = [...mapPointers.values()];
  const x = points.reduce((sum, p) => sum + p.x, 0) / points.length;
  const y = points.reduce((sum, p) => sum + p.y, 0) / points.length;
  const spread = points.length > 1 ? Math.hypot(points[0].x - points[1].x, points[0].y - points[1].y) : 0;
  return { x, y, spread };
}

function shiftMap(dx, dy) {
  if (state.mapMode === "3d") {
    const units = map3dUnitsPerPixel();
    mapPan.x3d -= dx * units;
    mapPan.y3d += dy * units;
    update3dCameraZoom();
  } else {
    mapPan.x += dx;
    mapPan.y += dy;
    draw2dMap();
  }
}

els.mapFrame.addEventListener("pointerdown", (event) => {
  if (event.pointerType === "touch") return;
  if (event.target.closest(".map-zoom-controls") || (event.pointerType === "mouse" && event.button !== 0)) return;
  mapPointers.set(event.pointerId, { x: event.clientX, y: event.clientY });
  mapDrag = { ...mapPointerCentre(), moved: mapDrag?.moved || false };
  els.mapFrame.setPointerCapture?.(event.pointerId);
});

els.mapFrame.addEventListener("pointermove", (event) => {
  if (!mapPointers.has(event.pointerId) || !mapDrag) return;
  mapPointers.set(event.pointerId, { x: event.clientX, y: event.clientY });
  const now = mapPointerCentre();
  const dx = now.x - mapDrag.x;
  const dy = now.y - mapDrag.y;
  if (!mapDrag.moved && Math.hypot(dx, dy) < 4 && !(now.spread && mapDrag.spread && Math.abs(now.spread - mapDrag.spread) > 4)) return;
  mapDrag.moved = true;
  els.mapFrame.classList.add("is-dragging");
  if (now.spread && mapDrag.spread) zoomMap(mapZoom * (now.spread / mapDrag.spread));
  shiftMap(dx, dy);
  mapDrag = { ...now, moved: true };
});

function endMapPointer(event) {
  if (!mapPointers.delete(event.pointerId)) return;
  if (mapDrag?.moved) { suppressMapClick = true; setTimeout(() => { suppressMapClick = false; }, 0); }
  mapDrag = mapPointers.size ? { ...mapPointerCentre(), moved: mapDrag?.moved || false } : null;
  if (!mapPointers.size) els.mapFrame.classList.remove("is-dragging");
}
els.mapFrame.addEventListener("pointerup", endMapPointer);
els.mapFrame.addEventListener("pointercancel", endMapPointer);

let mapTouch = null;
function mapTouchCentre(touches) {
  const [a, b] = [touches[0], touches[1]];
  return { x: (a.clientX + b.clientX) / 2, y: (a.clientY + b.clientY) / 2, spread: Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY) };
}
els.mapFrame.addEventListener("touchstart", (event) => {
  if (event.touches.length !== 2) { mapTouch = null; return; }
  event.preventDefault();
  mapTouch = mapTouchCentre(event.touches);
}, { passive: false });
els.mapFrame.addEventListener("touchmove", (event) => {
  if (event.touches.length !== 2 || !mapTouch) return;
  event.preventDefault();
  const now = mapTouchCentre(event.touches);
  if (mapTouch.spread && now.spread) zoomMap(mapZoom * (now.spread / mapTouch.spread));
  shiftMap(now.x - mapTouch.x, now.y - mapTouch.y);
  mapTouch = now;
  suppressMapClick = true;
}, { passive: false });
// iOS Safari treats two fingers as page zoom (gesture events) unless the map claims them.
["gesturestart", "gesturechange"].forEach((name) => els.mapFrame.addEventListener(name, (event) => event.preventDefault(), { passive: false }));

els.mapFrame.addEventListener("touchend", (event) => {
  if (event.touches.length < 2 && mapTouch) {
    mapTouch = null;
    setTimeout(() => { suppressMapClick = false; }, 350);
  }
});

els.mapFrame.addEventListener("wheel", (event) => {
  event.preventDefault();
  const direction = event.deltaY < 0 ? 1.12 : 1 / 1.12;
  zoomMap(mapZoom * direction);
}, { passive: false });

document.querySelectorAll("[data-tess-map-mode]").forEach((button) => {
  button.addEventListener("click", () => {
    state.tessMapMode = button.dataset.tessMapMode;
    document.querySelectorAll("[data-tess-map-mode]").forEach((item) => item.classList.remove("active"));
    button.classList.add("active");
    els.tessSectorFrame.classList.toggle("mode-3d", state.tessMapMode === "3d");
    if (state.tessMapMode === "3d") {
      initTessSector3d();
      resizeTessSector3d();
    } else {
      const tessState = buildTessScheduleState();
      drawTessSector2d(tessState);
      updateTessSector3dData(tessState);
    }
  });
});

if (els.tessCompareToggle) {
  els.tessCompareToggle.addEventListener("click", () => {
    const card = els.tessCompareCard;
    const collapsed = card ? !card.classList.contains("is-collapsed") : false;
    setTessCompareCollapsed(collapsed, true);
  });
}

if (els.toggleSelectedCard && els.selectedCardSection) {
  els.toggleSelectedCard.addEventListener("click", () => {
    const section = els.selectedCardSection;
    const collapsed = !section.classList.contains("is-collapsed");
    setSelectedCardCollapsed(collapsed, true);
  });
}

document.querySelectorAll("[data-curve-filter]").forEach((button) => {
  button.addEventListener("click", () => {
    state.curveFilter = button.dataset.curveFilter;
    document.querySelectorAll("[data-curve-filter]").forEach((item) => item.classList.remove("active"));
    button.classList.add("active");
    renderCurves();
  });
});

document.querySelectorAll("[data-table-limit]").forEach((button) => {
  button.addEventListener("click", () => {
    state.tableLimit = button.dataset.tableLimit === "all" ? "all" : Number(button.dataset.tableLimit);
    document.querySelectorAll("[data-table-limit]").forEach((item) => item.classList.remove("active"));
    button.classList.add("active");
    renderTable();
  });
});

document.addEventListener("click", (e) => {
  const btn = e.target.closest(".page-btn");
  if (!btn) return;
  const dir = btn.dataset.page;
  let changed = false;
  if (dir === "prev" && state.tablePage > 0) {
    state.tablePage--;
    changed = true;
  }
  if (dir === "next") {
    state.tablePage++;
    changed = true;
  }
  if (!changed) return;
  renderTable();
  document.querySelector("#tablePanel .table-wrap")?.scrollTo({ top: 0, left: 0, behavior: "smooth" });
});

// One toolbar: a sort menu (same style as "More filters") plus a direction toggle, then the filters.
const sortOrderButton = document.getElementById("tableSortOrder");
const sortLabel = document.getElementById("tableSortLabel");
function syncSortControls() {
  const sortBy = state.sortBy || "evidence";
  document.querySelectorAll("[data-sort-option]").forEach((button) => {
    const active = button.dataset.sortOption === sortBy;
    button.classList.toggle("active", active);
    if (active && sortLabel) {
      sortLabel.dataset.i18n = button.dataset.i18n;
      sortLabel.textContent = button.textContent;
    }
  });
  if (sortOrderButton) sortOrderButton.textContent = (state.sortOrder || "desc") === "desc" ? "↓" : "↑";
}
document.querySelectorAll("[data-sort-option]").forEach((button) => {
  button.addEventListener("click", () => {
    state.sortBy = button.dataset.sortOption;
    state.sortOrder = "desc";
    state.tablePage = 0;
    button.closest("details")?.removeAttribute("open");
    syncSortControls();
    renderTable();
  });
});
// On phones the filter bar scrolls sideways and clips anything that drops below it, so the menus
// ("Weitere Filter", sort) are laid over the page right under their button instead.
function placeFilterMenu(details) {
  const menu = details.querySelector(".filter-more-menu");
  const row = details.closest(".filter-row");
  if (!menu || !row) return;
  const clipped = ["auto", "scroll"].includes(getComputedStyle(row).overflowX);
  if (!details.open || !clipped) {
    ["position", "top", "left", "right", "width", "zIndex"].forEach((key) => { menu.style[key] = ""; });
    return;
  }
  const rect = details.querySelector("summary").getBoundingClientRect();
  const width = Math.min(260, window.innerWidth - 32);
  const top = rect.bottom + 6;
  const left = Math.max(16, Math.min(rect.left, window.innerWidth - 16 - width));
  Object.assign(menu.style, { position: "fixed", top: `${top}px`, left: `${left}px`, right: "auto", width: `${width}px`, zIndex: "60" });
  // a transformed ancestor moves the reference box of position: fixed; correct by the measured offset
  const placed = menu.getBoundingClientRect();
  menu.style.top = `${top - (placed.top - top)}px`;
  menu.style.left = `${left - (placed.left - left)}px`;
}
document.querySelectorAll("#tablePanel details.filter-more").forEach((details) => {
  details.addEventListener("toggle", () => {
    if (details.open) {
      document.querySelectorAll("#tablePanel details.filter-more[open]").forEach((other) => { if (other !== details) other.open = false; });
    }
    placeFilterMenu(details);
  });
});
window.addEventListener("scroll", () => {
  document.querySelectorAll("#tablePanel details.filter-more[open]").forEach((details) => {
    const rect = details.querySelector("summary").getBoundingClientRect();
    if (rect.bottom < 0 || rect.top > window.innerHeight) details.open = false;
    else placeFilterMenu(details);
  });
}, { passive: true });
sortOrderButton?.addEventListener("click", () => {
  state.sortOrder = state.sortOrder === "desc" ? "asc" : "desc";
  state.tablePage = 0;
  syncSortControls();
  renderTable();
});

els.globalSearch.addEventListener("input", () => {
  state.tablePage = 0;
  renderTable();
  renderAdmin();
  draw2dMap();
  update3dData();
});

els.curveSearch?.addEventListener("input", () => renderCurves());

els.rows.addEventListener("click", (event) => {
  const row = event.target.closest("tr[data-tic]");
  if (!row) return;
  const candidate = data.candidates.find((item) => item.tic === Number(row.dataset.tic));
  if (candidate) selectCandidate(candidate);
});

els.rows.addEventListener("keydown", (event) => {
  if (!["Enter", " "].includes(event.key)) return;
  const row = event.target.closest("tr[data-tic]");
  if (!row) return;
  event.preventDefault();
  const candidate = data.candidates.find((item) => item.tic === Number(row.dataset.tic));
  if (candidate) selectCandidate(candidate);
});

els.topCandidateRows.addEventListener("click", (event) => {
  const row = event.target.closest("tr[data-profile-tic]");
  if (!row) return;
  const candidate = data.candidates.find((item) => item.tic === Number(row.dataset.profileTic));
  if (candidate) {
    selectCandidate(candidate, "profile");
    scrollToPanel("mapPanel");
  }
});

els.followupCandidateRows.addEventListener("click", (event) => {
  const row = event.target.closest("[data-followup-tic]");
  if (!row) return;
  const candidate = data.candidates.find((item) => item.tic === Number(row.dataset.followupTic));
  if (candidate) {
    selectCandidate(candidate, "followup");
    scrollToPanel("mapPanel");
  }
});

els.vvtCandidateRows?.addEventListener("click", (event) => {
  const row = event.target.closest("[data-vvt-tic]");
  if (!row) return;
  const candidate = data.candidates.find((item) => item.tic === Number(row.dataset.vvtTic));
  if (candidate) {
    selectCandidate(candidate, "vvt");
    scrollToPanel("selectedCardSection");
  }
});

els.topCandidatesRow?.addEventListener("click", (event) => {
  const chip = event.target.closest("[data-tic]");
  if (!chip) return;
  const candidate = data.candidates.find((item) => item.tic === Number(chip.dataset.tic));
  if (candidate) {
    selectCandidate(candidate, "profile");
  }
});

els.toggleFollowupList?.addEventListener("click", () => {
  const panel = document.querySelector(".followup-subpanel");
  setFollowupCollapsed(!panel?.classList.contains("is-collapsed"));
});

els.curveList?.addEventListener("click", (event) => {
  const item = event.target.closest("[data-curve-tic]");
  if (!item) return;
  const candidate = data.lightcurveCandidates.find((entry) => entry.tic === Number(item.dataset.curveTic));
  if (!candidate) return;
  selectCandidate(candidate, "curve");
});

els.matrixStats.addEventListener("click", (event) => {
  const button = event.target.closest("[data-stat-tic]");
  if (!button) return;
  const candidate = data.candidates.find((item) => item.tic === Number(button.dataset.statTic));
  if (candidate) selectCandidate(candidate, "stats");
});

els.notificationList.addEventListener("click", (event) => {
  const button = event.target.closest("[data-notification-tic]");
  if (!button) return;
  const candidate = data.candidates.find((item) => item.tic === Number(button.dataset.notificationTic));
  if (candidate) {
    selectCandidate(candidate, "notification");
    closeNotifications();
    scrollToPanel("mapPanel");
  }
});

els.mapCanvas.addEventListener("click", (event) => {
  if (suppressMapClick) { suppressMapClick = false; return; }
  const rect = els.mapCanvas.getBoundingClientRect();
  const x = event.clientX - rect.left;
  const y = event.clientY - rect.top;
  let best = null;
  let bestDistance = Infinity;
  points2d.forEach((point) => {
    const distance = Math.hypot(point.x - x, point.y - y);
    if (distance < bestDistance) {
      best = point;
      bestDistance = distance;
    }
  });
  if (best && bestDistance <= Math.max(14, best.radius + 4)) {
    selectCandidate(best.candidate, "map");
  }
});

document.getElementById("showSelectedCurve")?.addEventListener("click", () => {
  const curve = curveForCandidate(state.selected);
  if (curve) {
    state.selectedCurve = curve;
    renderCurves(false, true);
    window.requestAnimationFrame(() => {
      document.getElementById("curveImageWrap")?.scrollIntoView({ behavior: "smooth", block: "center" });
    });
  } else {
    showToast(t("toast_no_curve_for_candidate"));
  }
});

document.getElementById("openCurveCandidate").addEventListener("click", () => {
  if (state.selectedCurve) selectCandidate(state.selectedCurve, "curve");
});

document.getElementById("focusHz").addEventListener("click", () => {
  colorFilterControls.setFilter('violet');
  showToast(t("toast_filter_hz"));
});

document.getElementById("refreshData").addEventListener("click", () => {
  showToast(t("toast_refresh_data"));
});

document.getElementById("refreshTree")?.addEventListener("click", () => {
  renderTree();
  window.lucide?.createIcons();
  showToast(t("toast_tree_updated"));
});

document.getElementById("refreshDocs")?.addEventListener("click", () => {
  renderDocs();
  showToast(t("toast_docs_updated"));
});

document.getElementById("docsScriptsClose")?.addEventListener("click", () => {
  const scriptsWindow = document.getElementById("docsScriptsWindow");
  if (!scriptsWindow) return;
  scriptsWindow.open = false;
  scriptsWindow.scrollIntoView({ behavior: "smooth", block: "center" });
});

document.getElementById("refreshTess").addEventListener("click", () => {
  renderTess();
  showToast(t("toast_tess_updated"));
});

els.adminLoginForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const user = String(els.adminUserInput.value || "").trim();
  const pass = String(els.adminPassInput.value || "");
  if (!adminLoginConfigured(ADMIN_CREDENTIAL)) {
    els.adminLoginHint.textContent = tr("Admin-Login ist nicht eingerichtet (npm run admin-hash).", "Admin login is not set up (npm run admin-hash).", "La connexion admin n’est pas configurée (npm run admin-hash).");
    return;
  }
  let valid = false;
  try {
    valid = await verifyAdminLogin(user, pass, ADMIN_CREDENTIAL);
  } catch (_) {
    valid = false;
  }
  if (valid) {
    setAdminLoggedIn(true);
    setSessionGithubToken(await openToken(ADMIN_GITHUB_TOKEN, user, pass));  // manual tiles: save without asking
    renderSelected();  // the manual-tile dropdown in the candidate card is admin-only
    // back up after the login at the bottom of the page: to the selected star's light curve (manual-tile
    // dropdown), otherwise to the top of the page
    window.requestAnimationFrame(() => {
      if (state.selected && curveForCandidate(state.selected)) scrollSelectedCandidateIntoView();
      else window.scrollTo({ top: 0, behavior: "smooth" });
    });
    els.adminPassInput.value = "";
    els.adminLoginHint.textContent = "";
    renderAdmin();
    window.lucide?.createIcons();
    showToast(t("toast_admin_login_ok"));
  } else {
    els.adminLoginHint.textContent = t("login_failed");
    showToast(t("toast_admin_login_fail"));
  }
});

document.getElementById("adminLogout").addEventListener("click", () => {
  setAdminLoggedIn(false);
  setSessionGithubToken(null);
  renderSelected();
  renderAdmin();
  showToast(t("toast_admin_logout"));
});

els.adminToggleSelfFilter.addEventListener("click", () => {
  const next = !analytics.selfFilterEnabled;
  setSelfFilterEnabled(next);
  showToast(next
    ? t("toast_filter_self_on")
    : t("toast_filter_self_off"));
});

document.getElementById("adminResetStats").addEventListener("click", () => {
  if (!window.confirm(t("confirm_reset_stats"))) return;
  analytics.store = emptyAnalyticsStore();
  analytics.sessionStartedAt = Date.now();
  analytics.sessionClosed = false;
  analytics.sessionCounted = false;
  analytics.sessionCountCountryCode = "UN";
  if (!analytics.selfFilterEnabled) {
    analytics.store.totalViews = 1;
    analytics.store.totalSessions = 1;
    analytics.store.lastVisitAt = new Date().toISOString();
    const bucket = ensureCountryBucket(analytics.countryCode, analytics.countryName);
    bucket.views += 1;
    bucket.sessions += 1;
    analytics.sessionCounted = true;
    analytics.sessionCountCountryCode = analytics.countryCode || "UN";
  }
  saveAnalyticsStore();
  renderAdmin();
  showToast(t("toast_stats_reset"));
});

document.getElementById("refreshAdmin").addEventListener("click", () => {
  renderAdmin();
  showToast(t("toast_admin_refresh"));
});

document.getElementById("showHints").addEventListener("click", () => {
  openNotifications();
});

document.getElementById("closeNotifications").addEventListener("click", closeNotifications);

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") closeNotifications();
});

window.addEventListener("popstate", async () => {
  const candidate = candidateFromUrl();
  if (candidate) {
    await selectCandidate(candidate, "url", { updateUrl: false, scrollToDetail: false });
    return;
  }
  state.selected = null;
  state.selectedCandidate = null;
  state.activeCandidateId = null;
  state.selectedCurve = null;
  renderSelected();
  renderYellowReasonPanel();
  renderTable();
  renderCurves(false);
  draw2dMap();
  update3dSelection();
  renderTess();
});

window.addEventListener("resize", () => {
  window.requestAnimationFrame(() => {
    syncMobileOverviewPlacement();
    renderTable();
    draw2dMap();
    resize3d();
    const tessState = buildTessScheduleState();
    drawTessSector2d(tessState);
    updateTessSector3dData(tessState);
    resizeTessSector3d();
  });
});

window.addEventListener("pagehide", () => {
  finalizeAnalyticsSession();
});

initPanelCollapseControls();
setPanelCollapsed("tablePanel", false, true);
setTessCompareCollapsed(loadTessCompareCollapsed(), false);
(function initSelectedCardCollapse() {
  const collapsed = loadSelectedCardCollapsed();
  setSelectedCardCollapsed(collapsed, false);
})();
analytics.selfFilterEnabled = loadSelfFilterPreference();
applyLanguageToUi();
setupGlobalAnalytics();
updateDate();
startAnalyticsTracking();
syncMobileOverviewPlacement();
mobileOverviewQuery.addEventListener("change", syncMobileOverviewPlacement);

loadData().then(async (ok) => {
  fetch('quality-control-latest.json').then((response) => {
    if (!response.ok) throw new Error('Quality report unavailable');
    return response.json();
  }).then((report) => { qualityControlReport = report; renderQualityControlStatus(); }).catch(() => renderQualityControlStatus());
  if (!ok) {
    console.error('[kwarves] Data load failed - showing error');
    const errorDiv = document.createElement('div');
    errorDiv.style.cssText = 'position:fixed;top:50%;left:50%;transform:translate(-50%,-50%);background:#ff4444;color:white;padding:20px;border-radius:8px;font-size:18px;z-index:9999;';
    errorDiv.textContent = 'Fehler: Keine Daten geladen. Prüfe die Browser-Konsole (F12).';
    document.body.appendChild(errorDiv);
    return;
  }
  console.log('[kwarves] Data loaded successfully, starting render');
  const urlCandidate = candidateFromUrl();
  state.restoreSelectedTablePage = Boolean(urlCandidate);
  setPanelCollapsed("mapPanel", false, true);
  renderAll();
  syncMobileOverviewPlacement();
  if (urlCandidate) {
    await selectCandidate(urlCandidate, "url", { updateUrl: false, scrollToDetail: false });
    syncCandidateUrl(state.selectedCandidate || urlCandidate, true);
  }
  state.sortBy = "evidence";
  state.sortOrder = "desc";
  syncSortControls();
  if (state.tessMapMode === "3d") {
    initTessSector3d();
  }
});
setInterval(() => {
  updateDate();
  renderTess();
  renderAdmin();
}, 30000);


// ---- Manual tiles (own markings of the project owner) -------------------------------------------------
loadManualTiles().then(() => { renderManualTiles(); renderTable(); renderSelected(); });
loadReferenceCandidates().then(() => renderTierList());
fetch(`./toi-crossmatch.json?v=${Date.now()}`).then((r) => (r.ok ? r.json() : {})).catch(() => ({}))
  .then((data) => { setToiCrossmatch(data); renderTable(); renderReferenceCandidates(); });
loadPrevetting();

document.addEventListener("click", (event) => {
  const tile = event.target.closest("[data-manual-tile]");
  if (tile) { toggleManualTile(tile.dataset.manualTile); return; }
  if (handleAdminLongSmallClick(event)) return;
  if (handleAdminBatchVetClick(event)) return;
  if (handleAdminRvArchiveClick(event)) return;
  if (handleAdminPlatoTargetsClick(event)) return;
  const tierTab = event.target.closest("[data-tier-tab]");
  if (tierTab) {
    selectTierTab(tierTab.dataset.tierTab);
    colorFilterControls.setFilter(TAB_FILTER[tierTab.dataset.tierTab] || "all");
    return;
  }
  const pick = event.target.closest("[data-select-tic]");
  if (pick) {
    const candidate = data.candidates.find((item) => item.tic === Number(pick.dataset.selectTic));
    if (candidate) selectCandidate(candidate, "table");
  }
});

// Admin only (the dropdown is rendered only when logged in). Saving needs the owner's GitHub token: it is asked
// for once and kept in this browser. Visitors have no token and cannot change the published file.
document.addEventListener("change", async (event) => {
  const select = event.target.closest("select[data-manual-tile-tic]");
  if (!select) return;
  const tic = Number(select.dataset.manualTileTic);
  if (!githubToken()) {
    showToast(ADMIN_GITHUB_TOKEN
      ? tr("Bitte im Admin-Bereich ab- und neu anmelden: erst die Anmeldung entsperrt das Speichern.",
        "Please log out and in again in the admin area: only the login unlocks saving.",
        "Veuillez vous déconnecter puis vous reconnecter dans l’espace admin : seule la connexion débloque l’enregistrement.")
      : tr("Speichern noch nicht eingerichtet: einmalig „npm run admin-token“ im Ordner dashboard ausführen, dann neu anmelden.",
        "Saving is not set up yet: run “npm run admin-token” once in the dashboard folder, then log in again.",
        "Enregistrement pas encore configuré : lancer une fois « npm run admin-token » dans le dossier dashboard, puis se reconnecter."));
    renderSelected();
    return;
  }
  select.disabled = true;
  try {
    await saveManualTile(tic, select.value || null);
    setPendingAssignment(tic, select.value || null);
    showToast(tr("Gespeichert. Für alle sichtbar nach dem Deploy (etwa 5–10 Minuten).", "Saved. Visible to everyone after the deploy (about 5–10 minutes).", "Enregistré. Visible pour tous après le déploiement (environ 5–10 minutes)."));
  } catch (error) {
    if (error.status === 401 || error.status === 403 || error.status === 404) setGithubToken("");
    showToast(error.status === 409
      ? tr("Nicht gespeichert: Die Kacheldatei wurde gerade an anderer Stelle geändert. Bitte in einer Minute noch einmal wählen.", "Not saved: the tile file was just changed elsewhere. Please choose again in a minute.", "Non enregistré : le fichier des tuiles vient d’être modifié ailleurs. Réessayez dans une minute.")
      : tr(`Nicht gespeichert (${error.message}). Zugangsschlüssel prüfen.`, `Not saved (${error.message}). Check the token.`, `Non enregistré (${error.message}). Vérifiez le jeton.`));
  }
  renderManualTiles();
  renderTable();
  renderSelected();
});


// A reload always starts at the top: the browser would otherwise restore the last position (often the admin
// area at the bottom of the page).
try { if ("scrollRestoration" in history) history.scrollRestoration = "manual"; } catch (_) { /* old browsers */ }
window.scrollTo(0, 0);

