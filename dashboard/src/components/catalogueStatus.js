import { escapeAnalysisText as esc } from './integratedAnalyses.js';
import { tr } from '../i18n.js';
import { localizeText } from '../logic/displayText.js';

export function catalogueBadge(candidate) {
  const status = candidate?.catalogueStatus;
  if (!status || ['NO_MATCH', 'NOT_CHECKED'].includes(status)) return '';
  const names = (candidate.cataloguePlanetNames || []).join(', ');
  const tois = (candidate.catalogueToiIds || []).map((id) => `TOI ${id}`).join(', ');
  return `<span class="catalogue-badge">${esc(localizeText(candidate.catalogueLabel))}${names || tois ? ` · ${esc(names || tois)}` : ''}</span>`;
}

export function renderCatalogueStatus(candidate) {
  const reference = candidate?.catalogueReference;
  if (!reference || ['NO_MATCH', 'NOT_CHECKED'].includes(reference.status)) return '';
  const toiNames = (reference.toiIds || []).map((id) => `TOI ${id}`).join(', ');
  return `<section class="vetting-progress-panel catalogue-panel">
    <strong>${tr('Katalogstatus und veröffentlichte Validierungen', 'Catalogue status and published validations', 'Statut catalogue et validations publiées')}</strong>
    <p>${catalogueBadge(candidate)}${toiNames ? `<br>${esc(toiNames)}` : ''}</p>
    <p>${tr('Die lokale Prüfklasse und ihre Warnungen bewerten unsere Auswertung. Sie ersetzen den veröffentlichten Katalogstatus nicht.', 'The local review class and its warnings assess our own analysis. They do not replace the published catalogue status.', 'La classe de contrôle locale et ses avertissements évaluent notre propre analyse. Ils ne remplacent pas le statut catalogue publié.')}</p>
    ${reference.status === 'TOI_CANDIDATE' ? `<p>${tr('Ein TOI-Kandidat ist noch keine Planetenbestätigung.', 'A TOI candidate is not yet a confirmed planet.', 'Un candidat TOI n’est pas encore une planète confirmée.')}</p>` : ''}
    <small>${tr('Zuordnung über TIC und Periode (Toleranz 0,1 %). Kein neuer Bestätigungsnachweis.', 'Matched by TIC and period (0.1 % tolerance). Not a new confirmation.', 'Association par TIC et période (tolérance 0,1 %). Pas une nouvelle confirmation.')}</small>
    ${(reference.validationReferences || []).map((r) => `<p><strong>${tr('Statistisch validiert', 'Statistically validated', 'Validé statistiquement')}:</strong> ${esc(r.method)} · <a href="${esc(r.url)}" target="_blank" rel="noopener noreferrer">${esc(r.authors)}: ${esc(r.title)}</a> · ${esc(r.location)}. ${tr('Keine neue dynamische Massenbestätigung durch unser Projekt.', 'No new dynamical mass confirmation by our project.', 'Aucune nouvelle confirmation dynamique de masse par notre projet.')}</p>`).join('')}
    ${(reference.sources || []).map((source) => `<small>${esc(source.path)} · ${esc(source.updatedAt)}</small>`).join('')}
    <p><a href="https://exofop.ipac.caltech.edu/tess/target.php?id=${Number(candidate.tic)}" target="_blank" rel="noopener noreferrer">${tr('ExoFOP-Katalogeintrag zu TIC', 'ExoFOP catalogue entry for TIC', 'Fiche catalogue ExoFOP pour TIC')} ${Number(candidate.tic)}</a></p>
  </section>`;
}
