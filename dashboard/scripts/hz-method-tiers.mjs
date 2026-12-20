// Adds the method-based HZ tier (src/logic/hzMethodTier.js) to data/hz-deep-search/batch-vetting.json.
//   node scripts/hz-method-tiers.mjs
// Reads candidates-summary.json, candidate-details/, the pre-vetting rows written by
// special/deep_validation/batch_vet.py --publish and the manual method checks in
// data/hz-deep-search/method-checks.json. Read only for every production file; writes only batch-vetting.json.
import fs from 'node:fs';
import { hzScenarios, hzMethodTier } from '../src/logic/hzMethodTier.js';

const root = new URL('..', import.meta.url).pathname;
const vetPath = `${root}data/hz-deep-search/batch-vetting.json`;
const manualPath = `${root}data/hz-deep-search/method-checks.json`;
const payload = JSON.parse(fs.readFileSync(vetPath, 'utf8'));
const manual = new Map((fs.existsSync(manualPath) ? JSON.parse(fs.readFileSync(manualPath, 'utf8')).checks : []).map((c) => [String(c.tic), c]));
const summary = JSON.parse(fs.readFileSync(`${root}candidates-summary.json`, 'utf8'));
const byTic = new Map(summary.candidates.map((c) => [String(c.tic), c]));
const counts = {};
for (const row of payload.candidates) {
  const candidate = byTic.get(String(row.tic));
  if (!candidate) continue;
  let detail = {};
  try { detail = JSON.parse(fs.readFileSync(`${root}candidate-details/TIC_${row.tic}.json`, 'utf8')); } catch { /* checks stay open */ }
  const scenarios = hzScenarios(candidate, detail, row, manual.get(String(row.tic)) || null);
  const tier = hzMethodTier(scenarios, row);
  row.hzTier = tier.tier;
  row.hzScore = tier.score;
  row.scenarios = Object.fromEntries(Object.entries(scenarios).map(([k, s]) => [k, { state: s.state, basis: s.basis, missing: s.missing }]));
  counts[tier.tier] = (counts[tier.tier] || 0) + 1;
}
payload.methodTierNote = 'HZ-Stufe nach unabhängigen Methoden (Venner et al. 2026): S nur, wenn alle vier Fehlalarm-Szenarien ausgeschlossen sind; teilweise belegt zählt halb; widerlegt oder Vorprüfung auffällig → D. Die Lichtkurve kann nur aussortieren.';
payload.methodTierCounts = counts;
fs.writeFileSync(vetPath, JSON.stringify(payload, null, 1));
console.log('HZ method tiers', counts);
