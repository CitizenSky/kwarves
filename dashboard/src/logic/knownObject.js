// Known-object status with the catalogue cross-match taking precedence.
// The matrix field knownObjectStatus came from a free-text search and reported NO_KNOWN_MATCH for
// confirmed planets and known planet hosts. The catalogue match (TOI/NASA by TIC and ephemeris) is
// authoritative, so it overrides the text result here.
const CATALOGUE_TO_KNOWN = {
  CONFIRMED_PLANET: "KNOWN_PLANET",
  HOST_ONLY: "KNOWN_MATCH_REVIEW",
  CATALOGUE_FALSE_POSITIVE: "KNOWN_FP_OR_EB"
};

export function knownObjectStatusOf(candidate) {
  const raw = String(candidate?.knownObjectStatus || candidate?.known_object_status || "").trim().toUpperCase();
  const fromCatalogue = CATALOGUE_TO_KNOWN[String(candidate?.catalogueStatus || "").toUpperCase()];
  if (raw === "KNOWN_FP_OR_EB") return raw;
  return fromCatalogue || raw;
}
