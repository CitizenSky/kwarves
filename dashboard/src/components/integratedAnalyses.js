const LABELS = {
  level2: 'Level 2 / Signalform', level5: 'Level 5 / Einzeltransits',
  level4: 'Level 4', evidence: 'Evidenzprüfung', gp_bic: 'GP-/BIC-Modellvergleich',
  full_fits: 'Ergänzende FITS-Prüfung', tls_artifact: 'TLS-/Artefaktprüfung',
  ttv: 'Transitzeitvariationen', spc_assessment: 'SPC-Einzelfallprüfung', special_reports: 'Historische Spezialberichte',
  focused_followup: 'Gezielte Prüfung der Originalprodukte'
};
const STATUS = { CURRENT: 'Aktuell', STALE: 'Veraltet / ausgeschlossen', NOT_COMPUTED: 'Nicht berechnet' };

export function escapeAnalysisText(value) {
  return String(value ?? '').replace(/[&<>"']/g, (character) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[character]));
}

export function renderFocusedFollowup(candidate) {
  const source = candidate?.analysisIntegration?.sources?.focused_followup;
  if (source?.status !== 'CURRENT') return '';
  const metrics = source.metrics || {};
  const esc = escapeAnalysisText;
  const plots = (metrics.plot_files || []).filter((path) => /^lightcurves\/TIC_\d+_focus_event_\d+\.png$/.test(path));
  return `<section class="vetting-progress-panel"><strong>Vertiefte Prüfung der Originaldaten</strong>
    <p>${esc(metrics.interpretation_de)}</p>
    <p>Radius und habitable Zone gelten nur unter der Annahme, dass das Signal ein Planet ist und die angenommene Periode stimmt.</p>
    <p>${esc(metrics.product_count)} Archivprodukte verglichen · ${esc(metrics.single_event_injection_count)} künstliche Einzelereignisse geprüft. Dieser Empfindlichkeitstest bestätigt keine Umlaufperiode.</p>
    ${plots.map((path, index) => `<a href="${esc(path)}" target="_blank" rel="noopener noreferrer">Originaldaten-Vergleich ${index + 1}</a>`).join(' · ')}
  </section>`;
}

export function renderIntegratedAnalyses(candidate) {
  const analysis = candidate?.analysisIntegration;
  if (!analysis?.sources) return '';
  const esc = escapeAnalysisText;
  const current = Object.values(analysis.sources).filter((source) => source.status === 'CURRENT').length;
  return `<section class="vetting-progress-panel integrated-analyses">
    <details><summary><strong>Zusammengeführte Analysen</strong> · ${current} aktuelle Quellen · ${analysis.reviewRequired ? 'Nachprüfung erforderlich' : 'keine zusätzlichen Widersprüche'}</summary>
    <p>Matrix, Tabelle und Detailansicht verwenden dieselbe Bewertung. Die einzelnen Methodenscores bleiben getrennt; ein hoher Zusatzscore ersetzt keine offenen Befunde.</p>
    <div class="vetting-progress-grid">${Object.entries(analysis.sources).map(([name, source]) => {
      const state = source.status !== 'CURRENT' || source.effect === 'SUPPLEMENTARY_ONLY' ? 'locked' : source.effect === 'REVIEW_REQUIRED' ? 'review' : 'pass';
      const metrics = Object.entries(source.metrics || {}).filter(([, value]) => value !== null && value !== undefined && value !== '')
        .map(([key, value]) => `${key}: ${typeof value === 'object' ? JSON.stringify(value) : value}`).join(' · ');
      return `<article class="vetting-step status-${state}"><strong>${esc(LABELS[name] || name)}</strong>
        <span>${esc(STATUS[source.status] || source.status)}</span>
        <small>${esc({ REVIEW_REQUIRED: 'Nachprüfung erforderlich', BASE_SCORE_INPUT: 'Teil der Kernbewertung', SUPPLEMENTARY_ONLY: 'Nur ergänzender Bericht', TIMING_REVIEW_ONLY: 'Zeitmessung; keine automatische Ablehnung' }[source.effect] || 'Separater Methodenbefund')}</small>
        <p>${esc(source.result || '')}</p><p>${esc(metrics)}</p>
        ${(source.flags || []).length ? `<p>${esc(source.flags.join(' · '))}</p>` : ''}
        ${source.path ? `<small>${esc(source.path)}<br>${esc(source.updatedAt)}</small>` : ''}</article>`;
    }).join('')}</div>
    ${(analysis.notes || []).length ? `<p>${esc(analysis.notes.join(' · '))}</p>` : ''}
    </details></section>`;
}
