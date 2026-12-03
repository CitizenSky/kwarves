import { afterEach, describe, expect, it } from 'vitest';
import { setLanguage } from '../src/i18n.js';
import { daceRvView, isRvFeasible, rvFeasibilityView, rvInstrumentsView, rvMeasurementLabel } from '../src/logic/rvFeasibility.js';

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

describe('RV spectrograph visibility', () => {
  it('lists HARPS-N and HARPS with airmass and flags northern-only stars', () => {
    const view = rvInstrumentsView({ rvFeasibility: { instruments: {
      'HARPS-N': { site: 'TNG, La Palma', maxAltitudeDeg: 80.0, minAirmass: 1.02, visibility: 'GOOD' },
      HARPS: { site: 'ESO 3.6 m, La Silla', maxAltitudeDeg: 20.0, minAirmass: 2.92, visibility: 'NOT_OBSERVABLE' }
    } } });
    expect(view.summary).toBe('HARPS-N ✓ · HARPS –');
    expect(view.observable).toEqual(['HARPS-N']);
    expect(view.onlyNorth).toBe(true);
    expect(view.title).toContain('Luftmasse 1.02');
    expect(view.title).toContain('HARPS (ESO 3.6 m, La Silla): nicht beobachtbar');
  });

  it('returns null without visibility data', () => {
    expect(rvInstrumentsView({ rvFeasibility: { status: 'GREEN' } })).toBeNull();
    expect(rvInstrumentsView(null)).toBeNull();
  });
});

describe('DACE RV archive view', () => {
  it('summarises HARPS-N first and flags a large variation', () => {
    const view = daceRvView({ daceRv: { status: 'RV_AVAILABLE', target: 'HD219134', separationArcsec: 1.2, flags: ['LARGE_RV_VARIATION'], rv: {
      HARPS: { rvCount: 3, baselineDays: 400, rvScatterMs: 2.5 },
      'HARPS-N': { rvCount: 42, baselineDays: 1461, rvScatterMs: 3.21 }
    } } });
    expect(view.summary).toBe('HARPS-N 42 RV · 4.0 J · σ 3.2 m/s | HARPS 3 RV · 1.1 J · σ 2.5 m/s');
    expect(view.warning).toBe(true);
    expect(view.flagsText).toContain('Begleitstern');
    expect(view.title).toContain('HD219134');
  });

  it('marks missing data and missing records', () => {
    const none = daceRvView({ daceRv: { status: 'NO_PUBLIC_DACE_DATA' } });
    expect(none.hasData).toBe(false);
    expect(none.summary).toBe('keine öffentlichen Daten');
    expect(daceRvView({})).toBeNull();
  });
});
