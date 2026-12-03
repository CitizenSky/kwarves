import { afterEach, describe, expect, it } from 'vitest';
import { setLanguage } from '../src/i18n.js';
import { earthSimilarityView, hzBorderlineNote, hzDisplayLabel, isEarthLike, isHzPeriodUncertain } from '../src/logic/earthSimilarity.js';
import { candidateMatchesColorFilter } from '../src/logic/candidateFilters.js';

const earthLike = {
  tic: 1,
  hz: 'KONSERVATIVE_HZ',
  visibleTransits: 1,
  earthSimilarityStatus: 'EARTH_LIKE_CONSERVATIVE',
  earthSimilarity: { status: 'EARTH_LIKE_CONSERVATIVE', reason: 'ROCKY_IN_CONSERVATIVE_HZ', insolationEarth: 0.83, teqK: 242, esi: 0.86, periodConstrained: false, evidencePoints: 0 }
};

afterEach(() => setLanguage('de', false));

describe('earth similarity', () => {
  it('flags rocky HZ candidates and feeds the earth filter', () => {
    expect(isEarthLike(earthLike)).toBe(true);
    expect(candidateMatchesColorFilter(earthLike, 'earth')).toBe(true);
    const other = { ...earthLike, earthSimilarityStatus: 'NOT_EARTH_LIKE', earthSimilarity: { status: 'NOT_EARTH_LIKE' } };
    expect(candidateMatchesColorFilter(other, 'earth')).toBe(false);
  });

  it('formats insolation, temperature and ESI', () => {
    const view = earthSimilarityView(earthLike);
    expect(view.insolationText).toBe('0.83 S⊕');
    expect(view.teqText).toBe('242 K (-31 °C)');
    expect(view.esiText).toBe('0.86');
    expect(view.title).toMatch(/keine Evidenz/);
    expect(earthSimilarityView({})).toBeNull();
  });

  it('marks the HZ class as uncertain with fewer than two transits', () => {
    expect(isHzPeriodUncertain(earthLike)).toBe(true);
    expect(hzDisplayLabel(earthLike)).toBe('Konservative HZ · Periode unsicher');
    const twoTransits = { ...earthLike, earthSimilarity: { ...earthLike.earthSimilarity, periodConstrained: true } };
    expect(hzDisplayLabel(twoTransits)).toBe('Konservative HZ');
    expect(isHzPeriodUncertain({ hz: 'ZU_HEISS', visibleTransits: 0 })).toBe(false);
    expect(isHzPeriodUncertain({ hz: 'OPT_HZ_INNEN', visibleTransits: 3 })).toBe(false);
  });

  it('translates labels', () => {
    setLanguage('en', false);
    expect(hzDisplayLabel(earthLike)).toBe('Conservative HZ · period uncertain');
    expect(earthSimilarityView(earthLike).label).toBe('Earth-like (conservative HZ)');
  });

  it('labels HZ borderline cases and explains the possible zones', () => {
    const border = { hz: 'ZU_HEISS', visibleTransits: 4, earthSimilarity: { periodConstrained: true, hzBorderline: true, hzPossible: true, hzZoneRange: ['ZU_HEISS', 'OPT_HZ_INNEN'], hzBorderlineTolerance: 0.15 } };
    expect(hzDisplayLabel(border)).toContain('HZ-Grenzfall');
    expect(hzBorderlineNote(border)).toContain('±15 %');
    expect(hzBorderlineNote({ hz: 'ZU_HEISS' })).toBe('');
  });
});
