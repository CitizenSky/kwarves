// One HZ definition project-wide: conservative HZ plus both optimistic edges (Kopparapu 2014,
// Recent Venus .. Early Mars). Same set as HZ_CLASSES in main/masterscript_v2.py.
export const HABITABLE_ZONE_CLASSES = new Set(["KONSERVATIVE_HZ", "OPT_HZ_INNEN", "OPT_HZ_AUSSEN"]);

export function normalizeHabitableZone(value) {
  return String(value ?? "").trim().toUpperCase();
}

export function isHabitableZoneClass(value) {
  return HABITABLE_ZONE_CLASSES.has(normalizeHabitableZone(value));
}

// HZ borderline case: the insolation lies within +-15 % of an HZ edge (main/habitable_zone.py), so the
// class depends on uncertain stellar parameters. It is shown as a note only: a star classed ZU_HEISS or
// ZU_KALT is never an HZ candidate, whatever the borderline range says.
export function isHzBorderline(candidate) {
  return candidate?.earthSimilarity?.hzBorderline === true;
}

export function isHzBorderlinePossible(candidate) {
  return candidate?.earthSimilarity?.hzPossible === true;
}

// HZ filter, tile, focus and violet HZ marking: only the classes KONSERVATIVE_HZ, OPT_HZ_INNEN, OPT_HZ_AUSSEN.
export function isHabitableZoneCandidate(candidate) {
  return isHabitableZoneClass(candidate?.hz ?? candidate?.hzMarkierung ?? candidate?.hz_markierung);
}

