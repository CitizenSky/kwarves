import { tr } from '../i18n.js';
import { surveyCompletenessView, surveyDetections, surveyProgressText, surveyRowView } from '../logic/surveyDetections.js';

const escape = (value) => String(value ?? '').replace(/[&<>"']/g, (char) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[char]));

let surveyPayload = null;
let completenessPayload = null;

export async function loadSurveyCompleteness(fetcher = (path) => fetch(path, { cache: 'no-cache' })) {
  try {
    const response = await fetcher('survey-completeness.json');
    completenessPayload = response.ok ? await response.json() : null;
  } catch {
    completenessPayload = null;
  }
  return completenessPayload;
}

export function surveyCompletenessHtml(summary) {
  const view = surveyCompletenessView(summary);
  if (!view.rows.length) return `<p class="mini">${escape(view.text)}</p>`;
  return `<p class="mini">${escape(view.text)}</p><div class="completed-archive-scroll"><table><thead><tr><th>${tr('Radius', 'Radius', 'Rayon')}</th>`
    + view.periods.map((p) => `<th>${escape(p)}</th>`).join('') + '</tr></thead><tbody>'
    + view.rows.map((row) => `<tr><td>${escape(row.label)}</td>${row.cells.map((c) => `<td>${escape(c)}</td>`).join('')}</tr>`).join('')
    + '</tbody></table></div>';
}

export async function loadSurveyDetections(fetcher = (path) => fetch(path, { cache: 'no-cache' })) {
  try {
    const response = await fetcher('survey-detections.json');
    surveyPayload = response.ok ? await response.json() : { detections: [] };
  } catch {
    surveyPayload = { detections: [] };
  }
  return surveyPayload;
}

export function surveyTableHtml(payload, query = '') {
  const rows = surveyDetections(payload, query).map(surveyRowView);
  if (!rows.length) {
    return `<tr><td colspan="10">${tr('Keine Survey-Funde.', 'No survey detections.', 'Aucune détection du relevé.')}</td></tr>`;
  }
  return rows.map((row) => `<tr${row.isHz ? ' class="survey-hz"' : ''}>`
    + `<td><a href="${escape(row.exofopUrl)}" target="_blank" rel="noopener noreferrer">TIC ${row.tic}</a></td>`
    + `<td><span class="pill ${escape(row.statusClass)}">${escape(row.status)}</span><br><small class="${row.isKnown ? 'survey-known' : 'survey-new'}">${escape(row.catalogText)}</small></td>`
    + `<td>${escape(row.evidenceText)}${row.rankText ? `<br><small>${escape(row.rankText)}</small>` : ''}</td>`
    + `<td>${escape(row.distanceText)}</td><td>${escape(row.periodText)}</td><td>${escape(row.radiusText)}</td>`
    + `<td>${escape(row.snrText)}</td><td>${escape(row.transitsText)}</td><td>${escape(row.hzText)}</td>`
    + `<td><small>${escape(row.flagsText || '-')}</small><br><small>${escape(row.gaiaText)}</small><br><small>${escape(row.rvText)}</small>`
    + `<br><small>${tr('Sektoren', 'Sectors', 'Secteurs')}: ${escape(row.sectorsText || '-')}</small></td></tr>`).join('');
}

export function renderSurveyPanel() {
  const body = document.getElementById('surveyRows');
  if (!body) return;
  const payload = surveyPayload || { detections: [] };
  const query = document.getElementById('globalSearch')?.value || '';
  const count = document.getElementById('surveyCount');
  if (count) count.textContent = String((payload.detections || []).length);
  const progress = document.getElementById('surveyProgress');
  if (progress) progress.textContent = surveyProgressText(payload);
  body.innerHTML = surveyTableHtml(payload, query);
  const completeness = document.getElementById('surveyCompleteness');
  if (completeness) completeness.innerHTML = surveyCompletenessHtml(completenessPayload);
}
