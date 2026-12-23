import { readFileSync, readdirSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { PRIVACY_HTML } from '../src/privacyText.js';

const read = (path) => readFileSync(new URL(path, import.meta.url), 'utf8');
const flat = (html) => html.replace(/\s+/g, ' ').replace(/> </g, '><').trim();

describe('self-hosted scripts', () => {
  it('loads no script, style or image from another host', () => {
    for (const page of ['../index.src.html', '../index.html', '../hz-deep-search.html', '../../index.html']) {
      const html = read(page);
      expect(html).not.toMatch(/<(script|img|iframe|source)\b[^>]*\bsrc(set)?="(https?:)?\/\//i);
      expect(html).not.toMatch(/<link\b[^>]*rel="(stylesheet|preconnect|preload|modulepreload|icon)"[^>]*href="(https?:)?\/\//i);
    }
    expect(read('../src/state.js')).not.toContain('gc.zgo.at');
    for (const css of ['../src/styles/main.css', '../src/hzDeep/hzDeep.css']) expect(read(css)).not.toMatch(/(url\(|@import)\s*["']?(https?:)?\/\//i);
  });

  it('references vendor files that exist and match their documented checksum', () => {
    const used = [...`${read('../index.src.html')}${read('../src/state.js')}`.matchAll(/\.\/vendor\/([\w.-]+\.js)/g)].map((m) => m[1]);
    const files = readdirSync(new URL('../vendor/', import.meta.url)).filter((name) => name.endsWith('.js'));
    expect([...new Set(used)].sort()).toEqual(files.sort());
    const readme = read('../vendor/README.md');
    for (const file of files) {
      const hash = createHash('sha256').update(readFileSync(new URL(`../vendor/${file}`, import.meta.url))).digest('hex');
      expect(readme).toContain(`${hash}  ${file}`);
    }
  });
});

describe('privacy notice', () => {
  it('is the same in the static page and in the German translation', () => {
    const section = read('../index.src.html').match(/id="privacySection">([\s\S]*?)<\/article>/)[1];
    expect(flat(section)).toBe(flat(PRIVACY_HTML.de));
  });

  it('has the same sections and contact in every language', () => {
    const count = (html) => html.match(/<p>/g).length;
    for (const lang of ['de', 'en', 'fr']) {
      expect(count(PRIVACY_HTML[lang])).toBe(count(PRIVACY_HTML.de));
      for (const text of ['Konrad Gottschalk', 'mailto:astroproject725@gmail.com', 'GitHub', 'GoatCounter', 'TDDDG']) {
        expect(PRIVACY_HTML[lang]).toContain(text);
      }
    }
  });
});
