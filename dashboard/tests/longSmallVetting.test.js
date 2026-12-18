import { describe, it, expect } from 'vitest';
import { evaluateChecks, isLongAndSmall, scoreChecks } from '../src/logic/longSmallVetting.js';

const base = { tic: 1, signalPeriodDays: 120, singleTransitSearch: { planetRadiusEarth: 1.2, flags: [] }, knownObjectStatus: 'NO_KNOWN_MATCH', tmag: 9.5 };
const detail = (metrics = {}, extra = {}) => ({ analysisIntegration: { sources: { native_v3: { metrics } } }, ...extra });

describe('long & small vetting (Venner et al. 2026)', () => {
  it('selects long-period small candidates only', () => {
    expect(isLongAndSmall(base)).toBe(true);
    expect(isLongAndSmall({ ...base, signalPeriodDays: 10 })).toBe(false);
    expect(isLongAndSmall({ ...base, signalPeriodDays: 10, singleTransitSearchStatus: 'SINGLE_TRANSIT' })).toBe(true);
    expect(isLongAndSmall({ ...base, singleTransitSearch: { planetRadiusEarth: 3 } })).toBe(false);
  });
  it('treats missing data as open, not as a failure', () => {
    const checks = evaluateChecks({ tic: 2 }, {});
    expect(Object.values(checks).every((state) => state === 'open')).toBe(true);
    expect(scoreChecks(checks)).toMatchObject({ points: 0, hardFails: [], tier: 'D' });
  });
  it('excludes an on-target binary with stable archive radial velocities', () => {
    const candidate = { ...base, daceRv: { rv: { HARPS: { rvCount: 20, rvScatterMs: 3.5 } } } };
    expect(evaluateChecks(candidate, detail()).rv).toBe('ok');
    const binary = { ...base, daceRv: { rv: { HARPS: { rvCount: 20, rvScatterMs: 5000 } } } };
    expect(evaluateChecks(binary, detail()).rv).toBe('fail');
  });
  it('sends a hard failure to tier D whatever the points', () => {
    const candidate = { ...base, gaiaReleaseComparison: { companionIndicated: true }, daceRv: { rv: { HARPS: { rvCount: 20, rvScatterMs: 3 } } } };
    const result = scoreChecks(evaluateChecks(candidate, detail({ secondary_status: 'NO_SIGNIFICANT_DIP' }, { transitShape: 'U_SHAPE', dataGapRisk: 'LOW' })));
    expect(result.hardFails).toEqual(['gaia']);
    expect(result.tier).toBe('D');
  });
  it('reaches a high tier when other methods exclude the scenarios', () => {
    const candidate = { ...base, transitEvidenceStatus: 'SUPPORTS', gaiaReleaseComparison: { dr4Status: 'NO_STRONG_CATALOGUE_INDICATOR' }, daceRv: { rv: { HARPS: { rvCount: 20, rvScatterMs: 3 } } } };
    const result = scoreChecks(evaluateChecks(candidate, detail({ secondary_status: 'NO_SIGNIFICANT_DIP', depth_status: 'CONSISTENT_WITH_ERRORS' }, { dataGapRisk: 'LOW' })));
    expect(result.hardFails).toEqual([]);
    expect(result.tier).toBe('S');
  });
});
