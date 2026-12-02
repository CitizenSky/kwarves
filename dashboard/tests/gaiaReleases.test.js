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

  it('translates', () => {
    setLanguage('en', false);
    const view = gaiaReleaseView({ gaiaReleaseComparison: { ...base, gaiaTransitDetected: true, gaiaTransitPeriodMatch: { period_days: 3.0, factor: 1 } } });
    expect(view.label).toBe('DR3 and DR4 unremarkable');
    expect(view.flags[0]).toBe('Gaia sees the transit (P 3.000 d)');
  });
});
