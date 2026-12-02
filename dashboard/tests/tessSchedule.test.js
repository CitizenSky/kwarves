import { describe, expect, it } from 'vitest';
import { formatSectorList, normalizeSectorList } from '../src/i18n.js';
import { tessMission } from '../src/state.js';

describe('TESS schedule', () => {
  it('covers Year 9 and keeps sectors after S107', () => {
    const sectors = tessMission.year8Sectors.map((row) => row.sector);
    expect(sectors[0]).toBe(97);
    expect(sectors).toContain(121);
    expect(normalizeSectorList([44, 108, 109])).toEqual([44, 108, 109]);
  });

  it('labels the 3I/ATLAS special pointing instead of dropping it', () => {
    expect(normalizeSectorList([71, 1751, 9999])).toEqual([71, 1751]);
    expect(formatSectorList([71, 1751])).toBe('S71, S1751 (3I/ATLAS)');
  });
});
