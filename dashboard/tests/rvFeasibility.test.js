import { afterEach, describe, expect, it } from 'vitest';
import { setLanguage } from '../src/i18n.js';
import { isRvFeasible, rvFeasibilityView, rvMeasurementLabel } from '../src/logic/rvFeasibility.js';

afterEach(() => setLanguage('de', false));

const candidate = {
  rvFeasibilityStatus: 'GREEN',
  rvFeasibility: { status: 'GREEN', reason: 'FEASIBLE', kMs: 7.77, evidencePoints: 0 },
  rvMeasurementStatus: 'NOT_MEASURED',
  rvMeasurement: { status: 'NOT_MEASURED', measurementCount: 0, evidencePoints: 0 }
};

describe('RV feasibility view', () => {
  it('describes a feasible star with its predicted amplitude', () => {
    const view = rvFeasibilityView(candidate);
    expect(view.className).toBe('rv-green');
    expect(view.summary).toBe('RV machbar · K ≈ 7.77 m/s');
    expect(view.title).toContain('keine Messung');
    expect(isRvFeasible(candidate)).toBe(true);
  });

  it('omits K when the mass relation does not apply', () => {
    const view = rvFeasibilityView({ rvFeasibility: { status: 'UNKNOWN', reason: 'OUTSIDE_MASS_RELATION', kMs: null } });
    expect(view.k).toBeNull();
    expect(view.summary).toBe('RV nicht abschätzbar');
    expect(view.reason).toContain('1,5–4');
    expect(rvFeasibilityView({ rvFeasibility: { status: 'UNKNOWN', reason: 'NO_PLANET_RADIUS', kMs: null } }).summary).toBe('RV unbekannt');
  });

  it('is absent for data without RV fields', () => {
    expect(rvFeasibilityView({})).toBeNull();
    expect(rvMeasurementLabel({})).toBeNull();
    expect(isRvFeasible({})).toBe(false);
  });

  it('labels measurements and follows the language', () => {
    expect(rvMeasurementLabel({ rvMeasurement: { status: 'MEASUREMENTS_WITHOUT_ORBIT_FIT', measurementCount: 45 } }))
      .toBe('Messungen vorhanden, kein Bahnfit (45)');
    setLanguage('en', false);
    expect(rvFeasibilityView(candidate).summary).toBe('RV feasible · K ≈ 7.77 m/s');
    expect(rvMeasurementLabel(candidate)).toBe('not measured');
  });
});
