import { data } from '../dataLoader.js';
import { archivedFalsePositives, completedPlanets } from '../logic/candidateLifecycle.js';
import { tr } from '../i18n.js';
import { setReferenceTics } from '../logic/tierPlacement.js';
import { provenanceOf, referenceEvidence } from '../logic/toiCrossmatch.js';
const escape = (value) => String(value ?? '').replace(/[&<>"']/g, (char) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
export function renderCompletedPlanets() {
  const body = document.getElementById('completedPlanetRows');
  if (!body) return;
  const rows = completedPlanets(data.candidates || [], document.getElementById('globalSearch')?.value || '');
  document.getElementById('completedPlanetCount').textContent = rows.length;
  body.innerHTML = rows.map((c) => `<tr><td><button class="small-button" data-tic="${Number(c.tic)}" type="button">${escape((c.cataloguePlanetNames || []).join(', ') || `TIC ${c.tic}`)}</button><br><small>TIC ${Number(c.tic)}</small></td><td><span class="pill darkgreen">${tr('bestätigt laut NASA-Exoplanetenarchiv', 'confirmed per NASA Exoplanet Archive', 'confirmé selon le NASA Exoplanet Archive')}</span></td><td>${Number(c.period).toFixed(4)} d</td></tr>`).join('') || `<tr><td colspan="3">${tr('Keine passenden abgeschlossenen Planeten.', 'No matching closed planets.', 'Aucune planète clôturée correspondante.')}</td></tr>`;
}

const CAUSE = {
  CONTACT_BINARY_LIKELY: ['Vermutlich Kontaktdoppelstern', 'Probably a contact binary', 'Probablement une binaire à contact'],
  CONTACT_BINARY_LIKELY_NEIGHBOUR: ['Kontaktdoppelstern, vermutlich Nachbarstern', 'Contact binary, probably a neighbouring star', 'Binaire à contact, probablement une étoile voisine'],
  // taken over from the TESS team (TOI disposition FP/FA), not checked by us
  TOI_FALSE_POSITIVE: ['Fehlalarm laut TESS-Team, nicht selbst geprüft', 'False alarm per TESS team, not checked by us', 'Fausse alerte selon l’équipe TESS, non vérifiée par nous'],
  KNOWN_TOI_TRANSIT: ['Eigene Prüfung: Transit eines bekannten TOI', 'Own check: transit of a known TOI', 'Vérification propre : transit d’un TOI connu'],
};
function falsePositiveReason(c) {
  const verdict = c.manualVerdict || {};
  if (CAUSE[verdict.cause]) return tr(...CAUSE[verdict.cause]);
  if (c.candidateAssessment?.basis === 'CATALOGUE_FALSE_POSITIVE') return tr('Im Katalog als Fehlalarm geführt', 'Listed as false positive in the catalogue', 'Faux positif selon le catalogue');
  return tr('Manuelle Prüfung: kein Planet', 'Manual check: not a planet', 'Vérification manuelle : pas une planète');
}
export function renderFalsePositiveArchive() {
  const body = document.getElementById('falsePositiveRows');
  if (!body) return;
  const rows = archivedFalsePositives(data.candidates || [], document.getElementById('globalSearch')?.value || '');
  document.getElementById('falsePositiveCount').textContent = rows.length;
  body.innerHTML = rows.map((c) => `<tr><td><button class="small-button" data-tic="${Number(c.tic)}" type="button">TIC ${Number(c.tic)}</button></td><td><span class="pill red">0 · ${escape(falsePositiveReason(c))}</span></td><td>${Number(c.signalPeriodDays ?? c.period).toFixed(4)} d</td></tr>`).join('') || `<tr><td colspan="3">${tr('Keine archivierten Fehlalarme.', 'No archived false positives.', 'Aucun faux positif archivé.')}</td></tr>`;
}

// Reference candidates (dashboard/data/reference-candidates.json): known TESS candidates the owner keeps as a
// comparison for other HZ candidates. Shown under the confirmed archive but marked "not confirmed"; the candidate
// itself stays active with its own evidence.
let references = null;
export async function loadReferenceCandidates() {
  try {
    const response = await fetch(`./reference-candidates.json?v=${Date.now()}`);
    references = response.ok ? (await response.json()).candidates || [] : [];
  } catch { references = []; }
  setReferenceTics(references);
  renderReferenceCandidates();
}
export function renderReferenceCandidates() {
  const body = document.getElementById('referenceRows');
  if (!body || !references) return;
  const byTic = new Map((data.candidates || []).map((c) => [Number(c.tic), c]));
  document.getElementById('referenceCount').textContent = references.length;
  body.innerHTML = references.map((r) => {
    const c = byTic.get(Number(r.tic)) || {};
    // our own signal of the star may be archived (e.g. a wrong period); then its evidence says nothing about the reference
    const source = provenanceOf(r.tic);
    const evidence = referenceEvidence(r.tic, c);
    const period = r.periodDays ?? (c.period ? c.signalPeriodDays ?? c.period : null);
    const sourceLine = source ? `<br><small class="reference-source ${source.own ? 'own' : 'exofop'}">${escape(source.text)}</small>` : '';
    return `<tr><td><button class="small-button" data-select-tic="${Number(r.tic)}" type="button">${escape(r.name)}</button><br><small>TIC ${Number(r.tic)} · <a href="${escape(r.link)}" target="_blank" rel="noopener noreferrer">ExoFOP</a></small></td>
      <td><span class="reference-badge">${escape(tr(...r.status))} · E ${evidence}</span></td>
      <td>${period ? Number(period).toFixed(4) + ' d' : '–'}${sourceLine}</td></tr>
      <tr class="reference-reason"><td colspan="3">${escape(tr(...r.reason))}</td></tr>`;
  }).join('') || `<tr><td colspan="3">${tr('Keine Referenz-Kandidaten.', 'No reference candidates.', 'Aucun candidat de référence.')}</td></tr>`;
}
