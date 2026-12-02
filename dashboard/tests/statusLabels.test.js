import { afterEach, describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { setLanguage } from '../src/i18n.js';
import { statusHtml, statusText } from '../src/logic/statusLabels.js';

afterEach(() => setLanguage('de', false));

describe('status labels', () => {
  it('names every status code that appears in the published data', () => {
    const { candidates } = JSON.parse(readFileSync(new URL('../candidates-summary.json', import.meta.url), 'utf8'));
    const codes = new Set();
    candidates.forEach((c) => [c.matrixClass, c.matrixStatus, c.hz, ...(c.displayLabels || [])].filter(Boolean).forEach((code) => codes.add(code)));
    codes.forEach((code) => expect(statusText(code), code).not.toBe(code));
  });

  it('translates and keeps the raw code as tooltip', () => {
    expect(statusText('NATIVE_INSUFFICIENT_SIGNAL')).toBe('Signal zu schwach');
    expect(statusHtml('SPC_ART')).toBe('<span title="SPC_ART">Starkes Signal, Artefakt möglich</span>');
    expect(statusHtml('UNKNOWN_CODE')).toBe('UNKNOWN_CODE');
    setLanguage('fr', false);
    expect(statusText('OPT_HZ_INNEN')).toBe('ZH optimiste (intérieure)');
  });
});
