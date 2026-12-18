// Admin test view: long-period, small candidates judged like HD 137010 b (Venner et al. 2026, ApJL 997, L38).
// A single transit cannot be validated statistically; instead each classical false-positive scenario is
// checked with whatever method can exclude it, and methods beyond the light curve weigh more.
// Ordering aid for the owner only, not evidence: evidence, colour and status of the pipeline stay unchanged.
// A check without data is "open" and costs nothing (missing data is no evidence against a planet).

export const LONG_PERIOD_DAYS = 50;
export const SMALL_RADIUS_EARTH = 2.0;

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

// [weight, label de/en/fr, what it excludes]; hard checks send a failed candidate straight to tier D
export const CHECKS = {
  rv: { weight: 3, hard: true, label: ["Radialgeschwindigkeit stabil", "Radial velocity stable", "Vitesse radiale stable"], scenario: ["Doppelstern auf dem Stern", "eclipsing binary on target", "binaire à éclipses sur la cible"] },
  gaia: { weight: 3, hard: true, label: ["Gaia: kein Begleiter", "Gaia: no companion", "Gaia : pas de compagnon"], scenario: ["Doppelstern auf dem Stern, gebundener Begleiter", "on-target binary, bound companion", "binaire sur la cible, compagnon lié"] },
  blend: { weight: 3, hard: true, label: ["Lichtschwerpunkt bleibt", "Centroid stays put", "Centroïde stable"], scenario: ["Doppelstern im Hintergrund", "background eclipsing binary", "binaire d’arrière-plan"] },
  secondary: { weight: 2, hard: true, label: ["Kein Sekundäreinbruch", "No secondary eclipse", "Pas d’éclipse secondaire"], scenario: ["Doppelstern", "eclipsing binary", "binaire à éclipses"] },
  oddeven: { weight: 2, hard: true, label: ["Gerade/ungerade gleich tief", "Odd/even equal depth", "Pair/impair même profondeur"], scenario: ["Doppelstern mit doppelter Periode", "binary at twice the period", "binaire à période double"] },
  shape: { weight: 2, hard: true, label: ["U-Form statt V-Form", "U shape, not V", "Forme en U, pas en V"], scenario: ["Doppelstern im Hintergrund oder Dreifachsystem", "background binary or hierarchical triple", "binaire d’arrière-plan ou triple"] },
  systematics: { weight: 2, hard: true, label: ["Keine Datenlücke/Systematik", "No data gap or systematics", "Pas de lacune ni de systématique"], scenario: ["Instrumenteneffekt", "instrumental effect", "effet instrumental"] },
  known: { weight: 2, hard: true, label: ["Kein bekannter Doppelstern", "No known binary", "Pas de binaire connue"], scenario: ["bekannter Fehlalarm", "known false positive", "faux positif connu"] },
  depth: { weight: 1, hard: false, label: ["Tiefe konsistent", "Depth consistent", "Profondeur cohérente"], scenario: ["schwankende Tiefe", "varying depth", "profondeur variable"] },
  followup: { weight: 1, hard: false, label: ["Nachbeobachtbar (hell)", "Follow-up feasible (bright)", "Suivi possible (brillant)"], scenario: ["", "", ""] },
  lightcurve: { weight: 1, hard: false, label: ["Lichtkurve stützt Signal", "Light curve supports signal", "Courbe de lumière soutient le signal"], scenario: ["", "", ""] },
};

function bestRvSeries(candidate) {
  const series = Object.values(candidate?.daceRv?.rv || {});
  return series.sort((a, b) => Number(b.rvCount || 0) - Number(a.rvCount || 0))[0] || null;
}

// "ok" (scenario excluded), "fail" (speaks against a planet), "warn" (doubt), "open" (not measured)
export function evaluateChecks(candidate, detail = {}) {
  const metrics = detail?.analysisIntegration?.sources?.native_v3?.metrics || {};
  const flags = (detail?.singleTransitSearch || candidate?.singleTransitSearch || {}).flags || [];
  const result = {};

  const rv = bestRvSeries(candidate);
  const scatter = Number(rv?.rvScatterMs);
  result.rv = !rv || Number(rv.rvCount || 0) < 5 || !Number.isFinite(scatter) ? "open"
    : scatter < 100 ? "ok" : scatter > 1000 ? "fail" : "warn";

  const gaia = candidate?.gaiaReleaseComparison || {};
  result.gaia = gaia.companionIndicated || gaia.gaiaEclipsingBinary ? "fail"
    : (gaia.dr4Status === "NO_STRONG_CATALOGUE_INDICATOR" || candidate?.gaiaAstrometryStatus === "NO_STRONG_CATALOGUE_INDICATOR") ? "ok" : "open";

  const blend = metrics.blend_check;
  result.blend = flags.includes("BLENDED_APERTURE") ? "warn"
    : (!blend || blend === "NOT_RECOMPUTED") ? "open" : ["PASS", "NO_SHIFT", "CLEAN"].includes(blend) ? "ok" : "fail";

  const secondary = metrics.secondary_status;
  result.secondary = secondary === "NO_SIGNIFICANT_DIP" ? "ok" : (!secondary || /INSUFFICIENT/.test(secondary)) ? "open" : "fail";

  const oddEven = metrics.odd_even_status;
  result.oddeven = (!oddEven || /INSUFFICIENT/.test(oddEven)) ? "open" : /CONSISTENT/.test(oddEven) ? "ok" : "fail";

  const shape = detail?.transitShape;
  result.shape = shape === "U_SHAPE" ? "ok" : shape === "V_SHAPE" ? "fail" : "open";

  const gap = detail?.dataGapRisk;
  result.systematics = (flags.includes("NEAR_DATA_GAP") || candidate?.singleTransitSearchStatus === "SYSTEMATICS_ONLY") ? "fail"
    : gap === "LOW" ? "ok" : gap === "HIGH" ? "warn" : "open";

  const known = candidate?.knownObjectStatus;
  result.known = known === "NO_KNOWN_MATCH" ? "ok" : known === "KNOWN_FP_OR_EB" ? "fail" : "open";

  const depth = metrics.depth_status;
  result.depth = depth === "CONSISTENT_WITH_ERRORS" ? "ok" : depth === "DEPTH_VARIATION_REVIEW" ? "warn" : "open";

  result.followup = (Number(candidate?.tmag ?? 99) <= 10 || candidate?.rvFeasibilityStatus === "GREEN") ? "ok" : "open";
  result.lightcurve = ["SUPPORTS", "PARTIAL_SUPPORT"].includes(candidate?.transitEvidenceStatus) ? "ok" : "open";
  return result;
}

export const TIER_POINTS = { S: 11, A: 9, B: 7, C: 5 };

export function scoreChecks(checks) {
  const points = Object.entries(checks).reduce((sum, [name, state]) => sum + (state === "ok" ? CHECKS[name].weight : 0), 0);
  const hardFails = Object.entries(checks).filter(([name, state]) => state === "fail" && CHECKS[name].hard).map(([name]) => name);
  const maxPoints = Object.values(CHECKS).reduce((sum, check) => sum + check.weight, 0);
  let tier = "D";
  if (!hardFails.length) tier = points >= TIER_POINTS.S ? "S" : points >= TIER_POINTS.A ? "A" : points >= TIER_POINTS.B ? "B" : points >= TIER_POINTS.C ? "C" : "D";
  return { points, maxPoints, hardFails, tier };
}
