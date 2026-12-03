// One HZ definition project-wide: conservative HZ plus both optimistic edges (Kopparapu 2014,
// Recent Venus .. Early Mars). Same set as HZ_CLASSES in main/masterscript_v2.py.
export const HABITABLE_ZONE_CLASSES = new Set(["KONSERVATIVE_HZ", "OPT_HZ_INNEN", "OPT_HZ_AUSSEN"]);

export function normalizeHabitableZone(value) {
  return String(value ?? "").trim().toUpperCase();
}

export function isHabitableZoneClass(value) {
  return HABITABLE_ZONE_CLASSES.has(normalizeHabitableZone(value));
}

export function isHabitableZoneCandidate(candidate) {
  return isHabitableZoneClass(candidate?.hz ?? candidate?.hzMarkierung ?? candidate?.hz_markierung);
}

