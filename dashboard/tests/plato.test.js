import { afterEach, describe, expect, it } from 'vitest';
import { setLanguage } from '../src/i18n.js';
import { isPlatoTarget, platoView } from '../src/logic/plato.js';
import { candidateMatchesColorFilter } from '../src/logic/candidateFilters.js';

const observed = {
  platoStatus: 'OBSERVED_IN_LOPS2',
  platoPic: { status: 'OBSERVED_IN_LOPS2', cameras: 6, platoMag: 11.33, nsrPpmSqrtHour: 113.4, earthTransitSnr: 10.6, earthDetectable: true, samples: ['P5', 'PRIME_SAMPLE', 'tPIC'], nss: [], binaryFlag: false, knownPlanets: [], evidencePoints: 0 }
};

afterEach(() => setLanguage('de', false));

describe('PLATO catalogue context', () => {
  it('marks observed stars for the filter', () => {
    expect(isPlatoTarget(observed)).toBe(true);
    expect(candidateMatchesColorFilter(observed, 'plato')).toBe(true);
    expect(candidateMatchesColorFilter({ platoStatus: 'IN_PIC_CAMERA_GAP', platoPic: { status: 'IN_PIC_CAMERA_GAP' } }, 'plato')).toBe(false);
  });

  it('summarises cameras, noise and the Earth forecast with a caveat', () => {
    const view = platoView(observed);
    expect(view.summary).toBe('im PLATO-Feld LOPS2 · 6 Kameras · P = 11.3 mag · 113 ppm/√h');
    expect(view.earthText).toBe('Erde (3 Transits): SNR ≈ 11 · nachweisbar');
    expect(view.flags).toContain('PLATO-Hauptstichprobe');
    expect(view.title).toMatch(/keine PLATO-Messung/);
    expect(platoView({})).toBeNull();
  });

  it('shows binary flags and translates', () => {
    const binary = { ...observed, platoPic: { ...observed.platoPic, binaryFlag: true, nss: ['NSS', 'ECLIPSING_BINARY'] } };
    setLanguage('en', false);
    expect(platoView(binary).flags).toContain('PIC binary flag (NSS, ECLIPSING_BINARY)');
    expect(platoView(observed).label).toBe('in PLATO field LOPS2');
  });
});

describe('PLATO review hints', () => {
  it('translates PIC review hints and adds them to the view', async () => {
    const { platoReviewHints } = await import('../src/logic/plato.js');
    const candidate = { ...observed, platoPic: { ...observed.platoPic, reviewHints: [
      { code: 'PIC_WIDE_BINARY_DILUTION' },
      { code: 'PIC_KNOWN_PLANET_NOT_IN_OUR_CATALOGUE', types: ['CANDIDATE_ASTROMETRY'] },
      { code: 'PIC_STELLAR_RADIUS_DIFFERS', oursSun: 0.624, picSun: 0.697, planetRadiusWithPicEarth: 2.16 }
    ] } };
    const hints = platoReviewHints(candidate);
    expect(hints[0]).toMatch(/weiter Doppelstern/);
    expect(hints[1]).toMatch(/fehlt in unserem Katalogabgleich/);
    expect(hints[2]).toBe('PIC-Sternradius 0.697 statt 0.624 R☉ – Planetenradius ≈ 2.16 R⊕');
    expect(platoView(candidate).hints).toHaveLength(3);
    expect(platoReviewHints({})).toEqual([]);
  });
});
