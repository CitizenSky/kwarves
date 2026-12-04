import { tr } from '../i18n.js';

// Gaia DR3 and DR4 side by side. DR3 stays the published reference; DR4 is a second layer.
// Neither release adds evidence points: Gaia constrains stellar, brown-dwarf and giant companions.

const RELEASE_STATUS = {
  NO_STRONG_CATALOGUE_INDICATOR: ["unauffällig", "unremarkable", "sans anomalie"],
  NSS_SOLUTION_REPORTED: ["Begleiter-Lösung", "companion solution", "solution de compagnon"],
  EXOPLANET_CANDIDATE_REPORTED: ["Gaia-Exoplanetenkandidat", "Gaia exoplanet candidate", "candidat exoplanète Gaia"],
  ASTROMETRY_NEEDS_REVIEW: ["RUWE erhöht", "RUWE elevated", "RUWE élevé"],
  EXCESS_NOISE_WITHOUT_NSS_SOLUTION: ["Zusatzstreuung ohne Lösung", "excess noise without solution", "bruit excédentaire sans solution"],
  INCOMPLETE_NSS_CHECK: ["Prüfung unvollständig", "check incomplete", "contrôle incomplet"],
  GAIA_SOURCE_UNRESOLVED: ["Quelle nicht zugeordnet", "source not matched", "source non appariée"]
};

const COMPARISON = {
  CONSISTENT_NO_COMPANION_INDICATOR: ["DR3 und DR4 unauffällig", "DR3 and DR4 unremarkable", "DR3 et DR4 sans anomalie"],
  COMPANION_CONFIRMED_BY_BOTH: ["Begleiter in DR3 und DR4", "companion in DR3 and DR4", "compagnon dans DR3 et DR4"],
  SOLUTIONS_DISAGREE: ["DR3- und DR4-Lösung widersprechen sich", "DR3 and DR4 solutions disagree", "solutions DR3 et DR4 contradictoires"],
  NEW_DR4_COMPANION_SOLUTION: ["Neue Begleiter-Lösung in DR4", "new companion solution in DR4", "nouvelle solution de compagnon dans DR4"],
  DR3_SOLUTION_NOT_IN_DR4: ["DR3-Lösung fehlt in DR4", "DR3 solution missing in DR4", "solution DR3 absente de DR4"],
  NEW_DR4_ASTROMETRIC_ANOMALY: ["Neue astrometrische Auffälligkeit in DR4", "new astrometric anomaly in DR4", "nouvelle anomalie astrométrique dans DR4"],
  DR3_ANOMALY_NOT_CONFIRMED: ["DR3-Auffälligkeit in DR4 nicht bestätigt", "DR3 anomaly not confirmed in DR4", "anomalie DR3 non confirmée dans DR4"],
  PERSISTENT_ASTROMETRIC_ANOMALY: ["Auffälligkeit in DR3 und DR4", "anomaly in DR3 and DR4", "anomalie dans DR3 et DR4"],
  DR4_NOT_AVAILABLE: ["DR4 nicht verfügbar", "DR4 not available", "DR4 non disponible"],
  INCOMPLETE: ["Abgleich unvollständig", "comparison incomplete", "comparaison incomplète"]
};

const pick = (entry, fallback) => (entry ? tr(entry[0], entry[1], entry[2]) : fallback || "-");

export function gaiaReleaseComparison(candidate) {
  return candidate?.gaiaReleaseComparison || null;
}

// Filter: everything a reviewer should look at (companion indication, anomaly, Gaia eclipsing binary).
export function hasGaiaReleaseFlag(candidate) {
  const comparison = gaiaReleaseComparison(candidate);
  return Boolean(comparison && (comparison.reviewRequired || comparison.companionIndicated || comparison.dr4PlanetCandidate || comparison.gaiaEclipsingBinary));
}

const MJUP_PER_MSUN = 1047.57;

// Readable Gaia findings of one star (shared by the candidate properties and the survey table).
export function gaiaFindings(comparison, dr4 = {}) {
  const flags = [];
  if (comparison.gaiaEclipsingBinary) {
    const match = comparison.eclipsingBinaryPeriodMatch;
    flags.push(match
      ? tr(`Gaia: bedeckender Doppelstern (P ${match.period_days.toFixed(3)} d passt zum Transit)`, `Gaia: eclipsing binary (P ${match.period_days.toFixed(3)} d matches the transit)`, `Gaia : binaire à éclipses (P ${match.period_days.toFixed(3)} j correspond au transit)`)
      : tr("Gaia: bedeckender Doppelstern", "Gaia: eclipsing binary", "Gaia : binaire à éclipses"));
  }
  if (comparison.companionOrbitPeriodMatch) {
    const p = Number(comparison.companionOrbitPeriodMatch.period_days).toFixed(3);
    flags.push(tr(`Gaia-Begleiterbahn P ${p} d passt zum Transit: wahrscheinlich Doppelstern`, `Gaia companion orbit P ${p} d matches the transit: probably a binary star`, `orbite de compagnon Gaia P ${p} j correspond au transit : probablement une binaire`));
  }
  if (comparison.gaiaTransitPeriodMatch) {
    const p = comparison.gaiaTransitPeriodMatch.period_days.toFixed(3);
    flags.push(tr(`Gaia sieht den Transit (P ${p} d)`, `Gaia sees the transit (P ${p} d)`, `Gaia voit le transit (P ${p} j)`));
  } else if (comparison.gaiaTransitDetected) {
    flags.push(tr("Gaia-Transit mit anderer Periode", "Gaia transit with another period", "transit Gaia d’une autre période"));
  }
  if (comparison.dr4PlanetCandidate) {
    const id = (dr4.planetCandidates || []).map((p) => p.candidate_id).filter(Boolean).join(", ");
    const period = (dr4.solutionPeriodsDays || []).find((p) => Number.isFinite(Number(p)));
    const mass = Number(dr4.companionMassMaxSolar);
    const details = [
      period ? tr(`Bahn ≈ ${Math.round(period)} d`, `orbit ≈ ${Math.round(period)} d`, `orbite ≈ ${Math.round(period)} j`) : "",
      Number.isFinite(mass) && mass > 0 ? tr(`Begleiter ≤ ${(mass * MJUP_PER_MSUN).toFixed(1).replace(".", ",")} Jupitermassen`, `companion ≤ ${(mass * MJUP_PER_MSUN).toFixed(1)} Jupiter masses`, `compagnon ≤ ${(mass * MJUP_PER_MSUN).toFixed(1).replace(".", ",")} masses de Jupiter`) : ""
    ].filter(Boolean).join(", ");
    flags.push(tr("Gaia-DR4-Exoplanetenkandidat", "Gaia DR4 exoplanet candidate", "candidat exoplanète Gaia DR4") + (id ? ` ${id}` : "") + (details ? ` (${details})` : ""));
  }
  if ((dr4.solutionTables || []).includes("nss_resolved_pair")) {
    flags.push(tr("Gaia trennt einen nahen Nachbarstern: Transitquelle prüfen", "Gaia resolves a close neighbour star: check the transit source", "Gaia sépare une étoile voisine proche : vérifier la source du transit"));
  }
  if (dr4.epoch?.status === "ORBIT_SIGNAL_REVIEW") {
    const p = Math.round(dr4.epoch.best_period_days);
    // A best period at the length of the measurement series is a long-term trend (acceleration), not a resolved orbit.
    if (dr4.epoch.time_span_days && dr4.epoch.best_period_days >= 0.9 * dr4.epoch.time_span_days) {
      flags.push(tr("Epochen-Astrometrie: Langzeittrend, Bahn nicht aufgelöst", "Epoch astrometry: long-term trend, orbit not resolved", "Astrométrie par époque : tendance à long terme, orbite non résolue"));
    } else {
      flags.push(tr(`Epochen-Astrometrie: Bahnsignal P ≈ ${p} d`, `Epoch astrometry: orbit signal P ≈ ${p} d`, `Astrométrie par époque : signal orbital P ≈ ${p} j`));
    }
  }
  return flags;
}

// DR4 alone, for stars without a published DR3 review (survey detections).
export function gaiaDr4Text(dr4, comparison) {
  if (!dr4?.status) return "";
  const label = pick(RELEASE_STATUS[dr4.status], dr4.status);
  return [`Gaia DR4: ${label}`, ...gaiaFindings(comparison || {}, dr4)].join(" · ");
}

export function gaiaReleaseView(candidate) {
  const comparison = gaiaReleaseComparison(candidate);
  if (!comparison) return null;
  const dr4 = candidate?.gaiaDr4 || {};
  const flags = gaiaFindings(comparison, dr4);
  const ruwe = Number.isFinite(Number(dr4.ruwe)) && dr4.ruwe !== null ? ` · RUWE ${Number(dr4.ruwe).toFixed(2)}` : "";
  const label = pick(COMPARISON[comparison.status], comparison.status);
  const review = comparison.reviewRequired || comparison.gaiaEclipsingBinary;
  return {
    status: comparison.status,
    label,
    dr3Label: pick(RELEASE_STATUS[comparison.dr3Status], comparison.dr3Status),
    dr4Label: pick(RELEASE_STATUS[comparison.dr4Status], comparison.dr4Status) + ruwe,
    flags,
    review,
    className: review ? "gaia-review" : comparison.status === "CONSISTENT_NO_COMPANION_INDICATOR" ? "gaia-clean" : "gaia-info",
    title: [label, ...flags, tr("Keine Evidenzpunkte", "No evidence points", "Aucun point de preuve")].join(" · ")
  };
}
