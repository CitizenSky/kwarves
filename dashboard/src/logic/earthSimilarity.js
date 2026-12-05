import { tr } from '../i18n.js';
import { hzClassRange, hzParameterFlags, isHabitableZoneCandidate, isHzBorderline } from './habitableZone.js';
import { statusText } from './statusLabels.js';

// Earth similarity = how Earth-like the planet would be if the transit is real.
// Display and ranking aid only; it never adds evidence for the planet.

const STATUS_LABELS = {
  EARTH_LIKE_CONSERVATIVE: ["Erdähnlich (konservative HZ)", "Earth-like (conservative HZ)", "Analogue terrestre (ZH conservatrice)"],
  EARTH_LIKE_OPTIMISTIC: ["Erdähnlich (optimistische HZ)", "Earth-like (optimistic HZ)", "Analogue terrestre (ZH optimiste)"],
  NOT_EARTH_LIKE: ["Nicht erdähnlich", "Not Earth-like", "Pas analogue à la Terre"],
  UNKNOWN: ["Erdähnlichkeit unbekannt", "Earth similarity unknown", "Similarité terrestre inconnue"],
  NOT_APPLICABLE: ["Entfällt (False Positive)", "Not applicable (false positive)", "Sans objet (faux positif)"]
};

const REASONS = {
  ROCKY_IN_CONSERVATIVE_HZ: ["Gesteinsgröße (0,8–1,6 R⊕) in der konservativen HZ", "Rocky size (0.8–1.6 R⊕) in the conservative HZ", "Taille rocheuse (0,8–1,6 R⊕) dans la ZH conservatrice"],
  ROCKY_IN_OPTIMISTIC_HZ: ["Gesteinsgröße (0,8–1,6 R⊕) in der optimistischen HZ", "Rocky size (0.8–1.6 R⊕) in the optimistic HZ", "Taille rocheuse (0,8–1,6 R⊕) dans la ZH optimiste"],
  TOO_LARGE: ["Größer als 1,6 R⊕, vermutlich Gashülle", "Larger than 1.6 R⊕, probably a gas envelope", "Plus grand que 1,6 R⊕, probablement une enveloppe gazeuse"],
  TOO_SMALL: ["Kleiner als 0,8 R⊕", "Smaller than 0.8 R⊕", "Plus petit que 0,8 R⊕"],
  TOO_HOT: ["Einstrahlung zu hoch (innerhalb der HZ)", "Insolation too high (inside the HZ)", "Insolation trop élevée (en deçà de la ZH)"],
  TOO_COLD: ["Einstrahlung zu niedrig (außerhalb der HZ)", "Insolation too low (beyond the HZ)", "Insolation trop faible (au-delà de la ZH)"],
  NO_PERIOD: ["Periode unbekannt", "Period unknown", "Période inconnue"],
  NO_STELLAR_PARAMETERS: ["Teff oder Sternradius fehlt", "Teff or stellar radius missing", "Teff ou rayon stellaire manquant"],
  NO_STELLAR_MASS: ["Sternmasse unbekannt", "Stellar mass unknown", "Masse stellaire inconnue"],
  NO_PLANET_RADIUS: ["Kein Planetenradius bekannt", "No planet radius known", "Rayon planétaire inconnu"],
  FALSE_POSITIVE: ["Kein Planet", "Not a planet", "Pas une planète"]
};

const pick = (entry, fallback) => (entry ? tr(entry[0], entry[1], entry[2]) : fallback);
const finite = (value) => (value !== null && value !== undefined && Number.isFinite(Number(value)) ? Number(value) : null);

export function isEarthLike(candidate) {
  return /^EARTH_LIKE_/.test(candidate?.earthSimilarityStatus || candidate?.earthSimilarity?.status || "");
}

export function earthSimilarityIndex(candidate) {
  return finite(candidate?.earthSimilarity?.esi);
}

// A single transit does not fix the period, so the HZ class is only an estimate.
export function isHzPeriodUncertain(candidate) {
  if (!isHabitableZoneCandidate(candidate)) return false;
  const constrained = candidate?.earthSimilarity?.periodConstrained;
  if (typeof constrained === "boolean") return !constrained;
  return (Number(candidate?.visibleTransits) || 0) < 2;
}

export function hzDisplayLabel(candidate) {
  if (!candidate?.hz) return "-";
  const parts = [statusText(candidate.hz)];
  if (isHzBorderline(candidate)) parts.push(tr("HZ-Grenzfall", "HZ borderline", "cas limite ZH"));
  if (isHzPeriodUncertain(candidate)) parts.push(tr("Periode unsicher", "period uncertain", "période incertaine"));
  return parts.join(" · ");
}

export function hzBorderlineNote(candidate) {
  if (!isHzBorderline(candidate)) return "";
  const zones = (hzClassRange(candidate) || []).map((zone) => statusText(zone)).join(tr(" bis ", " to ", " à "));
  if (Array.isArray(candidate?.hzClassRange ?? candidate?.hzAssessment?.classRange)) {
    return tr(
      `HZ-Grenzfall: Mit den TIC-Unsicherheiten (1σ) von Teff, Sternradius und Sternmasse ist ${zones} möglich.`,
      `HZ borderline: given the TIC uncertainties (1σ) of Teff, stellar radius and stellar mass, ${zones} is possible.`,
      `Cas limite ZH : avec les incertitudes TIC (1σ) sur Teff, le rayon et la masse stellaires, ${zones} est possible.`
    );
  }
  const tolerance = Math.round((Number(candidate.earthSimilarity.hzBorderlineTolerance) || 0.15) * 100);
  return tr(
    `HZ-Grenzfall: Die Einstrahlung liegt innerhalb von ±${tolerance} % einer HZ-Grenze. Mit den Unsicherheiten von Teff und Sternradius ist ${zones} möglich.`,
    `HZ borderline: the insolation lies within ±${tolerance} % of an HZ edge. Given the Teff and stellar-radius uncertainties, ${zones} is possible.`,
    `Cas limite ZH : l’insolation est à ±${tolerance} % d’une limite de la ZH. Avec les incertitudes sur Teff et le rayon stellaire, ${zones} est possible.`
  );
}

const HZ_PARAMETER_FLAG_TEXT = {
  TEFF_FEHLT: ["Teff fehlt", "Teff missing", "Teff manquante"],
  RADIUS_FEHLT: ["Sternradius fehlt", "stellar radius missing", "rayon stellaire manquant"],
  PERIODE_FEHLT: ["Periode fehlt", "period missing", "période manquante"],
  MASSE_GESCHAETZT: ["Sternmasse geschätzt (keine TIC-Masse)", "stellar mass estimated (no TIC mass)", "masse stellaire estimée (pas de masse TIC)"],
  STERNFEHLER_UNBEKANNT: ["Unsicherheiten der Sternparameter unbekannt", "stellar parameter errors unknown", "incertitudes des paramètres stellaires inconnues"],
  TEFF_FEHLER_FEHLT: ["Teff-Fehler fehlt", "Teff error missing", "erreur sur Teff manquante"],
  RADIUS_FEHLER_FEHLT: ["Radiusfehler fehlt", "radius error missing", "erreur sur le rayon manquante"],
  MASSE_FEHLER_FEHLT: ["Massenfehler fehlt", "mass error missing", "erreur sur la masse manquante"],
  TEFF_UNSICHER: ["Teff unsicher (σ > 200 K)", "Teff uncertain (σ > 200 K)", "Teff incertaine (σ > 200 K)"],
  RADIUS_UNSICHER: ["Sternradius unsicher (σ > 15 %)", "stellar radius uncertain (σ > 15 %)", "rayon stellaire incertain (σ > 15 %)"],
  MASSE_UNSICHER: ["Sternmasse unsicher (σ > 20 %)", "stellar mass uncertain (σ > 20 %)", "masse stellaire incertaine (σ > 20 %)"],
  TEFF_AUSSERHALB_KOPPARAPU: ["Teff außerhalb 2600–7200 K (Kopparapu extrapoliert)", "Teff outside 2600–7200 K (Kopparapu extrapolated)", "Teff hors 2600–7200 K (Kopparapu extrapolé)"],
  KEIN_HAUPTREIHENSTERN: ["kein Hauptreihenstern laut TIC", "not a dwarf according to the TIC", "pas une naine selon le TIC"],
};

// Explicit note for missing or uncertain stellar parameters behind the HZ class ("" when all are reliable).
export function hzParameterNote(candidate) {
  const flags = hzParameterFlags(candidate);
  if (!flags.length) return "";
  const missing = (candidate?.hzParameterStatus ?? candidate?.hzAssessment?.parameterStatus) === "FEHLEND";
  const items = flags.map((flag) => (HZ_PARAMETER_FLAG_TEXT[flag] ? tr(...HZ_PARAMETER_FLAG_TEXT[flag]) : flag)).join(", ");
  return missing
    ? tr(`Sternparameter fehlen: ${items}. HZ-Einstufung nur eingeschränkt belastbar.`, `Stellar parameters missing: ${items}. HZ class only partly reliable.`, `Paramètres stellaires manquants : ${items}. Classe ZH peu fiable.`)
    : tr(`Sternparameter unsicher: ${items}.`, `Stellar parameters uncertain: ${items}.`, `Paramètres stellaires incertains : ${items}.`);
}

// Kopparapu details of the candidate: orbital distance, insolation and HZ edges from its own star.
export function hzAssessmentLine(candidate) {
  const a = candidate?.hzAssessment;
  if (!a || !Number.isFinite(Number(a.semiMajorAxisAu))) return "";
  const f = (v, d) => Number(v).toFixed(d);
  return tr(
    `Umlaufdistanz ${f(a.semiMajorAxisAu, 3)} AU, Einstrahlung ${f(a.insolationEarth, 2)} S⊕ (±${Math.round(a.insolationSigmaRel * 100)} %), L = ${f(a.luminositySun, 3)} L☉, M = ${f(a.massSun, 2)} M☉. Konservative HZ ${f(a.consInnerAu, 3)}–${f(a.consOuterAu, 3)} AU (${f(a.consInnerDays, 0)}–${f(a.consOuterDays, 0)} d), optimistisch ab ${f(a.optInnerAu, 3)} AU (${f(a.optInnerDays, 0)} d).`,
    `Orbital distance ${f(a.semiMajorAxisAu, 3)} AU, insolation ${f(a.insolationEarth, 2)} S⊕ (±${Math.round(a.insolationSigmaRel * 100)} %), L = ${f(a.luminositySun, 3)} L☉, M = ${f(a.massSun, 2)} M☉. Conservative HZ ${f(a.consInnerAu, 3)}–${f(a.consOuterAu, 3)} AU (${f(a.consInnerDays, 0)}–${f(a.consOuterDays, 0)} d), optimistic from ${f(a.optInnerAu, 3)} AU (${f(a.optInnerDays, 0)} d).`,
    `Distance orbitale ${f(a.semiMajorAxisAu, 3)} UA, insolation ${f(a.insolationEarth, 2)} S⊕ (±${Math.round(a.insolationSigmaRel * 100)} %), L = ${f(a.luminositySun, 3)} L☉, M = ${f(a.massSun, 2)} M☉. ZH conservatrice ${f(a.consInnerAu, 3)}–${f(a.consOuterAu, 3)} UA (${f(a.consInnerDays, 0)}–${f(a.consOuterDays, 0)} j), optimiste dès ${f(a.optInnerAu, 3)} UA (${f(a.optInnerDays, 0)} j).`
  );
}

export function hzPriorityNote(candidate) {
  const p = candidate?.hzPriority;
  if (!p || !isHabitableZoneCandidate(candidate)) return "";
  const k = p.lateK ? tr("später K-Zwerg", "late K dwarf", "naine K tardive") : tr("kein später K-Zwerg", "not a late K dwarf", "pas une naine K tardive");
  return tr(`HZ-Priorität ${p.score}/100: ${k}, ${p.sectors} TESS-Sektoren (≈ ${p.expectedTransits} erwartete Transits).`,
    `HZ priority ${p.score}/100: ${k}, ${p.sectors} TESS sectors (≈ ${p.expectedTransits} expected transits).`,
    `Priorité ZH ${p.score}/100 : ${k}, ${p.sectors} secteurs TESS (≈ ${p.expectedTransits} transits attendus).`);
}

export function hzUncertaintyNote() {
  return tr(
    "Weniger als 2 Transits: Die Periode ist geschätzt, deshalb ist auch die HZ-Einstufung unsicher.",
    "Fewer than 2 transits: the period is estimated, so the HZ class is uncertain too.",
    "Moins de 2 transits : la période est estimée, la classe ZH est donc aussi incertaine."
  );
}

export function earthSimilarityView(candidate) {
  const record = candidate?.earthSimilarity;
  const status = candidate?.earthSimilarityStatus || record?.status;
  if (!status) return null;
  const s = finite(record?.insolationEarth);
  const teq = finite(record?.teqK);
  const esi = finite(record?.esi);
  const label = pick(STATUS_LABELS[status], status);
  const reason = pick(REASONS[record?.reason], record?.reason || "");
  const caveat = tr("Annahme: das Signal ist ein Planet; keine Evidenz", "Assumes the signal is a planet; not evidence", "Suppose que le signal est une planète ; pas une preuve");
  return {
    status,
    label,
    reason,
    insolation: s,
    teq,
    esi,
    insolationText: s !== null ? `${s.toFixed(2)} S⊕` : "-",
    teqText: teq !== null ? `${Math.round(teq)} K (${Math.round(teq - 273.15)} °C)` : "-",
    esiText: esi !== null ? esi.toFixed(2) : "-",
    className: `earth-${status.toLowerCase().replace(/_/g, "-")}`,
    title: [label, reason, esi !== null ? `ESI ${esi.toFixed(2)}` : "", caveat].filter(Boolean).join(" · ")
  };
}
