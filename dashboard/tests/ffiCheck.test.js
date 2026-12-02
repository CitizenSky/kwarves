import { afterEach, describe, expect, it } from 'vitest';
import { setLanguage } from '../src/i18n.js';
import { ffiCheckView } from '../src/logic/ffiCheck.js';
import { worklistEntry } from '../src/logic/worklist.js';

afterEach(() => setLanguage('de', false));

describe('FFI check view', () => {
  it('describes confirmations and contradictions', () => {
    const view = ffiCheckView({ ffiCheckVerdict: 'CONFIRMS', ffiCheck: { verdict: 'CONFIRMS', analysedSectors: [104], providers: ['QLP'], depthRatio: 0.92 } });
    expect(view.label).toBe('Transit in FFI-Daten bestätigt');
    expect(view.details).toEqual(['S104 (QLP)', 'Tiefe 92 % der erwarteten']);
    expect(view.title).toMatch(/keine Evidenzpunkte/);
    expect(ffiCheckView({ ffiCheckVerdict: 'CONTRADICTS', ffiCheck: {} }).contradicts).toBe(true);
    expect(ffiCheckView({})).toBeNull();
  });

  it('moves candidates in the worklist without touching their scores', () => {
    const base = { tic: 9, evidenceScore: 50 };
    const plain = worklistEntry(base).score;
    expect(worklistEntry({ ...base, ffiCheckVerdict: 'CONFIRMS' }).score).toBe(plain + 6);
    expect(worklistEntry({ ...base, ffiCheckVerdict: 'CONTRADICTS' }).score).toBe(plain - 8);
  });
});
