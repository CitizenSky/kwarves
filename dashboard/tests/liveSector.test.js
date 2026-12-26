import { describe, expect, it } from 'vitest';
import { liveSector, isObservedNow } from '../src/logic/liveSector.js';

describe('stars TESS is observing now', () => {
  it('finds the running sector by date and only while it runs', () => {
    expect(liveSector(new Date('2026-12-25T12:00:00Z'))).toEqual({ sector: 112, start: '2026-12-22', end: '2027-01-17' });
    expect(liveSector(new Date('2027-01-18T12:00:00Z')).sector).toBe(113);
    expect(liveSector(new Date('2030-01-01T00:00:00Z'))).toBeNull();     // after the known schedule: no marker
  });

  it('marks only stars whose footprint contains the running sector', () => {
    const s112 = { sector: 112, start: '2026-12-22', end: '2027-01-17' };
    expect(isObservedNow({ plannedSectors: [99, 112, 119] }, s112)).toBe(true);
    expect(isObservedNow({ currentSector: 112, plannedSectors: [] }, s112)).toBe(true);
    expect(isObservedNow({ plannedSectors: [99, 119] }, s112)).toBe(false);
    expect(isObservedNow({ plannedSectors: [112] }, null)).toBe(false);
  });
});

describe('green live dot next to candidates', () => {
  it('appears only while the star is in the running sector', async () => {
    const { liveSectorDot } = await import('../src/logic/liveSector.js');
    const s112 = { sector: 112, start: '2026-12-22', end: '2027-01-17' };
    expect(liveSectorDot({ plannedSectors: [112] }, s112)).toContain('live-dot');
    expect(liveSectorDot({ plannedSectors: [112] }, s112)).toContain('Sektor 112, bis 17.01.2027');
    expect(liveSectorDot({ plannedSectors: [113] }, s112)).toBe('');
    expect(liveSectorDot({ plannedSectors: [112] }, null)).toBe('');
  });
});

describe('live sector filter', () => {
  it('filters the map and the list to the stars TESS is observing now', async () => {
    const { candidateMatchesColorFilter } = await import('../src/logic/candidateFilters.js');
    const { liveSector } = await import('../src/logic/liveSector.js');
    const sector = liveSector();
    const inSector = { plannedSectors: sector ? [sector.sector] : [] };
    expect(candidateMatchesColorFilter({ plannedSectors: [1] }, 'live-sector')).toBe(false);
    expect(candidateMatchesColorFilter(inSector, 'live-sector')).toBe(Boolean(sector));
  });
});
