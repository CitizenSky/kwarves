import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import { hzParameterFlags, hzPriorityScore, isHabitableZoneCandidate, isHabitableZoneClass, isHzBorderline } from '../src/logic/habitableZone.js';

const dashboardRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

describe('habitable zone decision helper', () => {
  it('accepts only the conservative HZ and the optimistic inner edge', () => {
    expect(isHabitableZoneClass('KONSERVATIVE_HZ')).toBe(true);
    expect(isHabitableZoneClass('OPT_HZ_INNEN')).toBe(true);
    expect(isHabitableZoneClass('OPT_HZ_AUSSEN')).toBe(false);
    expect(isHabitableZoneClass('ZU_HEISS')).toBe(false);
    expect(isHabitableZoneClass(' konservative_hz ')).toBe(true);
  });

  it('never counts a hot star as HZ, even next to an HZ edge (borderline stays a note)', () => {
    const near = { hz: 'ZU_HEISS', earthSimilarity: { hzBorderline: true, hzPossible: true, hzZoneRange: ['ZU_HEISS', 'OPT_HZ_INNEN'], hzBorderlineTolerance: 0.15 } };
    expect(isHabitableZoneCandidate(near)).toBe(false);
    expect(isHabitableZoneCandidate({ hz: 'OPT_HZ_AUSSEN' })).toBe(false);
    expect(isHzBorderline(near)).toBe(true);
    expect(isHabitableZoneCandidate({ hz: 'ZU_HEISS', earthSimilarity: { hzBorderline: false, hzPossible: false } })).toBe(false);
    expect(isHzBorderline({ hz: 'OPT_HZ_INNEN' })).toBe(false);
  });

  it('uses the individual 1-sigma class range for the borderline note when present', () => {
    expect(isHzBorderline({ hz: 'OPT_HZ_INNEN', hzClassRange: ['OPT_HZ_INNEN', 'KONSERVATIVE_HZ'] })).toBe(true);
    expect(isHzBorderline({ hz: 'ZU_HEISS', hzClassRange: ['ZU_HEISS', 'ZU_HEISS'], earthSimilarity: { hzBorderline: true } })).toBe(false);
  });

  it('ranks late K dwarfs with high TESS coverage first, only inside the HZ filter', () => {
    expect(hzPriorityScore({ hz: 'KONSERVATIVE_HZ', hzPriority: { score: 88.5 } })).toBe(88.5);
    expect(hzPriorityScore({ hz: 'OPT_HZ_AUSSEN', hzPriority: { score: 100 } })).toBe(-1);
    expect(hzPriorityScore({ hz: 'ZU_HEISS' })).toBe(-1);
    expect(hzParameterFlags({ hzParameterFlags: ['HZ_KLASSE_UNSICHER', 'TEFF_UNSICHER'] })).toEqual(['TEFF_UNSICHER']);
  });

  it('excludes hot, unknown, empty, null, and missing HZ values', () => {
    expect(isHabitableZoneCandidate({ hz: 'ZU_HEISS' })).toBe(false);
    expect(isHabitableZoneCandidate({ hz: 'ZU_KALT' })).toBe(false);
    expect(isHabitableZoneCandidate({ hz: 'unknown' })).toBe(false);
    expect(isHabitableZoneCandidate({ hz: '' })).toBe(false);
    expect(isHabitableZoneCandidate({ hz: null })).toBe(false);
    expect(isHabitableZoneCandidate({})).toBe(false);
    expect(isHabitableZoneCandidate(null)).toBe(false);
  });

  it('keeps candidates-summary.json HZ candidates limited to valid classes', () => {
    const payload = JSON.parse(fs.readFileSync(path.join(dashboardRoot, 'candidates-summary.json'), 'utf8'));
    const hzCandidates = payload.candidates.filter(isHabitableZoneCandidate);

    expect(hzCandidates.map((candidate) => candidate.tic)).toEqual(
      payload.candidates.filter((candidate) => ['KONSERVATIVE_HZ', 'OPT_HZ_INNEN'].includes(candidate.hz)).map((candidate) => candidate.tic),
    );
    expect(hzCandidates.every((candidate) => isHabitableZoneClass(candidate.hz))).toBe(true);
    expect(payload.candidates.filter((candidate) => ['ZU_HEISS', 'ZU_KALT'].includes(candidate.hz) && isHabitableZoneCandidate(candidate))).toHaveLength(0);
  });

  it('keeps lazy candidate-details HZ candidates limited to valid classes', () => {
    const detailsDir = path.join(dashboardRoot, 'candidate-details');
    const candidates = fs.readdirSync(detailsDir)
      .filter((fileName) => fileName.endsWith('.json'))
      .map((fileName) => JSON.parse(fs.readFileSync(path.join(detailsDir, fileName), 'utf8')));
    const hzCandidates = candidates.filter(isHabitableZoneCandidate);

    const summary = JSON.parse(fs.readFileSync(path.join(dashboardRoot, 'candidates-summary.json'), 'utf8'));
    expect(candidates).toHaveLength(summary.candidates.length);
    expect(hzCandidates.map((candidate) => candidate.tic).sort((a, b) => a - b)).toEqual(
      summary.candidates.filter((candidate) => ['KONSERVATIVE_HZ', 'OPT_HZ_INNEN'].includes(candidate.hz))
        .map((candidate) => candidate.tic).sort((a, b) => a - b),
    );
    expect(hzCandidates.every((candidate) => isHabitableZoneClass(candidate.hz))).toBe(true);
    expect(candidates.filter((candidate) => ['ZU_HEISS', 'ZU_KALT'].includes(candidate.hz) && isHabitableZoneCandidate(candidate))).toHaveLength(0);
  });

  it('renders the matrix from the active filtered candidate set', () => {
    const source = fs.readFileSync(path.join(dashboardRoot, 'src/components/candidateList.js'), 'utf8');

    expect(source).toContain('let rows = filteredCandidates();');
    expect(source).not.toContain('let rows = publicMatrixCandidates();');
  });
});
