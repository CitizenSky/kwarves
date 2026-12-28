import { describe, expect, it } from 'vitest';
import fs from 'node:fs';
import { archivedFalsePositives, isCompletedPlanet, activeResearchCandidates, completedPlanets } from '../src/logic/candidateLifecycle.js';
import { candidateMapColor, matrixColorClass } from '../src/logic/colorFor.js';
import { computeFinalDecision } from '../src/logic/finalDecision.js';
import { isVvtShortlistCandidate, isTtvMultiPlanetReviewCandidate } from '../src/logic/candidateFilters.js';

const summary=JSON.parse(fs.readFileSync(new URL('../candidates-summary.json',import.meta.url)));
describe('completed confirmed planet archive', () => {
 it('separates completed planets from active research while retaining all map objects', () => {
   const closed=completedPlanets(summary.candidates), active=activeResearchCandidates(summary.candidates), rejected=archivedFalsePositives(summary.candidates);
   expect(closed.length).toBeGreaterThan(0);
   expect(closed.length+rejected.length+active.length).toBe(summary.candidates.length);
   for (const c of rejected) { expect(c.evidenceScore).toBe(0); expect(c.researchEligible).toBe(false); expect(c.color).toBe('red'); }
   expect(active.every(c=>c.catalogueStatus!=='CONFIRMED_PLANET')).toBe(true);
   for (const c of closed) {
     expect(c.evidenceScore).toBe(100);expect(c.researchEligible).toBe(false);
     expect(matrixColorClass(c)).toBe('darkgreen');expect(candidateMapColor(c)).toBe('#4ade80');
     expect(computeFinalDecision(c).status).toBe('COMPLETED_CONFIRMED');
     expect(computeFinalDecision(c).blockers).toEqual([]);
     expect(isVvtShortlistCandidate(c)).toBe(false);expect(isTtvMultiPlanetReviewCandidate(c)).toBe(false);
     expect(c.mapSource).toBe('gaia_dr3');
   }
 });
 it('archives TOI-493 b with the primary publication reference', () => {
   const c=summary.candidates.find(c=>c.tic===19025965);
   expect(isCompletedPlanet(c)).toBe(true);expect(c.evidenceScore).toBe(100);
   const detail=JSON.parse(fs.readFileSync(new URL('../'+c.detailsPath,import.meta.url)));
   expect(detail.catalogueReference.validationReferences[0].arxiv).toBe('2611.20785v1');
 });
 it('does not close an open TOI or a different signal around a known host', () => {
   for (const catalogueStatus of ['TOI_CANDIDATE','HOST_ONLY','CATALOGUE_CONFLICT']) {
     const c={tic:123,catalogueStatus,investigationStatus:'ACTIVE'};
     expect(isCompletedPlanet(c)).toBe(false);expect(activeResearchCandidates([c])).toEqual([c]);
   }
 });
});
