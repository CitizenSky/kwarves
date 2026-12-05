import { data } from '../dataLoader.js';
import { archivedFalsePositives, completedPlanets } from '../logic/candidateLifecycle.js';
import { tr } from '../i18n.js';
const escape = (value) => String(value ?? '').replace(/[&<>"']/g, (char) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
export function renderCompletedPlanets() {
  const body = document.getElementById('completedPlanetRows');
  if (!body) return;
  const rows = completedPlanets(data.candidates || [], document.getElementById('globalSearch')?.value || '');
  document.getElementById('completedPlanetCount').textContent = rows.length;
  body.innerHTML = rows.map((c) => `<tr><td><button class="small-button" data-tic="${Number(c.tic)}" type="button">${escape((c.cataloguePlanetNames || []).join(', ') || `TIC ${c.tic}`)}</button><br><small>TIC ${Number(c.tic)}</small></td><td><span class="pill darkgreen">100 · ${tr('abgeschlossen', 'closed', 'clôturé')}</span></td><td>${Number(c.period).toFixed(4)} d</td></tr>`).join('') || `<tr><td colspan="3">${tr('Keine passenden abgeschlossenen Planeten.', 'No matching closed planets.', 'Aucune planète clôturée correspondante.')}</td></tr>`;
}

const CAUSE = {
  CONTACT_BINARY_LIKELY: ['Vermutlich Kontaktdoppelstern', 'Probably a contact binary', 'Probablement une binaire à contact'],
  CONTACT_BINARY_LIKELY_NEIGHBOUR: ['Kontaktdoppelstern, vermutlich Nachbarstern', 'Contact binary, probably a neighbouring star', 'Binaire à contact, probablement une étoile voisine'],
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
