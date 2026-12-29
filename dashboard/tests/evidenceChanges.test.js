import { describe, expect, it } from 'vitest';
import { renderEvidenceChanges, changeRows, latestStage } from '../src/components/evidenceChanges.js';

const source = { stages: [
  { stage: '2026-12-28_1152', counts: { changed: 2, up: 1, down: 1, added: 1 },
    changed: [{ tic: 11, before: 19.2, after: 16.2, delta: -3.0, rankBefore: 70, rankAfter: 90, colorBefore: 'YELLOW', colorAfter: 'PURPLE', categoryChanged: true },
              { tic: 22, before: 16.2, after: 19.2, delta: 3.0, rankBefore: 90, rankAfter: 70 }],
    added: [{ tic: 33, after: 42.0, rankAfter: 5 }] },
  { stage: '2026-12-27_2232', counts: {}, changed: [], added: [] }] };

describe('evidence changes of the latest stage', () => {
  it('uses the newest stage and lists changed and new candidates', () => {
    expect(latestStage(source).stage).toBe('2026-12-28_1152');
    expect(changeRows(latestStage(source)).map((r) => r.tic)).toEqual([11, 22, 33]);
  });

  it('shows TIC, old and new evidence and the difference', () => {
    const html = renderEvidenceChanges(source);
    expect(html).toContain('TIC 11');
    expect(html).toContain('19,2 → 16,2');
    expect(html).toContain('−3,0');
    expect(html).toContain('+3,0');
    expect(html).toContain('data-notification-tic="33"');
    expect(html).toContain('28.12.2026 11:52');
  });

  it('shows a category change such as orange to violet', () => {
    const html = renderEvidenceChanges(source);
    expect(html).toContain('Kategorie Orange → <strong>Violett</strong>');
    expect(html).toContain('category-change');
  });

  it('renders nothing without data', () => {
    expect(renderEvidenceChanges({ stages: [] })).toBe('');
  });
});
