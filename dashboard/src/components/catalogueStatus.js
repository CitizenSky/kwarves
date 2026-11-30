import { escapeAnalysisText as esc } from './integratedAnalyses.js';

export function catalogueBadge(candidate) {
  const status = candidate?.catalogueStatus;
  if (!status || ['NO_MATCH', 'NOT_CHECKED'].includes(status)) return '';
  const names = (candidate.cataloguePlanetNames || []).join(', ');
  const tois = (candidate.catalogueToiIds || []).map((id) => `TOI ${id}`).join(', ');
  return `<span class="catalogue-badge">${esc(candidate.catalogueLabel)}${names || tois ? ` · ${esc(names || tois)}` : ''}</span>`;
}

export function renderCatalogueStatus(candidate) {
  const reference = candidate?.catalogueReference;
  if (!reference || ['NO_MATCH', 'NOT_CHECKED'].includes(reference.status)) return '';
  const toiNames = (reference.toiIds || []).map((id) => `TOI ${id}`).join(', ');
  return `<section class="vetting-progress-panel catalogue-panel">
    <strong>Katalogstatus und veröffentlichte Validierungen</strong>
    <p>${catalogueBadge(candidate)}${toiNames ? `<br>${esc(toiNames)}` : ''}</p>
    <p>Die lokale Prüfklasse und ihre Warnungen bewerten unsere Auswertung. Sie ersetzen den veröffentlichten Katalogstatus nicht.</p>
    ${reference.status === 'TOI_CANDIDATE' ? '<p>Ein TOI-Kandidat ist noch keine Planetenbestätigung.</p>' : ''}
    <small>Zuordnung über TIC und Periode (Toleranz 0,1 %). Kein neuer Bestätigungsnachweis.</small>
    ${(reference.validationReferences || []).map((r) => `<p><strong>Statistisch validiert:</strong> ${esc(r.method)} · <a href="${esc(r.url)}" target="_blank" rel="noopener noreferrer">${esc(r.authors)}: ${esc(r.title)}</a> · ${esc(r.location)}. Keine neue dynamische Massenbestätigung durch unser Projekt.</p>`).join('')}
    ${(reference.sources || []).map((source) => `<small>${esc(source.path)} · ${esc(source.updatedAt)}</small>`).join('')}
    <p><a href="https://exofop.ipac.caltech.edu/tess/target.php?id=${Number(candidate.tic)}" target="_blank" rel="noopener noreferrer">ExoFOP-Katalogeintrag zu TIC ${Number(candidate.tic)}</a></p>
  </section>`;
}
