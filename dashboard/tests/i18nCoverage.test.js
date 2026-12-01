import { afterEach, describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { setLanguage, I18N, projectScripts, localizeScriptText } from '../src/i18n.js';
import { STATIC_TEXT_KEYS, staticText } from '../src/staticText.js';
import { localizeText, checkLabel } from '../src/logic/displayText.js';
import { renderCatalogueStatus } from '../src/components/catalogueStatus.js';
import { renderIntegratedAnalyses, renderGaiaDr3Review } from '../src/components/integratedAnalyses.js';

const html = readFileSync(new URL('../index.src.html', import.meta.url), 'utf8');
const GERMAN = /\b(und|nicht|keine|Prüfung|Zusammengeführte|Katalogstatus|Bitte|auswählen|Sternwackeln)\b/;

afterEach(() => setLanguage('de', false));

describe('static page texts', () => {
  it('has a translation for every data-i18n key in index.src.html', () => {
    const keys = [...html.matchAll(/data-i18n(?:-title|-aria)?="([^"]+)"/g)].map((match) => match[1]);
    expect(keys.length).toBeGreaterThan(30);
    keys.forEach((key) => expect(STATIC_TEXT_KEYS).toContain(key));
  });

  it('uses every static text key in index.src.html', () => {
    STATIC_TEXT_KEYS.forEach((key) => expect(html).toContain(`"${key}"`));
  });

  it('returns a non-empty text in all three languages', () => {
    for (const lang of ['de', 'en', 'fr']) {
      setLanguage(lang, false);
      STATIC_TEXT_KEYS.forEach((key) => expect(staticText(key)).toBeTruthy());
    }
  });
});

describe('dictionary and script overview', () => {
  it('defines every dictionary key in every language', () => {
    const keys = Object.keys(I18N.de);
    for (const lang of ['en', 'fr']) keys.forEach((key) => expect(I18N[lang]).toHaveProperty(key));
  });

  it('has German, English and French text for every script row', () => {
    projectScripts.forEach((row) => {
      for (const field of ['does', 'why', 'level']) {
        expect(row[field]).toHaveLength(3);
        row[field].forEach((text) => expect(text).toBeTruthy());
      }
    });
    setLanguage('fr', false);
    expect(localizeScriptText(projectScripts[0].does)).toMatch(/candidats/);
  });
});

describe('decision texts', () => {
  it('translates check names and fixed sentences', () => {
    setLanguage('de', false);
    expect(checkLabel('Signal Detection')).toBe('Signalerkennung');
    expect(localizeText('Variability check is not complete')).toBe('Variabilitätsprüfung ist nicht abgeschlossen');
    setLanguage('fr', false);
    expect(localizeText('Manual review required.')).toBe('Examen manuel requis.');
  });

  it('translates templates with numbers and keeps English as is', () => {
    setLanguage('de', false);
    expect(localizeText('3 sector(s), need 4+ for period 36.86 days')).toBe('3 Sektor(en), benötigt 4+ für Periode 36.86 Tage');
    expect(localizeText('False positive indicator: Odd/Even, SAP/PDCSAP.')).toBe('Hinweis auf False Positive: Odd/Even, SAP/PDCSAP.');
    setLanguage('en', false);
    expect(localizeText('No TESS data available')).toBe('No TESS data available');
  });

  it('leaves unknown text unchanged', () => {
    setLanguage('fr', false);
    expect(localizeText('Quellenzuordnung und Aktivität noch unabhängig validieren')).toBe('Quellenzuordnung und Aktivität noch unabhängig validieren');
    expect(localizeText(undefined)).toBeUndefined();
  });
});

describe('component texts follow the selected language', () => {
  const candidate = {
    tic: 123,
    catalogueStatus: 'TOI_CANDIDATE',
    catalogueReference: { status: 'TOI_CANDIDATE', toiIds: ['100.01'], sources: [] },
    analysisIntegration: {
      reviewRequired: true,
      sources: {
        gaia_dr3: { status: 'CURRENT', effect: 'REVIEW_REQUIRED', metrics: { ruwe: 1.2, nss_query_complete: true, nss_rows: {} } }
      }
    }
  };

  it('renders English and French without German sentences', () => {
    for (const lang of ['en', 'fr']) {
      setLanguage(lang, false);
      const output = [renderCatalogueStatus(candidate), renderIntegratedAnalyses(candidate), renderGaiaDr3Review(candidate)].join(' ');
      expect(output).not.toMatch(GERMAN);
    }
  });

  it('still renders German by default', () => {
    expect(renderCatalogueStatus(candidate)).toContain('Katalogstatus');
  });
});
