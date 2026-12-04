import { tr } from '../i18n.js';
import { surveyCompletenessView, surveyFindsText, surveyProgressText } from '../logic/surveyDetections.js';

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

export function renderSurveyPanel() {
  const progress = document.getElementById('surveyProgress');
  if (!progress) return;
  const payload = surveyPayload || { detections: [] };
  progress.textContent = surveyProgressText(payload);
  const finds = document.getElementById('surveyFinds');
  if (finds) finds.textContent = surveyFindsText(payload);
  const completeness = document.getElementById('surveyCompleteness');
  if (completeness) completeness.innerHTML = surveyCompletenessHtml(completenessPayload);
}
