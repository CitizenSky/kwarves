import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import { HZ_DEEP_CREDENTIAL } from '../src/hzDeep/credential.js';
import { LABEL, STATUS, TEXT } from '../src/hzDeep/text.js';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const payload = JSON.parse(fs.readFileSync(path.join(root, 'data/hz-deep-search/targets.json'), 'utf8'));

describe('HZ Deep Search (experimental page)', () => {
  it('is marked experimental and keeps its own data separate from production', () => {
    expect(payload.mode).toBe('HZ_DEEP_SEARCH');
    expect(payload.experimental).toBe(true);
    expect(payload.targets.map((t) => t.tic)).toContain(243277719);
    const html = fs.readFileSync(path.join(root, 'hz-deep-search.html'), 'utf8');
    expect(html).toContain('data-t="badge"');
    expect(html).toContain('noindex');
  });

  it('copies the production assessment unchanged (comparison only)', () => {
    const summary = JSON.parse(fs.readFileSync(path.join(root, 'candidates-summary.json'), 'utf8'));
    for (const target of payload.targets) {
      const row = summary.candidates.find((c) => c.tic === target.tic);
      const detail = JSON.parse(fs.readFileSync(path.join(root, row.detailsPath), 'utf8'));
      for (const field of ['hz', 'period', 'snr', 'matrixStatus']) expect(target.production[field]).toEqual(detail[field]);
    }
  });

  it('has every text in German, English and French', () => {
    for (const table of [TEXT, STATUS, LABEL]) for (const variants of Object.values(table)) expect(variants).toHaveLength(3);
  });

  it('stores only a salted hash of the page password', () => {
    expect(HZ_DEEP_CREDENTIAL.hash).toMatch(/^[0-9a-f]{64}$/);
    expect(HZ_DEEP_CREDENTIAL.salt).toMatch(/^[0-9a-f]{32}$/);
    expect(HZ_DEEP_CREDENTIAL.iterations).toBeGreaterThanOrEqual(100000);
  });
});
