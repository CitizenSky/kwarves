import { tr } from '../i18n.js';

// Short periods collect many transits per 27-day TESS sector and therefore more points; a ranking
// within the period class keeps the best long-period candidates (towards the habitable zone) visible.
export const PERIOD_CLASSES = [
  { id: 'ultra', max: 1, label: () => tr('unter 1 Tag', 'below 1 day', 'de moins d’un jour') },
  { id: 'short', max: 10, label: () => tr('von 1 bis 10 Tagen', '1 to 10 days', 'de 1 à 10 jours') },
  { id: 'medium', max: 100, label: () => tr('von 10 bis 100 Tagen', '10 to 100 days', 'de 10 à 100 jours') },
  { id: 'long', max: Infinity, label: () => tr('über 100 Tagen', 'above 100 days', 'de plus de 100 jours') }
];

export function periodClass(candidate) {
  const period = Number(candidate?.signalPeriodDays ?? candidate?.period);
  if (!Number.isFinite(period) || period <= 0) return null;
  return PERIOD_CLASSES.find((item) => period < item.max) || null;
}

const ranked = (candidate) => candidate?.investigationStatus === 'ACTIVE' && ['yellow', 'green'].includes(candidate?.color);

let cache = { source: null, byTic: new Map() };

function ranking(candidates) {
  if (cache.source === candidates) return cache.byTic;
  const groups = new Map();
  for (const candidate of candidates || []) {
    const cls = ranked(candidate) && periodClass(candidate);
    if (!cls) continue;
    if (!groups.has(cls.id)) groups.set(cls.id, []);
    groups.get(cls.id).push(candidate);
  }
  const byTic = new Map();
  for (const [id, list] of groups) {
    list.sort((a, b) => (Number(b.evidenceScore) || 0) - (Number(a.evidenceScore) || 0) || Number(a.tic) - Number(b.tic));
    list.forEach((candidate, index) => byTic.set(Number(candidate.tic), { rank: index + 1, total: list.length, cls: PERIOD_CLASSES.find((c) => c.id === id) }));
  }
  cache = { source: candidates, byTic };
  return byTic;
}

// Place of a yellow or green active candidate among those of its period class, by overall score.
export function periodClassRank(candidate, candidates) {
  return ranking(candidates).get(Number(candidate?.tic)) || null;
}

export function periodClassText(candidate, candidates) {
  const r = periodClassRank(candidate, candidates);
  if (!r) return '';
  const label = r.cls.label();
  return tr(`Platz ${r.rank} von ${r.total} bei Perioden ${label} (gelbe und grüne Kandidaten, nach Gesamtbewertung)`,
    `Rank ${r.rank} of ${r.total} for periods ${label} (yellow and green candidates, by overall score)`,
    `Rang ${r.rank} sur ${r.total} pour les périodes ${label} (candidats jaunes et verts, selon l’évaluation globale)`);
}

export function periodClassShort(candidate, candidates) {
  const r = periodClassRank(candidate, candidates);
  if (!r) return '';
  return tr(`Platz ${r.rank}/${r.total} · ${r.cls.label()}`, `Rank ${r.rank}/${r.total} · ${r.cls.label()}`, `Rang ${r.rank}/${r.total} · ${r.cls.label()}`);
}
