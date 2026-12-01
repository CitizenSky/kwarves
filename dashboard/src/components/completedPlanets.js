import { data } from '../dataLoader.js';
import { completedPlanets } from '../logic/candidateLifecycle.js';
import { tr } from '../i18n.js';
const escape = (value) => String(value ?? '').replace(/[&<>"']/g, (char) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
export function renderCompletedPlanets() {
  const body = document.getElementById('completedPlanetRows');
  if (!body) return;
  const rows = completedPlanets(data.candidates || [], document.getElementById('globalSearch')?.value || '');
  document.getElementById('completedPlanetCount').textContent = rows.length;
  body.innerHTML = rows.map((c) => `<tr><td><button class="small-button" data-tic="${Number(c.tic)}" type="button">${escape((c.cataloguePlanetNames || []).join(', ') || `TIC ${c.tic}`)}</button><br><small>TIC ${Number(c.tic)}</small></td><td><span class="pill darkgreen">100 · ${tr('abgeschlossen', 'closed', 'clôturé')}</span></td><td>${Number(c.period).toFixed(4)} d</td></tr>`).join('') || `<tr><td colspan="3">${tr('Keine passenden abgeschlossenen Planeten.', 'No matching closed planets.', 'Aucune planète clôturée correspondante.')}</td></tr>`;
}
