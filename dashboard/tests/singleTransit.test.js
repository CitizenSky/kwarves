import { afterEach, describe, expect, it } from 'vitest';
import { setLanguage } from '../src/i18n.js';
import { isSingleTransitDetection, periodRangeText, singleTransitView } from '../src/logic/singleTransit.js';
import { candidateMatchesColorFilter } from '../src/logic/candidateFilters.js';

const single = {
  tic: 1,
  singleTransitSearchStatus: 'SINGLE_TRANSIT',
  singleTransitSearch: { status: 'SINGLE_TRANSIT', periodLowDays: 39.52, periodHighDays: 1000, hzProbabilityOptimistic: 0.73, depthPpm: 430, durationHours: 3.1, snr: 12.3, flags: ['DURATION_INCONSISTENT_WITH_GAPS'], evidencePoints: 0 }
};

afterEach(() => setLanguage('de', false));

describe('single-transit search', () => {
  it('feeds the single filter only for detections', () => {
    expect(isSingleTransitDetection(single)).toBe(true);
    expect(candidateMatchesColorFilter(single, 'single')).toBe(true);
    expect(candidateMatchesColorFilter({ singleTransitSearchStatus: 'SYSTEMATICS_ONLY' }, 'single')).toBe(false);
  });

  it('formats period ranges', () => {
    expect(periodRangeText(single.singleTransitSearch)).toBe('P ≥ 39.5 d');
    expect(periodRangeText({ periodLowDays: 95.853, periodHighDays: 766.8 })).toBe('P 95.9–766.8 d');
    expect(periodRangeText({ periodLowDays: 95.853, periodHighDays: 95.853 })).toBe('P ≈ 95.85 d');
    expect(periodRangeText({})).toBe('-');
  });

  it('builds a translated view with caveat and flags', () => {
    const view = singleTransitView(single);
    expect(view.summary).toBe('Einzeltransit · P ≥ 39.5 d · HZ-Wahrscheinlichkeit 73 %');
    expect(view.title).toMatch(/keine Evidenz/);
    expect(view.title).toMatch(/streifend/);
    setLanguage('en', false);
    expect(singleTransitView(single).summary).toBe('Single transit · P ≥ 39.5 d · HZ probability 73%');
    expect(singleTransitView({})).toBeNull();
  });
});

describe('single-transit star warnings', () => {
  it('labels saturated and blended stars', () => {
    const view = singleTransitView({ singleTransitSearchStatus: 'SYSTEMATICS_ONLY', singleTransitSearch: { status: 'SYSTEMATICS_ONLY', flags: ['SATURATED_STAR', 'BLENDED_APERTURE'] } });
    expect(view.detection).toBe(false);
    expect(view.title).toMatch(/übersättigt/);
    expect(view.title).toMatch(/überlagert/);
  });
});

describe('legacy individual-transit field', () => {
  it('is not mistaken for the long-period search', () => {
    expect(singleTransitView({ singleTransitStatus: 'NOT_REPRODUCIBLE' })).toBeNull();
    expect(candidateMatchesColorFilter({ singleTransitStatus: 'STABLE' }, 'single')).toBe(false);
  });
});
