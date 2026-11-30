export function isCompletedPlanet(candidate) {
  return candidate?.investigationStatus === 'COMPLETED_CONFIRMED' && candidate?.catalogueStatus === 'CONFIRMED_PLANET';
}
export function activeResearchCandidates(candidates = []) {
  return candidates.filter((candidate) => !isCompletedPlanet(candidate));
}

export function completedPlanets(candidates, term = '') {
  return candidates.filter(isCompletedPlanet).filter((c) => `${c.tic} ${(c.cataloguePlanetNames || []).join(' ')}`.toLowerCase().includes(term.toLowerCase()));
}
