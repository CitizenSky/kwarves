import { tr, formatDate, formatSectorList } from '../i18n.js';

// "Next up" worklist: which candidates are most worth working on now.
// A ranking aid built only from published fields. It is not evidence and changes no score.
// Weights (max. about 100): signal 0-40, transit support 0-8, Earth similarity 0-20, HZ 0-6,
// TESS data now or soon 0-10, follow-up chances 0-19, proximity 0-5; penalties for binary or
// systematics hints. False positives and closed investigations are excluded.

export const WORKLIST_SIZE = 20;
const MAX_DISTANCE_LY = 500;

const num = (value) => (value !== null && value !== undefined && Number.isFinite(Number(value)) ? Number(value) : null);

function excluded(candidate) {
  return candidate?.investigationStatus === "COMPLETED_CONFIRMED"
    || candidate?.investigationStatus === "COMPLETED_FALSE_POSITIVE"
    || candidate?.matrixStatus === "FP"
    || candidate?.color === "red"
    || candidate?.catalogueStatus === "CATALOGUE_FALSE_POSITIVE";
}

function daysUntil(isoDate, today) {
  if (!isoDate) return null;
  const date = new Date(`${isoDate}T00:00:00Z`);
  return Number.isNaN(date.getTime()) ? null : Math.round((date - today) / 86400000);
}

export function worklistEntry(candidate, today = new Date()) {
  if (!candidate || excluded(candidate)) return null;
  const reasons = [];
  const warnings = [];
  let score = 0;
  const add = (points, text) => { if (points > 0) { score += points; if (text) reasons.push({ points, text }); } };
  const subtract = (points, text) => { score -= points; warnings.push(text); };

  const evidence = num(candidate.evidenceScore) ?? 0;
  add(0.4 * evidence, tr(`Gesamtbewertung ${Math.round(evidence)}/100`, `overall score ${Math.round(evidence)}/100`, `évaluation ${Math.round(evidence)}/100`));
  if (candidate.transitEvidenceStatus === "SUPPORTS") add(8, tr("Transit gestützt", "transit supported", "transit étayé"));
  else if (candidate.transitEvidenceStatus === "PARTIAL_SUPPORT") add(4, tr("Transit teilweise gestützt", "transit partly supported", "transit partiellement étayé"));

  const earth = candidate.earthSimilarity || {};
  const esi = num(earth.esi);
  const earthLike = /^EARTH_LIKE_/.test(candidate.earthSimilarityStatus || earth.status || "");
  if (esi !== null) add(earthLike ? 20 * esi : 6 * esi, earthLike ? tr(`erdähnlich, ESI ${esi.toFixed(2)}`, `Earth-like, ESI ${esi.toFixed(2)}`, `analogue terrestre, ESI ${esi.toFixed(2)}`) : null);
  if (candidate.hz === "KONSERVATIVE_HZ") add(6, tr("konservative HZ", "conservative HZ", "ZH conservatrice"));
  else if (candidate.hz === "OPT_HZ_INNEN" || candidate.hz === "OPT_HZ_AUSSEN") add(4, tr("optimistische HZ", "optimistic HZ", "ZH optimiste"));

  const status = candidate.recheckStatus;
  if (status === "WAITING_DATA") add(10, tr("neue TESS-Daten in Kürze", "new TESS data soon", "nouvelles données TESS bientôt"));
  else if (status === "LIVE_NOW") add(8, tr(`wird gerade beobachtet (S${candidate.currentSector})`, `being observed now (S${candidate.currentSector})`, `observé en ce moment (S${candidate.currentSector})`));
  else if (status === "FFI_DATA_AVAILABLE") add(6, tr("unausgewertete Vollbild-Daten (FFI)", "unanalysed full-frame data (FFI)", "images plein champ non analysées (FFI)"));
  else if (status === "UPCOMING") {
    const next = (candidate.plannedSectorDetails || []).find((row) => Number(row.sector) === Number(candidate.nextPlannedSector));
    const days = daysUntil(next?.start, today);
    if (days !== null && days <= 90) add(4, tr(`nächster Sektor in ${days} Tagen`, `next sector in ${days} days`, `prochain secteur dans ${days} jours`));
  }

  if ((candidate.rvFeasibilityStatus || candidate.rvFeasibility?.status) === "GREEN") add(6, tr("RV-Nachbeobachtung machbar", "RV follow-up feasible", "suivi VR faisable"));
  const plato = candidate.platoPic || {};
  if (plato.status === "OBSERVED_IN_LOPS2" && plato.earthDetectable) add(5, tr("im PLATO-Feld", "in the PLATO field", "dans le champ PLATO"));
  const single = candidate.singleTransitSearchStatus || candidate.singleTransitSearch?.status;
  const singleFlags = candidate.singleTransitSearch?.flags || [];
  const consistentEvent = !singleFlags.some((flag) => /DURATION_INCONSISTENT|NO_CONSISTENT_PERIOD|TOO_LARGE/.test(flag));
  if ((single === "SINGLE_TRANSIT" || single === "DUO_TRANSIT" || single === "MULTI_TRANSIT") && consistentEvent) add(8, tr("Einzel-/Doppeltransit gefunden", "single/duo transit found", "transit unique/double trouvé"));

  const distance = num(candidate.distance);
  if (distance !== null) add(5 * Math.max(0, 1 - distance / MAX_DISTANCE_LY), distance < 100 ? tr(`nah (${Math.round(distance)} Lj)`, `nearby (${Math.round(distance)} ly)`, `proche (${Math.round(distance)} al)`) : null);

  const ffi = candidate.ffiCheckVerdict || candidate.ffiCheck?.verdict;
  if (ffi === "CONFIRMS" || ffi === "CONFIRMS_SHIFTED") add(6, tr("Transit in FFI-Daten bestätigt", "transit confirmed in FFI data", "transit confirmé dans les FFI"));
  if (ffi === "CONTRADICTS") subtract(8, tr("FFI-Daten widersprechen dem Transit", "FFI data contradict the transit", "les FFI contredisent le transit"));

  const gaia = candidate.gaiaReleaseComparison;
  if (gaia?.companionIndicated) subtract(10, tr("Gaia: Begleiter-Hinweis", "Gaia: companion hint", "Gaia : indice de compagnon"));
  if (gaia?.gaiaEclipsingBinary) subtract(10, tr("Gaia: bedeckender Doppelstern", "Gaia: eclipsing binary", "Gaia : binaire à éclipses"));
  const hints = new Set((plato.reviewHints || []).map((hint) => hint.code));
  if (hints.has("PIC_ORBIT_BINARY")) subtract(6, tr("PIC: Doppelstern mit Bahn", "PIC: binary with orbit", "PIC : binaire avec orbite"));
  if (hints.has("PIC_WIDE_BINARY_DILUTION")) subtract(2, tr("PIC: weiter Doppelstern", "PIC: wide binary", "PIC : binaire large"));
  if (hints.has("PIC_GAIA_BLEND_OR_QUALITY")) subtract(2, tr("PIC: Nachbarquelle möglich", "PIC: possible neighbour source", "PIC : source voisine possible"));
  if (single === "SYSTEMATICS_ONLY") subtract(4, tr("Einzelevents nur Systematik", "single events only systematics", "événements isolés : systématiques"));

  reasons.sort((a, b) => b.points - a.points);
  return {
    tic: candidate.tic,
    score: Math.max(0, Math.round(score * 10) / 10),
    reasons: reasons.map((item) => item.text),
    warnings,
    nextStep: worklistNextStep(candidate, earthLike)
  };
}

export function worklistNextStep(candidate, earthLike = false) {
  switch (candidate.recheckStatus) {
    case "WAITING_DATA":
      return tr(`neue TESS-Daten ab ${formatDate(candidate.estimatedDataAvailable)} auswerten`, `analyse new TESS data from ${formatDate(candidate.estimatedDataAvailable)}`, `analyser les nouvelles données TESS dès le ${formatDate(candidate.estimatedDataAvailable)}`);
    case "LIVE_NOW":
      return tr(`Sektor ${candidate.currentSector} nach Veröffentlichung auswerten (ab ${formatDate(candidate.estimatedDataAvailable)})`, `analyse sector ${candidate.currentSector} once released (from ${formatDate(candidate.estimatedDataAvailable)})`, `analyser le secteur ${candidate.currentSector} après publication (dès le ${formatDate(candidate.estimatedDataAvailable)})`);
    case "FFI_DATA_AVAILABLE":
      return tr(`Vollbild-Lichtkurve aus ${formatSectorList(candidate.ffiOnlySectors || [])} auswerten`, `analyse the full-frame light curve from ${formatSectorList(candidate.ffiOnlySectors || [])}`, `analyser la courbe plein champ de ${formatSectorList(candidate.ffiOnlySectors || [])}`);
    default:
      break;
  }
  if (earthLike && (Number(candidate.visibleTransits) || 0) < 2) return tr("Periode mit weiteren Transits absichern", "confirm the period with more transits", "confirmer la période avec d’autres transits");
  if (candidate.matrixStatus === "SPC_ART") return tr("Systematik prüfen (SAP/PDCSAP, Nachbarsterne, Einzeltransits)", "check systematics (SAP/PDCSAP, neighbours, single transits)", "vérifier la systématique (SAP/PDCSAP, voisines, transits isolés)");
  if ((candidate.rvFeasibilityStatus || candidate.rvFeasibility?.status) === "GREEN") return tr("RV-Nachbeobachtung planen", "plan RV follow-up", "planifier le suivi VR");
  return tr("Transitform und Quellenzuordnung prüfen", "check transit shape and source attribution", "vérifier la forme du transit et l’attribution de la source");
}

let lastRanking = { key: null, entries: [], byTic: new Map() };

// Ranked worklist; cached per candidate array so filters, table and card agree.
export function topWorklist(candidates, size = WORKLIST_SIZE, today = new Date()) {
  const key = `${candidates?.length || 0}:${size}:${today.toISOString().slice(0, 10)}`;
  if (lastRanking.key === key && lastRanking.source === candidates) return lastRanking.entries;
  const entries = (candidates || [])
    .map((candidate) => ({ candidate, entry: worklistEntry(candidate, today) }))
    .filter((item) => item.entry)
    .sort((a, b) => b.entry.score - a.entry.score || (Number(a.candidate.distance) || 0) - (Number(b.candidate.distance) || 0))
    .slice(0, size)
    .map((item, index) => ({ ...item.entry, rank: index + 1, candidate: item.candidate }));
  lastRanking = { key, source: candidates, entries, byTic: new Map(entries.map((entry) => [Number(entry.tic), entry])) };
  return entries;
}

export function worklistRank(candidate) {
  return lastRanking.byTic.get(Number(candidate?.tic)) || null;
}
