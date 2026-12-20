import { hzScenarios, hzMethodTier } from '../src/logic/hzMethodTier.js';

const gaiaClean = { analysisIntegration: { sources: { gaia_dr3: { metrics: { ruwe: 1.05 } }, native_v3: { metrics: { secondary_status: 'NO_SIGNIFICANT_DIP' } } } } };
const clean = { status: 'SAUBER', flags: [], notes: { centroid_sigma_max: 2.1 } };
const states = (s) => Object.fromEntries(Object.entries(s).map(([k, v]) => [k, v.state]));

describe('HZ tier from independent methods', () => {
  it('a clean light curve with clean astrometry reaches at most B', () => {
    const s = hzScenarios({ tic: 1 }, gaiaClean, clean, null);
    expect(states(s)).toEqual({ onTargetBinary: 'partial', backgroundBinary: 'partial', hierarchicalTriple: 'partial', systematics: 'excluded' });
    expect(hzMethodTier(s, clean)).toMatchObject({ tier: 'B', score: 2.5 });
  });

  it('PRF plus imaging excludes the background scenario and lifts to A', () => {
    const manual = { prf: { state: 'ok', note: 'PRF' }, imaging: { state: 'ok', note: 'Speckle' } };
    const s = hzScenarios({ tic: 1 }, gaiaClean, clean, manual);
    expect(s.backgroundBinary.state).toBe('excluded');
    expect(hzMethodTier(s, clean).tier).toBe('A');
  });

  it('S needs radial velocities, imaging and PRF on top of a clean light curve', () => {
    const manual = { prf: { state: 'ok', note: 'PRF' }, imaging: { state: 'ok', note: 'Speckle' }, rv: { state: 'ok', note: 'RV' } };
    const s = hzScenarios({ tic: 1 }, gaiaClean, clean, manual);
    expect(hzMethodTier(s, clean).tier).toBe('S');
  });

  it('a flagged pre-vetting or a Gaia orbit sends the candidate to D', () => {
    const flagged = { status: 'AUFFAELLIG', flags: ['SAP_DEFICIT'], notes: {} };
    expect(hzMethodTier(hzScenarios({ tic: 1 }, gaiaClean, flagged, null), flagged).tier).toBe('D');
    const orbit = { analysisIntegration: { sources: { gaia_dr3: { metrics: { ruwe: 3, nss_rows: { two_body: 1 } } } } } };
    expect(hzScenarios({ tic: 1 }, orbit, clean, null).onTargetBinary.state).toBe('refuted');
  });

  it('one soft flag (review) moves one tier down', () => {
    const review = { status: 'PRUEFEN', flags: ['DURATION'], notes: { centroid_sigma_max: 2 } };
    expect(hzMethodTier(hzScenarios({ tic: 1 }, gaiaClean, review, null), review).tier).toBe('C');
  });

  it('a single soft gap flag leaves systematics open instead of refuting it', () => {
    const review = { status: 'PRUEFEN', flags: ['GAPS'], notes: { centroid_sigma_max: 2 } };
    const s = hzScenarios({ tic: 1 }, gaiaClean, review, null);
    expect(s.systematics.state).toBe('open');
    expect(hzMethodTier(s, review).tier).toBe('D');
  });

  it('without a pre-vetting the production gap check supports systematics only in part', () => {
    const gapsOk = { ...gaiaClean, dataGapRisk: 'LOW' };
    expect(hzScenarios({ tic: 1 }, gapsOk, null, null).systematics.state).toBe('partial');
  });

  it('a resolved bound companion in the pixel refutes the triple scenario', () => {
    const manual = { companion: { state: 'fail', note: 'gebundener M-Zwerg 3,7″' } };
    const s = hzScenarios({ tic: 1 }, gaiaClean, clean, manual);
    expect(s.hierarchicalTriple.state).toBe('refuted');
    expect(hzMethodTier(s, clean).tier).toBe('D');
  });

  it('missing data never refute; open manual checks do not count', () => {
    const s = hzScenarios({ tic: 1 }, {}, null, { prf: { state: 'open' }, imaging: { state: 'open' } });
    expect(Object.values(s).some((x) => x.state === 'refuted')).toBe(false);
    expect(s.backgroundBinary.state).toBe('open');
  });
});
