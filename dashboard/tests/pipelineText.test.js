import { afterEach, describe, expect, it } from 'vitest';
import { readFileSync, readdirSync } from 'node:fs';
import { setLanguage } from '../src/i18n.js';
import { localizeText } from '../src/logic/displayText.js';
import { PIPELINE_PHRASES } from '../src/logic/pipelineText.js';

afterEach(() => setLanguage('de', false));

const dashboard = new URL('../', import.meta.url);
const GERMAN = /[äöüÄÖÜß]|\b(und|nicht|keine?|der|die|das|ist|mit|für|fuer|noch|oder|wird)\b/;
const ENGLISH = /\b(the|and|is|are|with|for|not|needs?|review|available|detected|from|by|only|of|unless|before)\b/;
const TRANSLITERATION = /\b\w*(fuer|ueber|pruef|naechst|bestaetig|Gruen|gruen|zusammengefuehrt|uebernommen|Unabhaengig|erfuell)\w*\b/;
// Proper titles of publications stay in their original language.
const KEEP = new Set(['Validation of Ariel candidates orbiting K-M stars']);

function pipelineTexts() {
  const texts = new Set();
  const keys = ['reason', 'decisionReason', 'nextStep', 'notes', 'suggestedAction', 'catalogueLabel', 'yellowSummary',
    'interpretation_de', 'limitations_de', 'next_step_de', 'limitations', 'interpretation', 'matchBasis', 'diagnosticReason'];
  const walk = (value, key) => {
    if (Array.isArray(value)) value.forEach((item) => walk(item, key));
    else if (value && typeof value === 'object') Object.entries(value).forEach(([k, v]) => walk(v, k));
    else if (typeof value === 'string' && keys.includes(key) && value.includes(' ')) texts.add(value);
  };
  const summary = JSON.parse(readFileSync(new URL('candidates-summary.json', dashboard), 'utf8'));
  walk(summary.candidates, '');
  summary.tree.forEach((node) => [node.title, node.description, ...node.children.flatMap((c) => [c.label, c.meaning])].forEach((t) => texts.add(t)));
  const details = new URL('candidate-details/', dashboard);
  readdirSync(details).slice(0, 400).forEach((file) => walk(JSON.parse(readFileSync(new URL(file, details), 'utf8')), ''));
  return [...texts].filter((text) => !KEEP.has(text));
}

describe('pipeline texts', () => {
  it('has German, English and French text for every phrase', () => {
    PIPELINE_PHRASES.forEach((entry) => {
      expect(entry).toHaveLength(4);
      entry.forEach((text) => expect(text).toBeTruthy());
    });
  });

  it('translates long texts sentence by sentence and keeps flag codes', () => {
    setLanguage('en', false);
    const text = 'Originale TESS-Photometrie neu ausgewertet. Lokale Evidenz ist keine Planetenbestätigung. SIGNAL_NOT_ESTABLISHED, PARTIAL_ARCHIVE_COVERAGE Gesamtbewertung berücksichtigt ausstehende Validierungen; Signalqualität separat ausgewiesen.';
    expect(localizeText(text)).toBe('Original TESS photometry reanalysed. Local evidence is not a planet confirmation. SIGNAL_NOT_ESTABLISHED, PARTIAL_ARCHIVE_COVERAGE. The overall score accounts for pending validations; signal quality is reported separately.');
  });

  it('carries numbers into the translation', () => {
    setLanguage('fr', false);
    expect(localizeText('RV priority score 58/100 from distance, stellar type, radius, period and SNR.'))
      .toBe('Score de priorité VR 58/100 selon la distance, le type stellaire, le rayon, la période et le SNR.');
    setLanguage('de', false);
    expect(localizeText('TIC 610232: WAITING_DATA; Rank 14 → 14; Score 78.0 → 78.0; neue Sektoren S108'))
      .toBe('TIC 610232: WAITING_DATA; Rang 14 → 14; Score 78.0 → 78.0; neue Sektoren S108');
  });

  it('fixes German transliterations', () => {
    expect(localizeText('Offene Befunde der zusammengefuehrten Analysen pruefen.')).toBe('Offene Befunde der zusammengeführten Analysen prüfen.');
  });

  it('leaves no German in English and French and no English in German for the published data', () => {
    const texts = pipelineTexts();
    expect(texts.length).toBeGreaterThan(20);
    setLanguage('en', false);
    expect(texts.map(localizeText).filter((text) => GERMAN.test(text))).toEqual([]);
    setLanguage('fr', false);
    expect(texts.map(localizeText).filter((text) => GERMAN.test(text) || ENGLISH.test(text))).toEqual([]);
    setLanguage('de', false);
    expect(texts.map(localizeText).filter((text) => ENGLISH.test(text) || TRANSLITERATION.test(text))).toEqual([]);
  });
});
