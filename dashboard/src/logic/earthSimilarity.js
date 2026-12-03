import { tr } from '../i18n.js';
import { isHabitableZoneCandidate, isHzBorderline } from './habitableZone.js';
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
  const range = candidate.earthSimilarity.hzZoneRange || [];
  const tolerance = Math.round((Number(candidate.earthSimilarity.hzBorderlineTolerance) || 0.15) * 100);
  const zones = range.map((zone) => statusText(zone)).join(tr(" bis ", " to ", " à "));
  return tr(
    `HZ-Grenzfall: Die Einstrahlung liegt innerhalb von ±${tolerance} % einer HZ-Grenze. Mit den Unsicherheiten von Teff und Sternradius ist ${zones} möglich.`,
    `HZ borderline: the insolation lies within ±${tolerance} % of an HZ edge. Given the Teff and stellar-radius uncertainties, ${zones} is possible.`,
    `Cas limite ZH : l’insolation est à ±${tolerance} % d’une limite de la ZH. Avec les incertitudes sur Teff et le rayon stellaire, ${zones} est possible.`
  );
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
