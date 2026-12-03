import { describe, expect, it } from 'vitest';
import { catalogueBadge, renderCatalogueStatus } from '../src/components/catalogueStatus.js';

describe('official catalogue identity', () => {
  const candidate = { tic: 75878355, catalogueStatus: 'CONFIRMED_PLANET', catalogueLabel: 'Bestätigter Planet', cataloguePlanetNames: ['TOI-2134 b'], catalogueToiIds: ['2134.01'], catalogueReference: { status: 'CONFIRMED_PLANET', toiIds: ['2134.01'], sources: [] } };
  it('shows the official planet and explains independent local warnings', () => {
    expect(catalogueBadge(candidate)).toContain('Bestätigter Planet · TOI-2134 b');
    expect(renderCatalogueStatus(candidate)).toContain('ersetzen den veröffentlichten Katalogstatus nicht');
    expect(renderCatalogueStatus(candidate)).toContain('TOI 2134.01');
  });
  it('does not turn a TOI into a confirmed planet', () => {
    expect(renderCatalogueStatus({ ...candidate, catalogueStatus: 'TOI_CANDIDATE', catalogueLabel: 'TOI-Planetenkandidat', catalogueReference: { status: 'TOI_CANDIDATE' } })).toContain('noch keine Planetenbestätigung');
  });
  it('shows the period tolerance stored with the match', () => {
    expect(renderCatalogueStatus({ ...candidate, catalogueReference: { ...candidate.catalogueReference, periodToleranceFraction: 0.001 } })).toContain('Toleranz 0,1 %');
    expect(renderCatalogueStatus({ ...candidate, catalogueReference: { ...candidate.catalogueReference, periodToleranceFraction: 0.01 } })).toContain('Toleranz 1 %');
  });
  it('escapes catalogue text and hides unavailable associations', () => {
    expect(catalogueBadge({ ...candidate, cataloguePlanetNames: ['<script>'] })).toContain('&lt;script&gt;');
    expect(catalogueBadge({ catalogueStatus: 'NO_MATCH' })).toBe('');
    expect(renderCatalogueStatus({})).toBe('');
  });
});
