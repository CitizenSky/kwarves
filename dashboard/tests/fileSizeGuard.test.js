import { describe, expect, it } from 'vitest';
import fs from 'node:fs';
import path from 'node:path';

// GitHub rejects any pushed file over 100 MB (and warns from 50 MB). This guard runs before every publication
// (pipeline stage and Pages deploy run the dashboard tests): a warning from 85 MB, a failing test from 95 MB, so a
// stage stops with "Dashboard-Tests fehlgeschlagen, nichts veröffentlicht" instead of a rejected push.
const REPO = path.resolve(path.dirname(new URL(import.meta.url).pathname), '../..');
const MB = 1e6;
export const WARN_BYTES = 85 * MB;
export const STOP_BYTES = 95 * MB;
const SKIP = new Set(['.git', 'node_modules', 'dist']);

export function largeFiles(root, minBytes) {
  const found = [];
  const walk = (dir) => {
    for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
      if (SKIP.has(entry.name)) continue;
      const full = path.join(dir, entry.name);
      if (entry.isDirectory()) walk(full);
      else if (entry.isFile()) {
        const size = fs.statSync(full).size;
        if (size >= minBytes) found.push({ file: path.relative(root, full), mb: Math.round(size / MB * 10) / 10 });
      }
    }
  };
  walk(root);
  return found.sort((a, b) => b.mb - a.mb);
}

describe('file size guard for GitHub', () => {
  it('keeps every repository file below 95 MB (GitHub limit 100 MB)', () => {
    const near = largeFiles(REPO, WARN_BYTES);
    for (const f of near) console.warn(`[kwarves] Datei nahe der GitHub-Grenze: ${f.file} ${f.mb} MB (Warnung ab 85 MB, Stopp ab 95 MB)`);
    expect(near.filter((f) => f.mb * MB >= STOP_BYTES)).toEqual([]);
  });

  it('finds large files and ignores dependencies', () => {
    const tmp = fs.mkdtempSync(path.join(fs.realpathSync('/tmp'), 'kwarves-size-'));
    fs.mkdirSync(path.join(tmp, 'node_modules'));
    fs.writeFileSync(path.join(tmp, 'node_modules', 'big.bin'), Buffer.alloc(2048));
    fs.writeFileSync(path.join(tmp, 'big.json'), Buffer.alloc(2048));
    fs.writeFileSync(path.join(tmp, 'small.json'), Buffer.alloc(10));
    expect(largeFiles(tmp, 1000).map((f) => f.file)).toEqual(['big.json']);
    fs.rmSync(tmp, { recursive: true, force: true });
  });
});
