import { afterEach, describe, expect, it } from 'vitest';
import { setLanguage } from '../src/i18n.js';
import { gaiaReleaseView, hasGaiaReleaseFlag } from '../src/logic/gaiaReleases.js';
import { candidateMatchesColorFilter } from '../src/logic/candidateFilters.js';

const base = { status: 'CONSISTENT_NO_COMPANION_INDICATOR', dr3Status: 'NO_STRONG_CATALOGUE_INDICATOR', dr4Status: 'NO_STRONG_CATALOGUE_INDICATOR', reviewRequired: false, companionIndicated: false, dr4PlanetCandidate: false, gaiaEclipsingBinary: false, gaiaTransitDetected: false, evidencePoints: 0 };

afterEach(() => setLanguage('de', false));

describe('Gaia DR3/DR4 comparison', () => {
  it('shows both releases and stays quiet for clean stars', () => {
    const view = gaiaReleaseView({ gaiaReleaseComparison: base, gaiaDr4: { ruwe: 1.02 } });
    expect(view.dr3Label).toBe('unauffällig');
    expect(view.dr4Label).toBe('unauffällig · RUWE 1.02');
    expect(view.review).toBe(false);
    expect(hasGaiaReleaseFlag({ gaiaReleaseComparison: base })).toBe(false);
    expect(gaiaReleaseView({})).toBeNull();
  });

  it('flags new DR4 companions and Gaia eclipsing binaries for the filter', () => {
    const fresh = { gaiaReleaseComparison: { ...base, status: 'NEW_DR4_COMPANION_SOLUTION', dr4Status: 'NSS_SOLUTION_REPORTED', reviewRequired: true, companionIndicated: true } };
    expect(candidateMatchesColorFilter(fresh, 'gaia')).toBe(true);
    expect(gaiaReleaseView(fresh).label).toBe('Neue Begleiter-Lösung in DR4');
    const eb = { gaiaReleaseComparison: { ...base, gaiaEclipsingBinary: true, eclipsingBinaryPeriodMatch: { period_days: 6.0, factor: 2 } } };
    expect(hasGaiaReleaseFlag(eb)).toBe(true);
    expect(gaiaReleaseView(eb).flags[0]).toMatch(/bedeckender Doppelstern/);
    expect(gaiaReleaseView(eb).title).toMatch(/Keine Evidenzpunkte/);
  });

  it('tells a resolved orbit signal from a long-term trend in the epoch astrometry', () => {
    const epoch = (best) => gaiaReleaseView({ gaiaReleaseComparison: base, gaiaDr4: { epoch: { status: 'ORBIT_SIGNAL_REVIEW', best_period_days: best, time_span_days: 1800 } } }).flags[0];
    expect(epoch(10.6)).toBe('Epochen-Astrometrie: Bahnsignal P ≈ 11 d');
    expect(epoch(1800)).toBe('Epochen-Astrometrie: Langzeittrend, Bahn nicht aufgelöst');
  });

  it('names the Gaia exoplanet candidate with its orbit and mass, and a resolved neighbour star', () => {
    const view = gaiaReleaseView({ gaiaReleaseComparison: { ...base, status: 'NEW_DR4_COMPANION_SOLUTION', dr4PlanetCandidate: true },
      gaiaDr4: { planetCandidates: [{ candidate_id: 'Gaia-ASOI-04431' }], solutionPeriodsDays: [1559.13], companionMassMaxSolar: 0.000495,
        solutionTables: ['nss_resolved_pair', 'nss_two_body_orbit'] } });
    expect(view.flags).toEqual(['Gaia-DR4-Exoplanetenkandidat Gaia-ASOI-04431 (Bahn ≈ 1559 d, Begleiter ≤ 0,5 Jupitermassen)',
      'Gaia trennt einen nahen Nachbarstern: Transitquelle prüfen']);
  });

  it('translates', () => {
    setLanguage('en', false);
    const view = gaiaReleaseView({ gaiaReleaseComparison: { ...base, gaiaTransitDetected: true, gaiaTransitPeriodMatch: { period_days: 3.0, factor: 1 } } });
    expect(view.label).toBe('DR3 and DR4 unremarkable');
    expect(view.flags[0]).toBe('Gaia sees the transit (P 3.000 d)');
  });
});
