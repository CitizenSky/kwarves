// Admin test view: long-period, small candidates judged like HD 137010 b (Venner et al. 2026, ApJL 997, L38).
// The paper does not score points. A single transit cannot be validated statistically; instead every classical
// false-positive scenario must be excluded with the method that can exclude it (Sect. 3.3). Only when all are
// excluded does the signal count as a planet candidate. This view follows that logic per scenario:
//   excluded  - the paper's evidence for this scenario is present
//   partial   - part of that evidence is present (e.g. astrometry but no radial velocities)
//   open      - not measured; missing data is no evidence against a planet
//   refuted   - a measurement speaks for the false positive
// Ordering aid for the owner only, not evidence: evidence, colour and status of the pipeline stay unchanged.

export const LONG_PERIOD_DAYS = 50;
export const SMALL_RADIUS_EARTH = 2.0;
const RUWE_LIMIT = 1.4;

export function radiusOf(candidate) {
  for (const source of [candidate?.singleTransitSearch, candidate?.earthSimilarity]) {
    const value = Number(source?.planetRadiusEarth);
    if (Number.isFinite(value) && value > 0) return value;
  }
  return null;
}

export function periodOf(candidate) {
  return Number(candidate?.signalPeriodDays || candidate?.period || 0);
}

export function isLongAndSmall(candidate) {
  const radius = radiusOf(candidate);
  const long = periodOf(candidate) >= LONG_PERIOD_DAYS
    || ["SINGLE_TRANSIT", "DUO_TRANSIT"].includes(candidate?.singleTransitSearchStatus);
  return long && radius !== null && radius <= SMALL_RADIUS_EARTH;
}

// the four scenarios of Venner et al. 2026, Sect. 3.3 (plus instrumental systematics, Sect. 2.1)
export const SCENARIOS = {
  onTargetBinary: {
    label: ["Doppelstern auf dem Stern", "Eclipsing binary on target", "Binaire à éclipses sur la cible"],
    paper: ["Radialgeschwindigkeit und Astrometrie stabil (kein Rückstoß von km/s)", "radial velocity and astrometry stable (no km/s reflex)", "vitesse radiale et astrométrie stables (pas de réflexe en km/s)"],
  },
  backgroundBinary: {
    label: ["Doppelstern im Hintergrund", "Nearby or background binary", "Binaire proche ou d’arrière-plan"],
    paper: ["Lichtschwerpunkt bleibt; Bildgebung schließt helle Nachbarn aus (Gl. 3); U-Form", "centroid stays put; imaging excludes bright neighbours (Eq. 3); U shape", "centroïde stable ; l’imagerie exclut les voisins brillants (éq. 3) ; forme en U"],
  },
  hierarchicalTriple: {
    label: ["Gebundenes Dreifachsystem", "Hierarchical triple", "Système triple hiérarchique"],
    paper: ["Transitform (Gl. 4) plus Begleitergrenzen aus RV, Astrometrie und Bildgebung", "transit shape (Eq. 4) plus companion limits from RV, astrometry and imaging", "forme du transit (éq. 4) et limites de compagnon (VR, astrométrie, imagerie)"],
  },
  systematics: {
    label: ["Instrumenteneffekt / Systematik", "Instrumental systematics", "Systématique instrumentale"],
    paper: ["kein Zusammenhang mit Datenlücken, Lagekorrekturen, Rotation oder Umlauf", "no link to data gaps, pointing corrections, rotation or orbit", "aucun lien avec lacunes, corrections de pointage, rotation ou orbite"],
  },
};

function bestRvSeries(candidate) {
  const series = Object.values(candidate?.daceRv?.rv || {});
  return series.sort((a, b) => Number(b.rvCount || 0) - Number(a.rvCount || 0))[0] || null;
}

// measurements used by the scenarios: "ok", "fail", "doubt" (neither, e.g. elevated RUWE without an orbit) or
// null (not measured), each with a short reason
export function measurements(candidate, detail = {}) {
  const metrics = detail?.analysisIntegration?.sources?.native_v3?.metrics || {};
  const gaia = detail?.analysisIntegration?.sources?.gaia_dr3?.metrics || {};
  const validations = detail?.candidateAssessment?.validations || {};
  const flags = (detail?.singleTransitSearch || candidate?.singleTransitSearch || {}).flags || [];
  const release = candidate?.gaiaReleaseComparison || {};
  const m = {};

  const rv = bestRvSeries(candidate);
  const scatter = Number(rv?.rvScatterMs);
  m.rv = !rv || Number(rv.rvCount || 0) < 5 || !Number.isFinite(scatter) ? null
    : scatter < 100 ? { state: "ok", note: `${rv.rvCount} RV, ${scatter.toFixed(1)} m/s` }
      : scatter > 1000 ? { state: "fail", note: `RV-Streuung ${scatter.toFixed(0)} m/s` } : null;

  const nss = Object.values(gaia.nss_rows || {}).some((n) => Number(n) > 0);
  const ruwe = Number(gaia.ruwe);
  m.astrometry = (nss || Number(gaia.non_single_star) > 0 || release.companionIndicated || release.gaiaEclipsingBinary)
    ? { state: "fail", note: nss ? "Gaia-Bahnlösung" : "Gaia: Begleiter/Doppelstern" }
    : Number.isFinite(ruwe) ? (ruwe < RUWE_LIMIT ? { state: "ok", note: `RUWE ${ruwe.toFixed(2)}, keine Bahnlösung` } : { state: "doubt", note: `RUWE ${ruwe.toFixed(2)} erhöht (Zweifel, keine Bahnlösung)` })
      : null;

  const secondary = metrics.secondary_status;
  m.secondary = secondary === "NO_SIGNIFICANT_DIP" ? { state: "ok", note: "kein Sekundäreinbruch" }
    : secondary && !/INSUFFICIENT/.test(secondary) ? { state: "fail", note: "Sekundäreinbruch" } : null;

  const oddEven = metrics.odd_even_status;
  m.oddEven = !oddEven || /INSUFFICIENT/.test(oddEven) ? null
    : /SIGNIFICANT_DIFFERENCE/.test(oddEven) ? { state: "fail", note: "gerade/ungerade verschieden" } : { state: "ok", note: "gerade/ungerade gleich" };

  m.known = candidate?.knownObjectStatus === "KNOWN_FP_OR_EB" ? { state: "fail", note: "bekannter Doppelstern/Fehlalarm" } : null;

  const centroid = validations.source_localization?.status;
  m.centroid = centroid === "PASS" ? { state: "ok", note: "Lichtschwerpunkt bleibt" }
    : centroid === "FAILED" ? { state: "fail", note: "Lichtschwerpunkt wandert" } : null;

  const shape = detail?.transitShape;
  m.shape = shape === "U_SHAPE" ? { state: "ok", note: "U-Form" } : shape === "V_SHAPE" ? { state: "fail", note: "V-Form" } : null;

  // events of the periodic signal near a data gap (production near_gap, single_transit_search.periodic_event_gaps)
  const eventGaps = (candidate?.singleTransitSearch || detail?.singleTransitSearch || {}).periodicEventGaps;
  const covered = Number(eventGaps?.coveredEvents || 0);
  const nearGap = Number(eventGaps?.nearGapEvents || 0);
  const gap = detail?.dataGapRisk;
  m.gaps = (flags.includes("NEAR_DATA_GAP") || candidate?.singleTransitSearchStatus === "SYSTEMATICS_ONLY")
    ? { state: "fail", note: "an Datenlücke bzw. nur Systematik" }
    : covered && nearGap === covered ? { state: "fail", note: `alle ${covered} Ereignisse an einer Datenlücke` }
      : covered && nearGap * 2 >= covered ? { state: "doubt", note: `${nearGap} von ${covered} Ereignissen an einer Datenlücke` }
        : covered ? { state: "ok", note: `${nearGap} von ${covered} Ereignissen an einer Datenlücke` }
          : gap === "LOW" ? { state: "ok", note: "keine Datenlücke" } : null;

  const activity = validations.activity_systematics?.status;
  m.activity = activity === "PASS" ? { state: "ok", note: "Periode ≠ Rotation/TESS-Umlauf" }
    : activity === "FAILED" ? { state: "fail", note: "Periode passt zu Rotation/TESS-Umlauf" } : null;
  return m;
}

// refuting: measurements whose failure refutes the scenario; required: [measurement, what it is] pairs the paper
// needs to exclude it (null = not available in our data); partialFrom: measurements that support it in part
function scenario(refuting, required, partialFrom) {
  const fail = refuting.find((x) => x?.state === "fail");
  if (fail) return { state: "refuted", basis: [fail.note], missing: [] };
  const missing = required.filter(([x]) => x?.state !== "ok").map(([, what]) => what);
  if (!missing.length) return { state: "excluded", basis: required.map(([x]) => x.note), missing: [] };
  const partial = partialFrom.filter((x) => x?.state === "ok");
  return { state: partial.length ? "partial" : "open", basis: partial.map((x) => x.note), missing };
}

export function evaluateScenarios(candidate, detail = {}) {
  const m = measurements(candidate, detail);
  return {
    // RV is the paper's decisive test; clean astrometry alone is partial evidence
    onTargetBinary: scenario([m.rv, m.astrometry, m.secondary, m.oddEven, m.known],
      [[m.rv, "Radialgeschwindigkeiten (Rückstoß im km/s-Bereich)"]], [m.astrometry, m.secondary, m.oddEven]),
    // centroid plus imaging contrast (Eq. 3) and U shape; neighbour photometry or imaging is not in the data yet
    backgroundBinary: scenario([m.centroid, m.shape],
      [[m.centroid, "Lichtschwerpunkt"], [m.shape, "Transitform (U/V)"], [null, "Bildgebung bzw. Helligkeit der Nachbarsterne (Gl. 3)"]],
      [m.centroid, m.shape]),
    // transit shape (Eq. 4) plus companion limits from astrometry and radial velocity
    hierarchicalTriple: scenario([m.shape, m.astrometry],
      [[m.shape, "Transitform: Dauer mit/ohne Ein- und Austritt (Gl. 4)"], [m.astrometry, "Astrometrie ohne Begleiter"], [m.rv, "Radialgeschwindigkeiten"]],
      [m.astrometry, m.rv]),
    systematics: scenario([m.gaps, m.activity],
      [[m.gaps, "Datenlücken-Prüfung"], [m.activity, "Rotation/TESS-Umlauf-Prüfung"]], [m.gaps, m.activity]),
  };
}

// paper: a planet candidate needs every scenario excluded; partial evidence counts half for the ordering
export function tierOf(scenarios) {
  const states = Object.values(scenarios).map((s) => s.state);
  const excluded = states.filter((s) => s === "excluded").length;
  const partial = states.filter((s) => s === "partial").length;
  const refuted = states.includes("refuted");
  const score = excluded + partial / 2;
  const tier = refuted ? "D" : excluded === states.length ? "S" : score >= 3 ? "A" : score >= 2 ? "B" : score >= 1 ? "C" : "D";
  return { tier, excluded, partial, refuted, score };
}
