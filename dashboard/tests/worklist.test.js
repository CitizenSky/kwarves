import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { topWorklist, worklistEntry, worklistRank } from '../src/logic/worklist.js';
import { candidateMatchesColorFilter } from '../src/logic/candidateFilters.js';

const today = new Date('2026-12-02');

describe('top 20 worklist', () => {
  it('excludes false positives and closed investigations', () => {
    expect(worklistEntry({ tic: 1, matrixStatus: 'FP', evidenceScore: 90 }, today)).toBeNull();
    expect(worklistEntry({ tic: 2, investigationStatus: 'COMPLETED_CONFIRMED', evidenceScore: 100 }, today)).toBeNull();
    expect(worklistEntry({ tic: 3, catalogueStatus: 'CATALOGUE_FALSE_POSITIVE', evidenceScore: 70 }, today)).toBeNull();
  });

  it('rewards signal, Earth similarity and data that arrive soon; penalises binary hints', () => {
    const base = { tic: 4, evidenceScore: 50, distance: 250 };
    const plain = worklistEntry(base, today).score;
    expect(worklistEntry({ ...base, recheckStatus: 'WAITING_DATA', estimatedDataAvailable: '2026-12-17' }, today).score).toBeGreaterThan(plain);
    const earth = worklistEntry({ ...base, earthSimilarityStatus: 'EARTH_LIKE_CONSERVATIVE', earthSimilarity: { esi: 0.9 }, hz: 'KONSERVATIVE_HZ' }, today);
    expect(earth.score).toBeGreaterThan(plain + 20);
    expect(earth.reasons.some((text) => /erdähnlich/.test(text))).toBe(true);
    const binary = worklistEntry({ ...base, gaiaReleaseComparison: { companionIndicated: true } }, today);
    expect(binary.score).toBeLessThan(plain);
    expect(binary.warnings[0]).toMatch(/Begleiter/);
  });

  it('gives no single-transit bonus for an event whose duration contradicts the period', () => {
    const base = { tic: 5, evidenceScore: 30, singleTransitSearchStatus: 'SINGLE_TRANSIT' };
    const clean = worklistEntry({ ...base, singleTransitSearch: { flags: [] } }, today).score;
    const flagged = worklistEntry({ ...base, singleTransitSearch: { flags: ['DURATION_INCONSISTENT_WITH_GAPS'] } }, today).score;
    expect(clean - flagged).toBe(8);
  });

  it('ranks the published candidates and feeds the top filter', () => {
    const { candidates } = JSON.parse(readFileSync(new URL('../candidates-summary.json', import.meta.url), 'utf8'));
    const list = topWorklist(candidates, 20, today);
    expect(list).toHaveLength(20);
    expect(list.map((e) => e.rank)).toEqual([...Array(20).keys()].map((i) => i + 1));
    list.forEach((entry, i) => i && expect(entry.score).toBeLessThanOrEqual(list[i - 1].score));
    expect(list.every((e) => e.candidate.matrixStatus !== 'FP')).toBe(true);
    expect(worklistRank(list[0].candidate).rank).toBe(1);
    expect(candidateMatchesColorFilter(list[0].candidate, 'top')).toBe(true);
  });
});
