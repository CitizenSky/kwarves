const LABELS = {
  level2: 'Level 2 / Signalform', level5: 'Level 5 / Einzeltransits',
  level4: 'Level 4', evidence: 'Evidenzprüfung', gp_bic: 'GP-/BIC-Modellvergleich',
  full_fits: 'Ergänzende FITS-Prüfung', tls_artifact: 'TLS-/Artefaktprüfung',
  ttv: 'Transitzeitvariationen', spc_assessment: 'SPC-Einzelfallprüfung', special_reports: 'Historische Spezialberichte',
  focused_followup: 'Gezielte Prüfung der Originalprodukte',
  gaia_dr3: 'Gaia DR3 / Astrometrie und Begleiter',
  hz_followup: 'HZ-Nachprüfung / Pixel, HGCA und HARPS',
  hz_deep: 'Vertiefte HZ-Prüfung / PRF, Perioden und Empfindlichkeit',
  gaia_companion: 'Gaia-Begleiter / Massen, TESS und HARPS',
  native_v3: 'Neue Originaldaten-Auswertung / Version 3'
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

export function renderNativeReview(candidate) {
  const source = candidate?.analysisIntegration?.sources?.native_v3;
  if (source?.status !== 'CURRENT') return '';
  const m = source.metrics || {};
  const esc = escapeAnalysisText;
  if (candidate.investigationStatus === 'COMPLETED_CONFIRMED') return `<section class="vetting-progress-panel completed-archive"><strong>Bestätigter Planet · abgeschlossen · 100 Evidenz</strong><p>Das bestätigte Signal wurde anhand von TIC und Periode zugeordnet. Keine weitere Kandidatenuntersuchung. Der Wert 100 kennzeichnet den bestätigten Archivstatus, keine neue lokale Wahrscheinlichkeitsberechnung.</p><p>Die folgenden Messdaten und Lichtkurven sind historische Ergebnisse. Sie begrenzen den bestätigten Archivstatus nicht.</p><a href="lightcurves/v3_TIC_${Number(candidate.tic)}_lightcurve.png" target="_blank" rel="noopener noreferrer">Archivierte Lichtkurve öffnen</a></section>`;
  const a = candidate.candidateAssessment;
  const labels = { signal: 'Signalstärke', repeated_events: 'Wiederholte Ereignisse', native_data: 'Originaldaten', sap_pdc: 'SAP/PDCSAP vorhanden', odd_even: 'Odd/Even', secondary: 'Secondary-Prüfung', depth_consistency: 'Tiefen mit Unsicherheiten' };
  return `<section class="vetting-progress-panel"><strong>Neue Auswertung ${esc(m.version)} · originale TESS-Photometrie</strong>
    ${a ? `<p><strong>Gesamtbewertung: ${esc(a.score)}/100 Punkte · Validierung ausstehend</strong>. Signalprüfung: ${esc(a.signalPoints)}/60 · abgeschlossene Validierungen: ${esc(a.validationPoints)}/40. Keine Planetenwahrscheinlichkeit.</p>
    <p>Reiner lokaler Signal-Score: ${esc(m.evidence_score)}/100. Nach Berücksichtigung offener Signalhinweise: ${esc(a.screenedSignalScore)}/100. Fehlende Prüfungen erhalten keine Validierungspunkte.</p>
    <ul><li>Transitform: noch nicht validiert</li><li>Quellenzuordnung / Nachbarsterne: noch nicht validiert</li><li>Aktivität und Instrumenteneffekte: noch nicht unabhängig ausgeschlossen</li><li>Wiederholung in mindestens zwei Sektoren: ${a.validations.sector_repeatability.status === 'PASS' ? 'nachgewiesen (mindestens zwei Ereignisse je Sektor)' : 'noch nicht ausreichend belegt'}</li></ul>
    ${a.reviewFlags.includes('SECONDARY_DIP_REQUIRES_REVIEW') ? `<p><strong>Mögliche zusätzliche Verdunkelung prüfen:</strong> maximaler diagnostischer SNR ${esc(Number(a.secondaryMaxDiagnosticSnr).toFixed(2))}. Die Prüfschwelle 3 ist kein Entdeckungsnachweis und berücksichtigt keine kalibrierte Fehlalarmwahrscheinlichkeit.</p>` : ''}` : ''}
    <p>Der Signal-Score allein bestätigt keinen Planeten. Katalogstatus und lokale Wiedererkennung bleiben getrennt.</p>
    <p>${esc(m.covered_events)} ausreichend abgedeckte Ereignisse · ${esc(m.detected_events)} mit diagnostischem SNR ≥ 3 · ${esc((m.products || []).length)} native Sektoren.</p>
    <p>${m.native_coverage_status === 'PARTIAL_ARCHIVE_COVERAGE' ? 'Weitere bekannte Beobachtungssektoren sind in diesem Originaldatenlauf nicht vollständig enthalten.' : 'Die bekannten Sektoren sind durch diesen Originaldatenlauf abgedeckt.'} Die Periodensuche verfeinert die vorhandene lokale Hypothese; sie ist keine vollständige blinde Suche.</p>
    <details><summary>Punkte und Messverfahren</summary><ul>${Object.entries(m.score_components || {}).map(([key, value]) => `<li>${esc(labels[key] || key)}: ${esc(value)}</li>`).join('')}</ul>
    <p>Keine Entfernung negativer Transitabsenkungen. Zeitbasierte Trendfenster, signierte Tiefen, beidseitige Referenzdaten und Fehlerbalken. SAP und PDCSAP sind korreliert und gelten nicht als unabhängige Nachweise.</p></details>
    <p>Quellenmischung, Aktivität und physikalische Planeteninterpretation erfordern weitere Validierung. Radius und habitable Zone setzen voraus, dass das Signal planetar ist und zum Zielstern gehört. Historische Auswertungen aus der alten Verarbeitung sind als veraltet ausgeschlossen.</p>
    <p><a href="lightcurves/v3_TIC_${esc(candidate.tic)}_lightcurve.png" target="_blank" rel="noopener noreferrer">Lichtkurve und Phasenfaltung in voller Größe öffnen</a> · <a href="lightcurves/v3_TIC_${esc(candidate.tic)}_events.svg" target="_blank" rel="noopener noreferrer">Einzelne Transittiefen mit Fehlerbalken</a></p>
    <p><a href="reassessment-v3-run.json" download>Gesamtlauf und Vorher/Nachher-Werte</a> · <a href="https://github.com/CitizenSky/kwarves/actions/workflows/monthly-quality.yml" target="_blank" rel="noopener noreferrer">Monatliche Qualitätskontrolle</a></p>
  </section>`;
}

export function renderGaiaDr3Review(candidate) {
  const source = candidate?.analysisIntegration?.sources?.gaia_dr3;
  if (source?.status !== 'CURRENT') return '';
  const m = source.metrics || {};
  const esc = escapeAnalysisText;
  const fmt = (value, digits = 3) => Number.isFinite(value) ? value.toFixed(digits) : '—';
  return `<section class="vetting-progress-panel"><strong>Gaia DR3 · Prüfung auf Sternwackeln</strong>
    <p>${esc(m.interpretation_de)}</p>
    ${m.planet_multiplicity_status ? '<p><strong>Mehrere Planeten: mit diesen DR3-Katalogdaten nicht bestimmbar.</strong> Auffällige Astrometrie erfordert eine Prüfung auf Begleitsterne und Messprobleme sowie ergänzende Bahn- oder Radialgeschwindigkeitsdaten.</p>' : ''}
    <p>RUWE: <strong>${fmt(m.ruwe)}</strong> · astrometrische Zusatzstreuung: <strong>${fmt(m.astrometric_excess_noise_mas)} mas</strong> · formale Signifikanz D: ${fmt(m.astrometric_excess_noise_significance, 2)}.</p>
    <p>Begleitertabellen: ${m.nss_query_complete ? 'alle vier erfolgreich geprüft' : 'Abfrage unvollständig'} · veröffentlichte Lösungen: ${m.nss_query_complete ? esc(Object.values(m.nss_rows || {}).filter(Number.isFinite).reduce((sum, n) => sum + n, 0)) : 'nicht vollständig geklärt'}.</p>
    ${m.planet_multiplicity_status ? '<p><a href="gaia-astrometry-summary.csv" download>Gaia-Prüfung aller Kandidaten (CSV)</a></p>' : ''}
    ${(m.nss_solutions || []).length ? `<p>${m.nss_solutions.map((s) => `${esc(s.solution_type)}: ${fmt(s.period_days, 5)} Tage`).join(' · ')}. Mehrere Lösungen bedeuten nicht automatisch mehrere Begleiter. SB2 bezeichnet ein Doppelsternspektrum mit Linien beider Sterne; eine Katalogperiode ist dem TESS-Signal nicht automatisch zugeordnet.</p>` : ''}
    ${m.association ? `<p>Offizielle eindeutige Gaia-Zuordnung: DR2 ${esc(m.association.original_source_id)} → DR3 ${esc(m.association.resolved_source_id)}.</p>` : ''}
    <p>Radialgeschwindigkeit: ${fmt(m.radial_velocity_kms)} km/s · Konstantheitsprüfung p = ${fmt(m.rv_chisq_pvalue)}. Die mittlere Geschwindigkeit ist keine Wackelamplitude.</p>
    <p>${esc(m.limitations_de)}</p>
    <small>Gaia DR3 ${esc(m.source_id)} · ${esc(m.data_origin)} · Abfrage ${esc(m.retrieved_at_utc)}</small>
  </section>`;
}

export function renderGaiaCompanionReview(candidate) {
  const source = candidate?.analysisIntegration?.sources?.gaia_companion;
  if (source?.status !== 'CURRENT') return '';
  const m = source.metrics || {};
  const esc = escapeAnalysisText;
  const fmt = (value) => value !== null && value !== undefined && value !== '' && Number.isFinite(Number(value)) ? Number(value).toFixed(4) : '—';
  const rv = m.rv || {};
  const verified = rv.identity_status === 'EXACT_GAIA_SIMBAD_ALIAS_VERIFIED';
  return `<section class="vetting-progress-panel"><strong>Gaia-Begleiter · Massen, TESS und HARPS</strong>
    <p>${esc(m.interpretation_de)}</p>
    ${(m.mass_models || []).length ? `<ul>${m.mass_models.map((r) => `<li>${esc(r.combination_method)} · M2: ${fmt(r.m2)} · unten: ${fmt(r.m2_lower)} · oben: ${fmt(r.m2_upper)} Sonnenmassen (modellabhängig).</li>`).join('')}</ul>` : '<p>Keine Begleitermasse in der geprüften Gaia-Tabelle veröffentlicht.</p>'}
    <p>TESS-Periode: ${fmt(m.tess_period_days)} Tage · vorhandener Timing-Befund: ${esc(m.ttv_status)}. Ein TTV-Flag bestätigt keine weiteren Planeten.</p>
    <p>HARPS: ${esc(rv.measurement_count ?? 0)} Katalogmessungen · ${verified ? 'Gaia-Kennung und SIMBAD-Alias eindeutig abgeglichen' : rv.measurement_count ? 'Quellenzuordnung noch zu prüfen' : rv.archive_status === 'QUERY_UNAVAILABLE' ? 'Archivabfrage nicht verfügbar' : 'kein Treffer im geprüften Katalog'}.</p>
    ${verified ? `<p>${esc(rv.valid_rv_count ?? 0)} verschiedene auswertbare Aufnahmen · ${fmt(rv.baseline_days)} Tage Zeitspanne · RV-Spannweite: ${fmt(rv.rv_peak_to_peak_kms)} km/s. Diese Spannweite ist keine planetare Bahnamplitude.${rv.ccf_width_above_30_kms ? ' Auffällig breite Korrelationsprofile: Spektren und RV-Qualität prüfen.' : ''}</p>` : ''}
    <p><strong>Kein Mehrplanetensystem durch diese Prüfung nachgewiesen.</strong> ${esc(m.limitations_de)}</p>
    <p>${esc(m.next_step_de)}</p>
    <p><a href="gaia-companion-summary.csv" download>Vergleich aller 157 Begleiterfälle (CSV)</a> · <a href="lightcurves/gaia_companion_harps_review.png" target="_blank" rel="noopener noreferrer">HARPS-Messreihen ansehen</a></p>
  </section>`;
}

export function renderHzFollowup(candidate) {
  const source = candidate?.analysisIntegration?.sources?.hz_followup;
  if (source?.status !== 'CURRENT') return '';
  const m = source.metrics || {};
  const esc = escapeAnalysisText;
  const hgca = m.hgca || {};
  const harps = m.harps || {};
  const plots = (m.plot_files || []).filter((path) => /^lightcurves\/TIC_\d+_hz_pixel_\d+\.png$/.test(path));
  const hgcaText = hgca.status === 'HGCA_ACCELERATION_REVIEW'
    ? 'Beschleunigungshinweis im kalibrierten Hipparcos–Gaia-Katalog; bekannte Begleiter und perspektivische Effekte im Kontext prüfen.'
    : hgca.status === 'HGCA_MATCH_NO_STRONG_ACCELERATION_FLAG'
      ? 'Katalogtreffer ohne starken Beschleunigungshinweis in dieser Prüfung.'
      : hgca.status === 'NO_MATCH_IN_HGCA_EDR3' ? 'Kein Treffer im HGCA-Katalog; keine Beschleunigungsgrenze abgeleitet.' : 'HGCA-Prüfung nicht vollständig verfügbar.';
  return `<section class="vetting-progress-panel"><strong>HZ-Nachprüfung · eigene Pixelphotometrie und Zusatzkataloge</strong>
    <p>${esc(m.interpretation_de)}</p>
    <p>FFI-Abschnitte: ${esc(m.pixel_sectors_audited)} von ${esc(m.pixel_sectors_available)} ausgewertet · vorhergesagte Ereignisse: ${esc(m.covered_events)} · ausreichend abgedeckt: ${esc(m.usable_events)} · mit diagnostischem SNR ≥ 3: ${esc(m.detected_events)}.</p>
    <p>Ereigniszählung aus der Referenzblende mit 1,5 Pixel Radius, Hintergrundabzug und Trendkorrektur mit 2-Tage-Fenster; zusätzlich wurden andere Blenden und Trendfenster geprüft.</p>
    <p>Native Archivlichtkurven: ${esc(m.native_products_audited)} Produkte geprüft · SAP/PDCSAP-Widersprüche mit ausreichender Empfindlichkeit: ${esc((m.native_product_disagreements || []).length)}.</p>
    <p>Die eigene Extraktion und Archivlichtkurven verwenden dieselben TESS-Beobachtungen. Eine wiedergefundene Absenkung bestätigt noch keinen Planeten. Radius und habitable Zone bleiben von Signal und angenommener Periode abhängig.</p>
    <p>${esc(m.single_event_injections)} künstliche Einzelereignisse zu bekannten Zeiten geprüft; keine blinde Vollständigkeitsmessung. Nicht durch die Abtastung ausgeschlossene Alternativperioden: ${esc(m.alternative_periods_not_excluded_by_sampling)}${m.alias_scan_performed ? '' : ' (kein Alias-Test möglich)'}.</p>
    <p>Differenzbilder: ${esc(m.localization_offset_reviews || 0)} Hinweise auf einen möglichen Quellenversatz, jeweils manuell zu prüfen. Archivfehler: ${esc(m.archive_errors)}.</p>
    <p><strong>HGCA:</strong> ${hgcaText} ${(hgca.matches || []).map((r) => `HIP ${esc(r.HIP)}, χ² = ${esc(r.chi_squared_constant_pm_2dof)} (2 Freiheitsgrade)`).join(' · ')} Keine automatische Zuordnung zu dieser TESS-Periode.</p>
    <p><strong>HARPS:</strong> ${harps.status === 'MEASUREMENTS_AVAILABLE' ? `${esc(harps.measurement_count)} öffentliche RV-Messungen gefunden; Identität und Instrumentepochen vor einem Bahnfit prüfen.` : harps.status === 'NO_MATCH_IN_HARPS_RVCAT_V1' ? 'Kein Treffer in HARPS_RVCAT_V1; andere Archive können Daten enthalten.' : 'Verfügbarkeit oder Zuordnung noch ungeklärt.'} Es wurde kein RV-Bahnfit durchgeführt.</p>
    <p>${esc(m.next_step_de)}</p>
    <small>Auswertung: ${esc(source.updatedAt)}. Später verfügbare Archivdaten benötigen eine erneute wissenschaftliche Auswertung.</small>
    <p><a href="hz-followup-summary.csv" download>Gesamtauswertung aller geprüften HZ-Kandidaten (CSV)</a></p>
    ${plots.map((path, index) => `<a href="${esc(path)}" target="_blank" rel="noopener noreferrer">Pixel- und Differenzbild ${index + 1}</a>`).join(' · ')}
  </section>`;
}

export function renderHzDeep(candidate) {
  const source = candidate?.analysisIntegration?.sources?.hz_deep;
  if (source?.status !== 'CURRENT') return '';
  const m = source.metrics || {};
  const esc = escapeAnalysisText;
  const n = m.nominal_period_test || {};
  const sourceLabels = {
    SOURCE_UNRESOLVED_LOW_SNR: 'Signal zu schwach für eine belastbare Quellenzuordnung',
    SOURCE_UNRESOLVED_BROAD: 'Quellenposition bleibt unscharf',
    SOURCE_MODEL_UNRESOLVED: 'Szenenmodell oder Nachbarkatalog reicht nicht aus',
    SOURCE_MODEL_UNAVAILABLE: 'PRF-Modellierung nicht verfügbar',
    OFFSET_REQUIRES_REVIEW: 'Mögliche Nachbarquelle: manuelle Prüfung erforderlich',
    TARGET_REGION_COMPATIBLE_NOT_VALIDATED: 'Mit Zielsternregion vereinbar; kein Planetenbeleg'
  };
  const plots = (m.plot_files || []).filter((p) => /^lightcurves\/TIC_\d+_deep_(?:prf|controls)\.png$/.test(p));
  return `<section class="vetting-progress-panel"><strong>Vertiefte HZ-Prüfung · Quelle, Wiederholung und Empfindlichkeit</strong>
    <p>${esc(m.interpretation_de)}</p>
    <p><strong>Quellenmodell:</strong> ${esc(sourceLabels[m.source_status] || m.source_status)}. Offizielle TESS-Pixelantwort (SPOC-PRF), Gaia-Nachbarn und zeitlich geblockte Rauschtests. Die Häufigkeit einer Quellenwahl im Bootstrap ist keine Planeten- oder Quellenwahrscheinlichkeit.</p>
    <p><strong>Wiederholung bei der angenommenen Periode:</strong> ${esc(n.additional_covered_events)} weitere ausreichend abgedeckte Termine, ${esc(n.additional_detections)} weitere diagnostische Absenkungen. ${esc(n.conditionally_sensitive_missing_events)} bedingt empfindliche Termine ohne entsprechende Absenkung. Das ist ein modellabhängiger Prüfhinweis, kein endgültiger Periodenausschluss.</p>
    <p>${esc(m.period_hypotheses)} Periodenhypothesen untersucht. Die freie Phasenoptimierung an diesen Perioden ersetzt keine vollständige blinde Suche.</p>
    ${(m.excluded_sectors || []).length ? `<p>Ohne nutzbare Referenzphotometrie und deshalb ausgeschlossen: ${m.excluded_sectors.map((s) => `S${esc(s.sector)}`).join(', ')}. Diese Abschnitte liefern keinen negativen Transitnachweis.</p>` : ''}
    <p><strong>Empfindlichkeit:</strong> ${esc(m.injection_trials)} künstliche trapezförmige Ereignisse zu bekannten Zeiten. Getestet wurden die Katalogtiefe und die Tiefe der beobachteten Absenkung. Erkannt bedeutet: diagnostisches SNR ≥ 3 und mindestens 50 % der eingefügten Tiefe zusätzlich wiedergefunden.</p>
    <details><summary>Einfügungsversuche pro Sektor anzeigen</summary><ul>${(m.sensitivity_controls || []).map((r) => `<li>S${esc(r.sector)} · ${r.depth_label === 'catalogue_apparent_depth' ? 'Katalogtiefe' : 'beobachtete Tiefe'}: ${esc(r.recoveries)}/${esc(r.trials)} erkannt${Number.isFinite(r.recovery_fraction) ? ` (${(100 * r.recovery_fraction).toFixed(0)} %)` : ''}</li>`).join('')}</ul></details>
    <p>${esc(m.limitations_de)}</p><p>${esc(m.next_step_de)}</p>
    ${plots.map((p) => `<a href="${esc(p)}" target="_blank" rel="noopener noreferrer">${p.endsWith('_prf.png') ? 'PRF-Quellenmodell' : 'Ereignisse und Einfügungstests'}</a>`).join(' · ')}
    <p><a href="hz-deep-summary.csv" download>Vergleich der vertieft geprüften Kandidaten (CSV)</a></p>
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
        .filter(([key]) => name !== 'native_v3' || !['events', 'products', 'secondary_search', 'sap_pdc', 'odd_even_by_product'].includes(key))
        .filter(([key]) => name !== 'hz_deep' || !['source_model', 'nominal_period_test', 'sensitivity_controls', 'phase_optimized_bls_peaks'].includes(key))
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
