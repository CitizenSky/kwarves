import { describe, expect, it } from 'vitest';
import { transitWindowCoverage } from '../src/logic/transitCoverage.js';

const withMetrics = (metrics) => ({ analysisIntegration: { sources: { native_v3: { metrics } } } });

describe('transitWindowCoverage', () => {
  it('is unknown before the candidate details are loaded', () => {
    expect(transitWindowCoverage({ tic: 1 }).status).toBe('UNKNOWN');
  });

  it('flags candidates where no expected transit was measured', () => {
    expect(transitWindowCoverage(withMetrics({ covered_events: 0, events: [{ n_in: 0, status: 'INSUFFICIENT_COVERAGE' }] })))
      .toEqual({ status: 'NOT_COVERED', covered: 0 });
    expect(transitWindowCoverage(withMetrics({ covered_events: 0 })).status).toBe('NOT_COVERED');
  });

  it('accepts candidates with at least one measured transit', () => {
    expect(transitWindowCoverage(withMetrics({ covered_events: 3, events: [] }))).toEqual({ status: 'COVERED', covered: 3 });
  });

  it('counts measured events when covered_events is missing', () => {
    expect(transitWindowCoverage(withMetrics({ events: [{ status: 'MEASURED' }, { status: 'INSUFFICIENT_COVERAGE' }] })).covered).toBe(1);
  });
});
