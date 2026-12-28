import { describe, it, expect, vi } from 'vitest';

vi.mock('../src/state.js', () => ({
  colors: { confirmed: '#4ade80', darkgreen: '#08713f', green: '#2ca98c', yellow: '#e3b341', red: '#d35a5a', violet: '#9b59b6', gray: '#888888', spcPrep: '#d4a030', hz: '#06b6d4' }
}));
vi.mock('../src/i18n.js', () => ({
  t: (key) => key,
  formatNumber: (n) => String(n),
  formatFloat: (n, d, f) => f ?? String(n)
}));

const { colorClass, candidateMapColor, candidateHzColor, isConfirmedPlanet, isSpcPrepCandidate, isSpcArt, matrixColorClass, matrixText } = await import('../src/logic/colorFor.js');

describe('HZ marker color', () => {
  it('marks HZ independently while preserving the status color', () => {
    for (const [color, expected] of [['violet', '#9b59b6'], ['red', '#d35a5a']]) {
      const candidate = { color, hz: 'KONSERVATIVE_HZ' };
      expect(candidateMapColor(candidate)).toBe(expected);
      expect(candidateHzColor(candidate)).toBe('#06b6d4');
    }
    expect(candidateHzColor({ hz: 'OPT_HZ_INNEN' })).toBe('#06b6d4');
  });

  it('does not mark a violet or hot candidate as HZ', () => {
    expect(candidateHzColor({ color: 'violet', isViolet: true, hz: 'ZU_HEISS' })).toBeNull();
    expect(candidateHzColor({ color: 'violet', isViolet: true })).toBeNull();
  });
});

function makeCandidate(overrides = {}) {
  return { color: 'yellow', tic: 123456789, evidenceScore: 75, isViolet: false, matrixClass: '', matrixStatus: '', status: '', ...overrides };
}

describe('colorClass', () => {
  it('returns green for green candidates', () => {
    expect(colorClass(makeCandidate({ color: 'green' }))).toBe('green');
  });
  it('returns violet when isViolet is true', () => {
    expect(colorClass(makeCandidate({ isViolet: true }))).toBe('violet');
  });
  it('returns spc-prep for SPC prep candidates', () => {
    const c = makeCandidate({ color: 'yellow', status: 'SPC_FOLLOWUP_READY' });
    expect(colorClass(c)).toBe('spc-prep');
  });
  it('returns color field as fallback', () => {
    expect(colorClass(makeCandidate({ color: 'red' }))).toBe('red');
  });
  it('uses the canonical matrix color for integrated candidates independently of HZ marks', () => {
    expect(colorClass(makeCandidate({ analysisStatus: 'REVIEW_REQUIRED', matrixColor: 'RED', isViolet: true }))).toBe('red');
    expect(colorClass(makeCandidate({ analysisStatus: 'REVIEW_REQUIRED', matrixColor: 'PURPLE', color: 'yellow' }))).toBe('violet');
  });
});

describe('isSpcPrepCandidate', () => {
  it('returns true when color=yellow and matrixText has SPC_FOLLOWUP_READY', () => {
    const c = makeCandidate({ color: 'yellow', matrixClass: 'SPC_FOLLOWUP_READY' });
    expect(isSpcPrepCandidate(c)).toBe(true);
  });
  it('returns false for green candidates regardless of text', () => {
    const c = makeCandidate({ color: 'green', matrixClass: 'SPC_FOLLOWUP_READY' });
    expect(isSpcPrepCandidate(c)).toBe(false);
  });
  it('returns false when matrixText lacks SPC_FOLLOWUP_READY', () => {
    const c = makeCandidate({ color: 'yellow', matrixClass: 'SPC_ART' });
    expect(isSpcPrepCandidate(c)).toBe(false);
  });
});

describe('isSpcArt', () => {
  it('returns true when matrixText includes SPC_ART', () => {
    expect(isSpcArt(makeCandidate({ matrixClass: 'SPC_ART' }))).toBe(true);
  });
  it('returns false otherwise', () => {
    expect(isSpcArt(makeCandidate({ matrixClass: 'SPC' }))).toBe(false);
  });
});

describe('matrixColorClass', () => {
  it('returns green when matrixColor is green', () => {
    expect(matrixColorClass(makeCandidate({ matrixColor: 'green' }))).toBe('green');
  });
  it('returns gray as fallback', () => {
    expect(matrixColorClass(makeCandidate({}))).toBe('gray');
  });
});

describe('confirmed planets on the star maps', () => {
  it('draws catalogue-confirmed planets in the confirmed colour (grey), other darkgreen or host-only stars unchanged', () => {
    const confirmed = { catalogueStatus: 'CONFIRMED_PLANET', color: 'darkgreen' };
    expect(isConfirmedPlanet(confirmed)).toBe(true);
    expect(candidateMapColor(confirmed)).toBe('#4ade80');
    expect(isConfirmedPlanet({ catalogueStatus: 'HOST_ONLY', color: 'violet' })).toBe(false);
    expect(candidateMapColor({ catalogueStatus: 'HOST_ONLY', color: 'violet' })).toBe('#9b59b6');
    expect(candidateMapColor({ catalogueStatus: 'NO_MATCH', color: 'darkgreen' })).toBe('#08713f');
  });
});
