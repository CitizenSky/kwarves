import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import { isHabitableZoneCandidate, isHabitableZoneClass, isHzBorderline } from '../src/logic/habitableZone.js';

const dashboardRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

describe('habitable zone decision helper', () => {
  it('accepts the conservative HZ and both optimistic edges', () => {
    expect(isHabitableZoneClass('KONSERVATIVE_HZ')).toBe(true);
    expect(isHabitableZoneClass('OPT_HZ_INNEN')).toBe(true);
    expect(isHabitableZoneClass('OPT_HZ_AUSSEN')).toBe(true);
    expect(isHabitableZoneClass(' konservative_hz ')).toBe(true);
  });

  it('keeps HZ borderline cases next to the HZ, but not hot stars far from it', () => {
    const near = { hz: 'ZU_HEISS', earthSimilarity: { hzBorderline: true, hzPossible: true, hzZoneRange: ['ZU_HEISS', 'OPT_HZ_INNEN'], hzBorderlineTolerance: 0.15 } };
    expect(isHabitableZoneCandidate(near)).toBe(true);
    expect(isHzBorderline(near)).toBe(true);
    expect(isHabitableZoneCandidate({ hz: 'ZU_HEISS', earthSimilarity: { hzBorderline: false, hzPossible: false } })).toBe(false);
    expect(isHzBorderline({ hz: 'OPT_HZ_INNEN' })).toBe(false);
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
      payload.candidates.filter((candidate) => (['KONSERVATIVE_HZ', 'OPT_HZ_INNEN', 'OPT_HZ_AUSSEN'].includes(candidate.hz) || candidate.earthSimilarity?.hzPossible === true)).map((candidate) => candidate.tic),
    );
    expect(hzCandidates.every((candidate) => isHabitableZoneClass(candidate.hz) || isHzBorderline(candidate))).toBe(true);
    expect(payload.candidates.filter((candidate) => candidate.hz === 'ZU_HEISS' && candidate.earthSimilarity?.hzPossible !== true && isHabitableZoneCandidate(candidate))).toHaveLength(0);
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
      summary.candidates.filter((candidate) => (['KONSERVATIVE_HZ', 'OPT_HZ_INNEN', 'OPT_HZ_AUSSEN'].includes(candidate.hz) || candidate.earthSimilarity?.hzPossible === true))
        .map((candidate) => candidate.tic).sort((a, b) => a - b),
    );
    expect(hzCandidates.every((candidate) => isHabitableZoneClass(candidate.hz) || isHzBorderline(candidate))).toBe(true);
    expect(candidates.filter((candidate) => candidate.hz === 'ZU_HEISS' && candidate.earthSimilarity?.hzPossible !== true && isHabitableZoneCandidate(candidate))).toHaveLength(0);
  });

  it('renders the matrix from the active filtered candidate set', () => {
    const source = fs.readFileSync(path.join(dashboardRoot, 'src/components/candidateList.js'), 'utf8');

    expect(source).toContain('let rows = filteredCandidates();');
    expect(source).not.toContain('let rows = publicMatrixCandidates();');
  });
});
