// One HZ definition project-wide (main/habitable_zone.py, Kopparapu 2014 with the individual Teff, stellar
// radius and TIC mass). HZ filter, tile, focus and violet marking: KONSERVATIVE_HZ and OPT_HZ_INNEN only.
// OPT_HZ_AUSSEN is harder to establish and reviewed separately; ZU_HEISS and ZU_KALT are never HZ.
export const HABITABLE_ZONE_CLASSES = new Set(["KONSERVATIVE_HZ", "OPT_HZ_INNEN"]);

export function normalizeHabitableZone(value) {
  return String(value ?? "").trim().toUpperCase();
}

export function isHabitableZoneClass(value) {
  return HABITABLE_ZONE_CLASSES.has(normalizeHabitableZone(value));
}

// HZ borderline case: within the 1-sigma TIC errors of Teff, radius and mass the class range spans more than
// one zone (hzClassRange from main/habitable_zone.py); older data: +-15 % insolation (earthSimilarity).
// A note only: a star classed ZU_HEISS or ZU_KALT is never an HZ candidate, whatever the range says.
export function hzClassRange(candidate) {
  const range = candidate?.hzClassRange ?? candidate?.hzAssessment?.classRange;
  if (Array.isArray(range) && range.length === 2) return range;
  return candidate?.earthSimilarity?.hzZoneRange || null;
}

export function isHzBorderline(candidate) {
  const range = candidate?.hzClassRange ?? candidate?.hzAssessment?.classRange;
  if (Array.isArray(range) && range.length === 2) return range[0] !== range[1];
  return candidate?.earthSimilarity?.hzBorderline === true;
}

export function isHabitableZoneCandidate(candidate) {
  return isHabitableZoneClass(candidate?.hz ?? candidate?.hzMarkierung ?? candidate?.hz_markierung);
}

// HZ priority (main/habitable_zone.py): late K dwarfs (K5V-K9V) and high TESS coverage first; -1 outside the HZ filter.
export function hzPriorityScore(candidate) {
  if (!isHabitableZoneCandidate(candidate)) return -1;
  const score = Number(candidate?.hzPriority?.score);
  return Number.isFinite(score) ? score : 0;
}

// Stellar parameter flags that make the HZ class less reliable (HZ_KLASSE_UNSICHER is the borderline note).
export function hzParameterFlags(candidate) {
  const flags = candidate?.hzParameterFlags ?? candidate?.hzAssessment?.parameterFlags ?? [];
  return flags.filter((flag) => flag !== "HZ_KLASSE_UNSICHER");
}
