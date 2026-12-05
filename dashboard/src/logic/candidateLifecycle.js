export function isCompletedPlanet(candidate) {
  return candidate?.investigationStatus === 'COMPLETED_CONFIRMED' && candidate?.catalogueStatus === 'CONFIRMED_PLANET';
}
// A signal shown to be a false positive (manual check or catalogue) is archived at 0 evidence points.
export function isArchivedFalsePositive(candidate) {
  return candidate?.investigationStatus === 'COMPLETED_FALSE_POSITIVE';
}
export function isArchived(candidate) {
  return isCompletedPlanet(candidate) || isArchivedFalsePositive(candidate);
}
export function activeResearchCandidates(candidates = []) {
  return candidates.filter((candidate) => !isArchived(candidate));
}
export function archivedFalsePositives(candidates, term = '') {
  return candidates.filter(isArchivedFalsePositive).filter((c) => `${c.tic}`.includes(term.trim()));
}

export function completedPlanets(candidates, term = '') {
  return candidates.filter(isCompletedPlanet).filter((c) => `${c.tic} ${(c.cataloguePlanetNames || []).join(' ')}`.toLowerCase().includes(term.toLowerCase()));
}
