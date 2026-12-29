import { describe, expect, it } from 'vitest';
import { fullCheckTree } from '../src/logic/fullCheckTree.js';

const decision = { check_tree: [{ name: 'Odd/Even', status: 'passed', reason: 'gleich' }, { name: 'Secondary Eclipse', status: 'not_run' }] };

describe('full check tree of the candidate card', () => {
  it('lists every group with the light-curve checks first', () => {
    const groups = fullCheckTree({ tic: 1, hz: 'KONSERVATIVE_HZ' }, decision);
    expect(groups.map((g) => g.id)).toEqual(['lightcurve', 'validations', 'catalogue', 'gaia', 'hz', 'context']);
    expect(groups[0].items.map((i) => i.status)).toEqual(['passed', 'not_run']);
  });

  it('never shows a missing result as passed', () => {
    const groups = fullCheckTree({ tic: 1 }, { check_tree: [] });
    const all = groups.flatMap((g) => g.items);
    const validations = groups.find((g) => g.id === 'validations').items;
    expect(validations.every((i) => i.status === 'not_run')).toBe(true);
    expect(all.filter((i) => i.status === 'passed')).toEqual([]);
  });

  it('maps validation results and marks the morphology gap', () => {
    const candidate = { tic: 2, candidateAssessment: { validations: {
      sector_repeatability: { status: 'PASS', points: 10, maximum: 10 },
      source_localization: { status: 'SHIFT', points: 0, maximum: 10, reason: 'CENTROID_SHIFT' },
      activity_systematics: { status: 'NOT_VALIDATED', points: 0, maximum: 10 },
      morphology: { status: 'NOT_VALIDATED', points: 0, maximum: 10 } } } };
    const items = fullCheckTree(candidate, decision).find((g) => g.id === 'validations').items;
    expect(items.map((i) => i.status)).toEqual(['passed', 'warning', 'not_run', 'not_run']);
    expect(items[0].value).toBe('10 / 10');
    expect(items[3].note).toContain('noch nicht gemessen');
  });

  it('shows the HZ chain only for HZ candidates and a manual false positive as failed', () => {
    expect(fullCheckTree({ tic: 3, hz: 'ZU_HEISS' }, decision).some((g) => g.id === 'hz')).toBe(false);
    const fp = fullCheckTree({ tic: 4, manualVerdict: { verdict: 'FALSE_POSITIVE', textDe: 'kein Planet' } }, decision)
      .find((g) => g.id === 'catalogue').items.find((i) => i.source === 'manual_verdicts.json');
    expect(fp.status).toBe('failed');
  });
});
