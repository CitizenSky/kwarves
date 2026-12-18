import { describe, it, expect } from 'vitest';
import { evaluateScenarios, isLongAndSmall, tierOf } from '../src/logic/longSmallVetting.js';

const base = { tic: 1, signalPeriodDays: 120, singleTransitSearch: { planetRadiusEarth: 1.2, flags: [] }, knownObjectStatus: 'NO_KNOWN_MATCH' };
const detail = ({ metrics = {}, gaia = {}, validations = {}, ...extra } = {}) => ({
  analysisIntegration: { sources: { native_v3: { metrics }, gaia_dr3: { metrics: gaia } } },
  candidateAssessment: { validations }, ...extra,
});
const stableRv = { daceRv: { rv: { HARPS: { rvCount: 20, rvScatterMs: 3.5 } } } };

describe('long & small vetting after Venner et al. 2026 (scenarios, no points)', () => {
  it('selects long-period small candidates only', () => {
    expect(isLongAndSmall(base)).toBe(true);
    expect(isLongAndSmall({ ...base, signalPeriodDays: 10 })).toBe(false);
    expect(isLongAndSmall({ ...base, signalPeriodDays: 10, singleTransitSearchStatus: 'SINGLE_TRANSIT' })).toBe(true);
    expect(isLongAndSmall({ ...base, singleTransitSearch: { planetRadiusEarth: 3 } })).toBe(false);
  });
  it('leaves every scenario open without data and never counts that against the planet', () => {
    const s = evaluateScenarios({ tic: 2 }, {});
    expect(Object.values(s).every((x) => x.state === 'open')).toBe(true);
    expect(tierOf(s)).toMatchObject({ tier: 'D', refuted: false, excluded: 0 });
  });
  it('excludes the on-target binary with stable radial velocities; clean astrometry alone is partial', () => {
    expect(evaluateScenarios({ ...base, ...stableRv }, detail()).onTargetBinary.state).toBe('excluded');
    expect(evaluateScenarios(base, detail({ gaia: { ruwe: 1.0, nss_rows: { nss_two_body_orbit: 0 } } })).onTargetBinary.state).toBe('partial');
  });
  it('refutes scenarios on a Gaia orbit, a secondary eclipse, a centroid shift or a data gap', () => {
    expect(evaluateScenarios(base, detail({ gaia: { ruwe: 1.0, nss_rows: { nss_two_body_orbit: 1 } } })).onTargetBinary.state).toBe('refuted');
    expect(evaluateScenarios(base, detail({ metrics: { secondary_status: 'SIGNIFICANT_DIP_REVIEW' } })).onTargetBinary.state).toBe('refuted');
    expect(evaluateScenarios(base, detail({ validations: { source_localization: { status: 'FAILED' } } })).backgroundBinary.state).toBe('refuted');
    const gap = evaluateScenarios({ ...base, singleTransitSearchStatus: 'SYSTEMATICS_ONLY' }, detail());
    expect(gap.systematics.state).toBe('refuted');
    expect(tierOf(gap).tier).toBe('D');
  });
  it('keeps the background binary open until imaging (Eq. 3) exists, so S needs every scenario excluded', () => {
    const d = detail({ gaia: { ruwe: 1.0 }, validations: { source_localization: { status: 'PASS' }, activity_systematics: { status: 'PASS' } }, transitShape: 'U_SHAPE', dataGapRisk: 'LOW' });
    const s = evaluateScenarios({ ...base, ...stableRv }, d);
    expect(s.backgroundBinary.state).toBe('partial');
    expect(s.onTargetBinary.state).toBe('excluded');
    expect(s.hierarchicalTriple.state).toBe('excluded');
    expect(s.systematics.state).toBe('excluded');
    expect(tierOf(s)).toMatchObject({ tier: 'A', excluded: 3, partial: 1 });
  });
});

describe('elevated RUWE', () => {
  it('is a doubt, not a refutation, as long as Gaia reports no orbit', () => {
    const s = evaluateScenarios(base, detail({ gaia: { ruwe: 2.1, nss_rows: { nss_two_body_orbit: 0 } } }));
    expect(s.onTargetBinary.state).toBe('open');
    expect(s.hierarchicalTriple.state).toBe('open');
  });
});

describe('events of the periodic signal near data gaps', () => {
  const withGaps = (covered, nearGap) => ({ ...base, singleTransitSearch: { ...base.singleTransitSearch, periodicEventGaps: { coveredEvents: covered, nearGapEvents: nearGap } } });
  it('refutes the systematics scenario when every event sits at a gap (TIC 407544108)', () => {
    expect(evaluateScenarios(withGaps(3, 3), detail({ dataGapRisk: 'LOW' })).systematics.state).toBe('refuted');
  });
  it('keeps half or more at gaps as a doubt and fewer as passed', () => {
    expect(evaluateScenarios(withGaps(4, 2), detail()).systematics.state).toBe('open');
    expect(evaluateScenarios(withGaps(67, 3), detail()).systematics.state).toBe('partial');
  });
});
