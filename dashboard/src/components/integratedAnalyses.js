import { tr } from '../i18n.js';
import { localizeText } from '../logic/displayText.js';

function sourceLabels() {
  return {
    level2: tr('Level 2 / Signalform', 'Level 2 / signal shape', 'Niveau 2 / forme du signal'),
    level5: tr('Level 5 / Einzeltransits', 'Level 5 / individual transits', 'Niveau 5 / transits individuels'),
    level4: tr('Level 4', 'Level 4', 'Niveau 4'),
    evidence: tr('Evidenzprüfung', 'Evidence check', 'Contrôle des preuves'),
    gp_bic: tr('GP-/BIC-Modellvergleich', 'GP/BIC model comparison', 'Comparaison de modèles GP/BIC'),
    full_fits: tr('Ergänzende FITS-Prüfung', 'Supplementary FITS check', 'Contrôle FITS complémentaire'),
    tls_artifact: tr('TLS-/Artefaktprüfung', 'TLS/artifact check', 'Contrôle TLS/artefacts'),
    ttv: tr('Transitzeitvariationen', 'Transit timing variations', 'Variations du temps de transit'),
    spc_assessment: tr('SPC-Einzelfallprüfung', 'SPC case review', 'Examen individuel SPC'),
    special_reports: tr('Historische Spezialberichte', 'Historical special reports', 'Rapports spéciaux historiques'),
    focused_followup: tr('Gezielte Prüfung der Originalprodukte', 'Targeted review of the original products', 'Examen ciblé des produits originaux'),
    gaia_dr3: tr('Gaia DR3 / Astrometrie und Begleiter', 'Gaia DR3 / astrometry and companions', 'Gaia DR3 / astrométrie et compagnons'),
    hz_followup: tr('HZ-Nachprüfung / Pixel, HGCA und HARPS', 'HZ follow-up / pixels, HGCA and HARPS', 'Suivi HZ / pixels, HGCA et HARPS'),
    hz_deep: tr('Vertiefte HZ-Prüfung / PRF, Perioden und Empfindlichkeit', 'In-depth HZ review / PRF, periods and sensitivity', 'Examen HZ approfondi / PRF, périodes et sensibilité'),
    gaia_companion: tr('Gaia-Begleiter / Massen, TESS und HARPS', 'Gaia companions / masses, TESS and HARPS', 'Compagnons Gaia / masses, TESS et HARPS'),
    native_v3: tr('Neue Originaldaten-Auswertung / Version 3', 'New analysis of the original data / version 3', 'Nouvelle analyse des données originales / version 3')
  };
}

function statusLabels() {
  return {
    CURRENT: tr('Aktuell', 'Current', 'À jour'),
    STALE: tr('Veraltet / ausgeschlossen', 'Outdated / excluded', 'Obsolète / exclu'),
    NOT_COMPUTED: tr('Nicht berechnet', 'Not computed', 'Non calculé')
  };
}

export function escapeAnalysisText(value) {
  return String(value ?? '').replace(/[&<>"']/g, (character) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[character]));
}

export function renderFocusedFollowup(candidate) {
  const source = candidate?.analysisIntegration?.sources?.focused_followup;
  if (source?.status !== 'CURRENT') return '';
  const metrics = source.metrics || {};
  const esc = escapeAnalysisText;
  const plots = (metrics.plot_files || []).filter((path) => /^lightcurves\/TIC_\d+_focus_event_\d+\.png$/.test(path));
  return `<section class="vetting-progress-panel"><strong>${tr('Vertiefte Prüfung der Originaldaten', 'In-depth review of the original data', 'Examen approfondi des données originales')}</strong>
    <p>${esc(localizeText(metrics.interpretation_de))}</p>
    <p>${tr('Radius und habitable Zone gelten nur unter der Annahme, dass das Signal ein Planet ist und die angenommene Periode stimmt.', 'Radius and habitable zone only apply if the signal is a planet and the assumed period is correct.', 'Le rayon et la zone habitable ne valent que si le signal est une planète et que la période supposée est correcte.')}</p>
    <p>${tr(`${esc(metrics.product_count)} Archivprodukte verglichen · ${esc(metrics.single_event_injection_count)} künstliche Einzelereignisse geprüft. Dieser Empfindlichkeitstest bestätigt keine Umlaufperiode.`, `${esc(metrics.product_count)} archive products compared · ${esc(metrics.single_event_injection_count)} injected single events tested. This sensitivity test does not confirm an orbital period.`, `${esc(metrics.product_count)} produits d’archive comparés · ${esc(metrics.single_event_injection_count)} événements isolés injectés testés. Ce test de sensibilité ne confirme aucune période orbitale.`)}</p>
    ${plots.map((path, index) => `<a href="${esc(path)}" target="_blank" rel="noopener noreferrer">${tr('Originaldaten-Vergleich', 'Original data comparison', 'Comparaison des données originales')} ${index + 1}</a>`).join(' · ')}
  </section>`;
}

const num = (value, digits) => (Number.isFinite(Number(value)) ? Number(value).toFixed(digits) : '—');

// Lichtschwerpunkt-Test (main/validation_checks.py): Klartext je Ergebnis
export function sourceValidationText(v) {
  const label = tr('Quellenzuordnung / Nachbarsterne', 'Source attribution / neighbouring stars', 'Attribution de la source / étoiles voisines');
  const m = v?.measured || {};
  const limit = escapeAnalysisText(num(m.limitArcsec, 1));
  if (v?.status === 'PASS') return `${label}: ${tr(`bestanden (+10 Punkte). Der Lichtschwerpunkt bleibt während der Transits ruhig; eine Verdunkelung auf einem Nachbarstern mehr als ${limit}″ entfernt hätte ihn messbar verschoben (Messgrenze). Sehr nahe Begleiter kann nur eine hochauflösende Aufnahme ausschließen.`, `passed (+10 points). The centre of light stays still during the transits; a dimming on a neighbour star more than ${limit}″ away would have shifted it measurably (detection limit). Only high-resolution imaging can rule out very close companions.`, `réussi (+10 points). Le centre de lumière reste immobile pendant les transits ; une baisse sur une étoile voisine à plus de ${limit}″ l’aurait déplacé de façon mesurable (limite de mesure). Seule une image à haute résolution peut exclure des compagnons très proches.`)}`;
  if (v?.status === 'FAILED') return `<strong>${label}: ${tr(`nicht bestanden. Der Lichtschwerpunkt wandert während der Transits (Quelle etwa ${escapeAnalysisText(num(m.offsetArcsec, 1))}″ vom Zielstern entfernt): Die Verdunkelung stammt vermutlich von einem Nachbarstern.`, `failed. The centre of light moves during the transits (source about ${escapeAnalysisText(num(m.offsetArcsec, 1))}″ from the target): the dimming probably comes from a neighbour star.`, `échoué. Le centre de lumière se déplace pendant les transits (source à environ ${escapeAnalysisText(num(m.offsetArcsec, 1))}″ de la cible) : la baisse provient probablement d’une étoile voisine.`)}</strong>`;
  const why = {
    SATURATED_STAR: tr('Stern zu hell (gesättigt), der Lichtschwerpunkt ist nicht aussagekräftig', 'star too bright (saturated), the centre of light is not meaningful', 'étoile trop brillante (saturée), le centre de lumière n’est pas significatif'),
    NOT_SENSITIVE: tr(`Signal zu schwach für den Schwerpunkttest (nur Quellen weiter als ${limit}″ wären erkennbar)`, `signal too weak for the centroid test (only sources beyond ${limit}″ would be detectable)`, `signal trop faible pour le test du centre de lumière (seules des sources au-delà de ${limit}″ seraient détectables)`),
    NO_CENTROIDS: tr('keine Schwerpunktdaten in den Lichtkurven', 'no centroid data in the light curves', 'pas de données de centre de lumière dans les courbes'),
    MARGINAL_SHIFT: tr(`Hinweis auf eine leichte Verschiebung des Lichtschwerpunkts (Quelle etwa ${escapeAnalysisText(num(m.offsetArcsec, 1))}″ entfernt), aber nicht eindeutig; weder bestanden noch Warnung`, `hint of a slight shift of the centre of light (source about ${escapeAnalysisText(num(m.offsetArcsec, 1))}″ away), but not conclusive; neither passed nor a warning`, `indice d’un léger déplacement du centre de lumière (source à environ ${escapeAnalysisText(num(m.offsetArcsec, 1))}″), mais pas concluant ; ni réussi ni alerte`)
  }[v?.reason];
  return `${label}: ${tr('noch nicht validiert', 'not yet validated', 'pas encore validée')}${why ? ` (${why})` : ''}`;
}

// Rotations- und Systematiktest (main/validation_checks.py)
export function activityValidationText(v) {
  const label = tr('Aktivität und Instrumenteneffekte', 'Activity and instrumental effects', 'Activité et effets instrumentaux');
  const rotation = escapeAnalysisText(num(v?.measured?.rotationDays, 2));
  if (v?.status === 'PASS') return `${label}: ${v.modulated ? tr(`bestanden (+10 Punkte). Der Stern zeigt Flecken-Helligkeitsschwankungen mit ${rotation} Tagen Rotationsperiode, die Transitperiode passt aber nicht dazu.`, `passed (+10 points). The star shows spot modulation with a ${rotation}-day rotation period, but the transit period does not match it.`, `réussi (+10 points). L’étoile présente une modulation due aux taches avec une période de rotation de ${rotation} jours, mais la période de transit n’y correspond pas.`) : tr('bestanden (+10 Punkte). Keine deutliche Rotations-/Fleckenschwankung, und die Periode ist nicht die TESS-Umlaufperiode.', 'passed (+10 points). No clear rotation/spot modulation, and the period is not the TESS orbital period.', 'réussi (+10 points). Pas de modulation nette de rotation/taches, et la période n’est pas celle de l’orbite de TESS.')}`;
  if (v?.status === 'FAILED' && v.reason === 'TESS_ORBIT_PERIOD') return `<strong>${label}: ${tr('nicht bestanden. Die Periode entspricht der Umlaufperiode von TESS (13,7 Tage): Verdacht auf einen Instrumenteneffekt.', 'failed. The period matches the TESS orbital period (13.7 days): suspected instrumental effect.', 'échoué. La période correspond à la période orbitale de TESS (13,7 jours) : effet instrumental suspecté.')}</strong>`;
  if (v?.status === 'FAILED') return `<strong>${label}: ${tr(`nicht bestanden. Die Transitperiode passt zur Rotationsperiode des Sterns (${rotation} Tage): Die Absenkungen können von Sternflecken stammen.`, `failed. The transit period matches the star's rotation period (${rotation} days): the dips may come from star spots.`, `échoué. La période de transit correspond à la période de rotation de l’étoile (${rotation} jours) : les baisses peuvent provenir de taches stellaires.`)}</strong>`;
  const why = {
    SIGNAL_NOT_ESTABLISHED: tr('Signal noch nicht belegt: Ein Vergleich mit der Rotation braucht mindestens 3 erkannte Transits in mindestens 2 Sektoren', 'signal not yet established: a comparison with the rotation needs at least 3 detected transits in at least 2 sectors', 'signal pas encore établi : une comparaison avec la rotation nécessite au moins 3 transits détectés dans au moins 2 secteurs'),
    ROTATION_RANGE: tr('Rotation in diesem Bereich nicht messbar: Die Transitperiode ist zu lang für die vorhandene Beobachtungsdauer', 'rotation not measurable in this range: the transit period is too long for the available observing span', 'rotation non mesurable dans cette plage : la période de transit est trop longue pour la durée d’observation disponible'),
    TOO_FEW_POINTS: tr('zu wenige Messpunkte', 'too few data points', 'trop peu de points de mesure')
  }[v?.reason];
  return `${label}: ${tr('noch nicht unabhängig ausgeschlossen', 'not yet independently ruled out', 'pas encore exclus de façon indépendante')}${why ? ` (${why})` : ''}`;
}

export function renderNativeReview(candidate) {
  const source = candidate?.analysisIntegration?.sources?.native_v3;
  if (source?.status !== 'CURRENT') return '';
  const m = source.metrics || {};
  const esc = escapeAnalysisText;
  if (candidate.investigationStatus === 'COMPLETED_CONFIRMED') return `<section class="vetting-progress-panel completed-archive"><strong>${tr('Bestätigter Planet · abgeschlossen · 100 Evidenz', 'Confirmed planet · closed · 100 evidence', 'Planète confirmée · clôturé · 100 de preuve')}</strong><p>${tr('Das bestätigte Signal wurde anhand von TIC und Periode zugeordnet. Keine weitere Kandidatenuntersuchung. Der Wert 100 kennzeichnet den bestätigten Archivstatus, keine neue lokale Wahrscheinlichkeitsberechnung.', 'The confirmed signal was matched by TIC and period. No further candidate investigation. The value 100 marks the confirmed archive status, not a new local probability estimate.', 'Le signal confirmé a été associé par TIC et période. Aucune investigation supplémentaire du candidat. La valeur 100 indique le statut d’archive confirmé, pas un nouveau calcul local de probabilité.')}</p><p>${tr('Die folgenden Messdaten und Lichtkurven sind historische Ergebnisse. Sie begrenzen den bestätigten Archivstatus nicht.', 'The following measurements and light curves are historical results. They do not limit the confirmed archive status.', 'Les mesures et courbes de lumière suivantes sont des résultats historiques. Elles ne limitent pas le statut d’archive confirmé.')}</p><a href="lightcurves/v3_TIC_${Number(candidate.tic)}_lightcurve.png" target="_blank" rel="noopener noreferrer">${tr('Archivierte Lichtkurve öffnen', 'Open archived light curve', 'Ouvrir la courbe de lumière archivée')}</a></section>`;
  const a = candidate.candidateAssessment;
  const labels = {
    signal: tr('Signalstärke', 'Signal strength', 'Force du signal'),
    repeated_events: tr('Wiederholte Ereignisse', 'Repeated events', 'Événements répétés'),
    native_data: tr('Originaldaten', 'Original data', 'Données originales'),
    sap_pdc: tr('SAP/PDCSAP vorhanden', 'SAP/PDCSAP available', 'SAP/PDCSAP disponibles'),
    odd_even: tr('Odd/Even', 'Odd/even', 'Pair/impair'),
    secondary: tr('Secondary-Prüfung', 'Secondary-eclipse check', 'Contrôle d’éclipse secondaire'),
    depth_consistency: tr('Tiefen mit Unsicherheiten', 'Depths with uncertainties', 'Profondeurs avec incertitudes')
  };
  const repeatOk = a?.validations?.sector_repeatability?.status === 'PASS';
  return `<section class="vetting-progress-panel"><strong>${tr(`Neue Auswertung ${esc(m.version)} · originale TESS-Photometrie`, `New analysis ${esc(m.version)} · original TESS photometry`, `Nouvelle analyse ${esc(m.version)} · photométrie TESS originale`)}</strong>
    ${a ? `<p><strong>${tr(`Gesamtbewertung: ${esc(a.score)}/100 Punkte · Validierung ausstehend`, `Overall score: ${esc(a.score)}/100 points · validation pending`, `Évaluation globale : ${esc(a.score)}/100 points · validation en attente`)}</strong>. ${tr(`Signalprüfung: ${esc(a.signalPoints)}/60 · abgeschlossene Validierungen: ${esc(a.validationPoints)}/40. Keine Planetenwahrscheinlichkeit.`, `Signal screening: ${esc(a.signalPoints)}/60 · completed validations: ${esc(a.validationPoints)}/40. Not a planet probability.`, `Examen du signal : ${esc(a.signalPoints)}/60 · validations terminées : ${esc(a.validationPoints)}/40. Ce n’est pas une probabilité planétaire.`)}</p>
    <p>${tr(`Reiner lokaler Signal-Score: ${esc(m.evidence_score)}/100. Nach Berücksichtigung offener Signalhinweise: ${esc(a.screenedSignalScore)}/100. Fehlende Prüfungen erhalten keine Validierungspunkte.`, `Raw local signal score: ${esc(m.evidence_score)}/100. After accounting for open signal flags: ${esc(a.screenedSignalScore)}/100. Missing checks earn no validation points.`, `Score de signal local brut : ${esc(m.evidence_score)}/100. Après prise en compte des alertes de signal ouvertes : ${esc(a.screenedSignalScore)}/100. Les contrôles manquants ne rapportent aucun point de validation.`)}</p>
    <ul><li>${tr('Transitform: noch nicht validiert', 'Transit shape: not yet validated', 'Forme du transit : pas encore validée')}</li><li>${sourceValidationText(a?.validations?.source_localization)}</li><li>${activityValidationText(a?.validations?.activity_systematics)}</li><li>${tr('Wiederholung in mindestens zwei Sektoren', 'Repetition in at least two sectors', 'Répétition dans au moins deux secteurs')}: ${repeatOk ? tr('nachgewiesen (mindestens zwei Ereignisse je Sektor)', 'demonstrated (at least two events per sector)', 'démontrée (au moins deux événements par secteur)') : tr('noch nicht ausreichend belegt', 'not yet sufficiently supported', 'pas encore suffisamment étayée')}</li></ul>
    ${a.reviewFlags.includes('SECONDARY_DIP_REQUIRES_REVIEW') ? `<p><strong>${tr('Mögliche zusätzliche Verdunkelung prüfen:', 'Check a possible additional dip:', 'Vérifier une éventuelle baisse supplémentaire :')}</strong> ${tr(`maximaler diagnostischer SNR ${esc(Number(a.secondaryMaxDiagnosticSnr).toFixed(2))}. Die Prüfschwelle 3 ist kein Entdeckungsnachweis und berücksichtigt keine kalibrierte Fehlalarmwahrscheinlichkeit.`, `maximum diagnostic SNR ${esc(Number(a.secondaryMaxDiagnosticSnr).toFixed(2))}. The review threshold of 3 is not a detection claim and does not include a calibrated false-alarm probability.`, `SNR diagnostique maximal ${esc(Number(a.secondaryMaxDiagnosticSnr).toFixed(2))}. Le seuil de contrôle de 3 n’est pas une preuve de détection et n’inclut aucune probabilité de fausse alarme calibrée.`)}</p>` : ''}` : ''}
    <p>${tr('Der Signal-Score allein bestätigt keinen Planeten. Katalogstatus und lokale Wiedererkennung bleiben getrennt.', 'The signal score alone does not confirm a planet. Catalogue status and local recovery are kept separate.', 'Le score du signal seul ne confirme aucune planète. Le statut catalogue et la redétection locale restent distincts.')}</p>
    <p>${tr(`${esc(m.covered_events)} ausreichend abgedeckte Ereignisse · ${esc(m.detected_events)} mit diagnostischem SNR ≥ 3 · ${esc((m.products || []).length)} native Sektoren.`, `${esc(m.covered_events)} sufficiently covered events · ${esc(m.detected_events)} with diagnostic SNR ≥ 3 · ${esc((m.products || []).length)} native sectors.`, `${esc(m.covered_events)} événements suffisamment couverts · ${esc(m.detected_events)} avec un SNR diagnostique ≥ 3 · ${esc((m.products || []).length)} secteurs natifs.`)}</p>
    <p>${m.native_coverage_status === 'PARTIAL_ARCHIVE_COVERAGE' ? tr('Weitere bekannte Beobachtungssektoren sind in diesem Originaldatenlauf nicht vollständig enthalten.', 'Further known observing sectors are not fully included in this original-data run.', 'D’autres secteurs d’observation connus ne sont pas entièrement inclus dans ce traitement des données originales.') : tr('Die bekannten Sektoren sind durch diesen Originaldatenlauf abgedeckt.', 'The known sectors are covered by this original-data run.', 'Les secteurs connus sont couverts par ce traitement des données originales.')} ${tr('Die Periodensuche verfeinert die vorhandene lokale Hypothese; sie ist keine vollständige blinde Suche.', 'The period search refines the existing local hypothesis; it is not a complete blind search.', 'La recherche de période affine l’hypothèse locale existante ; ce n’est pas une recherche aveugle complète.')}</p>
    <details><summary>${tr('Punkte und Messverfahren', 'Points and measurement methods', 'Points et méthodes de mesure')}</summary><ul>${Object.entries(m.score_components || {}).map(([key, value]) => `<li>${esc(labels[key] || key)}: ${esc(value)}</li>`).join('')}</ul>
    <p>${tr('Keine Entfernung negativer Transitabsenkungen. Zeitbasierte Trendfenster, signierte Tiefen, beidseitige Referenzdaten und Fehlerbalken. SAP und PDCSAP sind korreliert und gelten nicht als unabhängige Nachweise.', 'Negative transit dips are not removed. Time-based detrending windows, signed depths, reference data on both sides and error bars. SAP and PDCSAP are correlated and do not count as independent evidence.', 'Les baisses de transit négatives ne sont pas supprimées. Fenêtres de tendance temporelles, profondeurs signées, données de référence des deux côtés et barres d’erreur. SAP et PDCSAP sont corrélés et ne comptent pas comme des preuves indépendantes.')}</p></details>
    <p>${tr('Quellenmischung, Aktivität und physikalische Planeteninterpretation erfordern weitere Validierung. Radius und habitable Zone setzen voraus, dass das Signal planetar ist und zum Zielstern gehört. Historische Auswertungen aus der alten Verarbeitung sind als veraltet ausgeschlossen.', 'Source blending, activity and a physical planet interpretation require further validation. Radius and habitable zone assume that the signal is planetary and belongs to the target star. Historical results from the old processing are excluded as outdated.', 'Le mélange de sources, l’activité et l’interprétation physique planétaire nécessitent une validation supplémentaire. Le rayon et la zone habitable supposent que le signal est planétaire et appartient à l’étoile cible. Les analyses historiques de l’ancien traitement sont exclues car obsolètes.')}</p>
    <p><a href="lightcurves/v3_TIC_${esc(candidate.tic)}_lightcurve.png" target="_blank" rel="noopener noreferrer">${tr('Lichtkurve und Phasenfaltung in voller Größe öffnen', 'Open full-size light curve and phase fold', 'Ouvrir la courbe de lumière et le repliement en taille réelle')}</a> · <a href="lightcurves/v3_TIC_${esc(candidate.tic)}_events.svg" target="_blank" rel="noopener noreferrer">${tr('Einzelne Transittiefen mit Fehlerbalken', 'Individual transit depths with error bars', 'Profondeurs des transits individuels avec barres d’erreur')}</a></p>
    <p><a href="reassessment-v3-run.json" download>${tr('Gesamtlauf und Vorher/Nachher-Werte', 'Full run and before/after values', 'Traitement complet et valeurs avant/après')}</a> · <a href="https://github.com/CitizenSky/kwarves/actions/workflows/monthly-quality.yml" target="_blank" rel="noopener noreferrer">${tr('Monatliche Qualitätskontrolle', 'Monthly quality control', 'Contrôle qualité mensuel')}</a></p>
  </section>`;
}

export function renderGaiaDr3Review(candidate) {
  const source = candidate?.analysisIntegration?.sources?.gaia_dr3;
  if (source?.status !== 'CURRENT') return '';
  const m = source.metrics || {};
  const esc = escapeAnalysisText;
  const fmt = (value, digits = 3) => Number.isFinite(value) ? value.toFixed(digits) : '—';
  return `<section class="vetting-progress-panel"><strong>${tr('Gaia DR3 · Prüfung auf Sternwackeln', 'Gaia DR3 · stellar wobble check', 'Gaia DR3 · recherche d’oscillation stellaire')}</strong>
    <p>${esc(localizeText(m.interpretation_de))}</p>
    ${m.planet_multiplicity_status ? `<p><strong>${tr('Mehrere Planeten: mit diesen DR3-Katalogdaten nicht bestimmbar.', 'Multiple planets: cannot be determined from these DR3 catalogue data.', 'Planètes multiples : impossible à déterminer avec ces données du catalogue DR3.')}</strong> ${tr('Auffällige Astrometrie erfordert eine Prüfung auf Begleitsterne und Messprobleme sowie ergänzende Bahn- oder Radialgeschwindigkeitsdaten.', 'Anomalous astrometry requires checks for stellar companions and measurement problems, plus additional orbital or radial-velocity data.', 'Une astrométrie anormale nécessite de rechercher des compagnons stellaires et des problèmes de mesure, ainsi que des données orbitales ou de vitesse radiale complémentaires.')}</p>` : ''}
    <p>RUWE: <strong>${fmt(m.ruwe)}</strong> · ${tr('astrometrische Zusatzstreuung', 'astrometric excess noise', 'bruit astrométrique excédentaire')}: <strong>${fmt(m.astrometric_excess_noise_mas)} mas</strong> · ${tr('formale Signifikanz D', 'formal significance D', 'significativité formelle D')}: ${fmt(m.astrometric_excess_noise_significance, 2)}.</p>
    <p>${tr('Begleitertabellen', 'Companion tables', 'Tables de compagnons')}: ${m.nss_query_complete ? tr('alle vier erfolgreich geprüft', 'all four checked successfully', 'les quatre vérifiées avec succès') : tr('Abfrage unvollständig', 'query incomplete', 'requête incomplète')} · ${tr('veröffentlichte Lösungen', 'published solutions', 'solutions publiées')}: ${m.nss_query_complete ? esc(Object.values(m.nss_rows || {}).filter(Number.isFinite).reduce((sum, n) => sum + n, 0)) : tr('nicht vollständig geklärt', 'not fully resolved', 'pas entièrement établi')}.</p>
    ${m.planet_multiplicity_status ? `<p><a href="gaia-astrometry-summary.csv" download>${tr('Gaia-Prüfung aller Kandidaten (CSV)', 'Gaia check of all candidates (CSV)', 'Contrôle Gaia de tous les candidats (CSV)')}</a></p>` : ''}
    ${(m.nss_solutions || []).length ? `<p>${m.nss_solutions.map((s) => `${esc(s.solution_type)}: ${fmt(s.period_days, 5)} ${tr('Tage', 'days', 'jours')}`).join(' · ')}. ${tr('Mehrere Lösungen bedeuten nicht automatisch mehrere Begleiter. SB2 bezeichnet ein Doppelsternspektrum mit Linien beider Sterne; eine Katalogperiode ist dem TESS-Signal nicht automatisch zugeordnet.', 'Several solutions do not automatically mean several companions. SB2 denotes a double-lined spectroscopic binary; a catalogue period is not automatically associated with the TESS signal.', 'Plusieurs solutions ne signifient pas automatiquement plusieurs compagnons. SB2 désigne une binaire spectroscopique à deux spectres ; une période de catalogue n’est pas automatiquement associée au signal TESS.')}</p>` : ''}
    ${m.association ? `<p>${tr('Offizielle eindeutige Gaia-Zuordnung', 'Official unique Gaia cross-match', 'Correspondance Gaia officielle unique')}: DR2 ${esc(m.association.original_source_id)} → DR3 ${esc(m.association.resolved_source_id)}.</p>` : ''}
    <p>${tr('Radialgeschwindigkeit', 'Radial velocity', 'Vitesse radiale')}: ${fmt(m.radial_velocity_kms)} km/s · ${tr('Konstantheitsprüfung', 'constancy test', 'test de constance')} p = ${fmt(m.rv_chisq_pvalue)}. ${tr('Die mittlere Geschwindigkeit ist keine Wackelamplitude.', 'The mean velocity is not a wobble amplitude.', 'La vitesse moyenne n’est pas une amplitude d’oscillation.')}</p>
    <p>${esc(localizeText(m.limitations_de))}</p>
    <small>Gaia DR3 ${esc(m.source_id)} · ${esc(m.data_origin)} · ${tr('Abfrage', 'retrieved', 'requête')} ${esc(m.retrieved_at_utc)}</small>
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
  return `<section class="vetting-progress-panel"><strong>${tr('Gaia-Begleiter · Massen, TESS und HARPS', 'Gaia companions · masses, TESS and HARPS', 'Compagnons Gaia · masses, TESS et HARPS')}</strong>
    <p>${esc(localizeText(m.interpretation_de))}</p>
    ${(m.mass_models || []).length ? `<ul>${m.mass_models.map((r) => `<li>${esc(r.combination_method)} · M2: ${fmt(r.m2)} · ${tr('unten', 'lower', 'bas')}: ${fmt(r.m2_lower)} · ${tr('oben', 'upper', 'haut')}: ${fmt(r.m2_upper)} ${tr('Sonnenmassen (modellabhängig).', 'solar masses (model-dependent).', 'masses solaires (dépend du modèle).')}</li>`).join('')}</ul>` : `<p>${tr('Keine Begleitermasse in der geprüften Gaia-Tabelle veröffentlicht.', 'No companion mass published in the Gaia table checked.', 'Aucune masse de compagnon publiée dans la table Gaia vérifiée.')}</p>`}
    <p>${tr('TESS-Periode', 'TESS period', 'Période TESS')}: ${fmt(m.tess_period_days)} ${tr('Tage', 'days', 'jours')} · ${tr('vorhandener Timing-Befund', 'existing timing result', 'résultat de timing existant')}: ${esc(m.ttv_status)}. ${tr('Ein TTV-Flag bestätigt keine weiteren Planeten.', 'A TTV flag does not confirm additional planets.', 'Un signal TTV ne confirme pas de planètes supplémentaires.')}</p>
    <p>HARPS: ${esc(rv.measurement_count ?? 0)} ${tr('Katalogmessungen', 'catalogue measurements', 'mesures de catalogue')} · ${verified ? tr('Gaia-Kennung und SIMBAD-Alias eindeutig abgeglichen', 'Gaia ID and SIMBAD alias matched unambiguously', 'Identifiant Gaia et alias SIMBAD associés sans ambiguïté') : rv.measurement_count ? tr('Quellenzuordnung noch zu prüfen', 'source attribution still to be checked', 'attribution de la source encore à vérifier') : rv.archive_status === 'QUERY_UNAVAILABLE' ? tr('Archivabfrage nicht verfügbar', 'archive query unavailable', 'requête d’archive indisponible') : tr('kein Treffer im geprüften Katalog', 'no match in the catalogue checked', 'aucune correspondance dans le catalogue vérifié')}.</p>
    ${verified ? `<p>${tr(`${esc(rv.valid_rv_count ?? 0)} verschiedene auswertbare Aufnahmen · ${fmt(rv.baseline_days)} Tage Zeitspanne · RV-Spannweite: ${fmt(rv.rv_peak_to_peak_kms)} km/s. Diese Spannweite ist keine planetare Bahnamplitude.`, `${esc(rv.valid_rv_count ?? 0)} distinct usable spectra · ${fmt(rv.baseline_days)} days baseline · RV range: ${fmt(rv.rv_peak_to_peak_kms)} km/s. This range is not a planetary orbital amplitude.`, `${esc(rv.valid_rv_count ?? 0)} spectres exploitables distincts · ${fmt(rv.baseline_days)} jours de base temporelle · amplitude VR : ${fmt(rv.rv_peak_to_peak_kms)} km/s. Cette amplitude n’est pas une amplitude orbitale planétaire.`)}${rv.ccf_width_above_30_kms ? ' ' + tr('Auffällig breite Korrelationsprofile: Spektren und RV-Qualität prüfen.', 'Unusually broad correlation profiles: check spectra and RV quality.', 'Profils de corrélation anormalement larges : vérifier les spectres et la qualité VR.') : ''}</p>` : ''}
    <p><strong>${tr('Kein Mehrplanetensystem durch diese Prüfung nachgewiesen.', 'This check does not demonstrate a multi-planet system.', 'Ce contrôle ne démontre aucun système multiplanétaire.')}</strong> ${esc(localizeText(m.limitations_de))}</p>
    <p>${esc(localizeText(m.next_step_de))}</p>
    <p><a href="gaia-companion-summary.csv" download>${tr('Vergleich aller 157 Begleiterfälle (CSV)', 'Comparison of all 157 companion cases (CSV)', 'Comparaison des 157 cas de compagnons (CSV)')}</a> · <a href="lightcurves/gaia_companion_harps_review.png" target="_blank" rel="noopener noreferrer">${tr('HARPS-Messreihen ansehen', 'View HARPS time series', 'Voir les séries de mesures HARPS')}</a></p>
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
    ? tr('Beschleunigungshinweis im kalibrierten Hipparcos–Gaia-Katalog; bekannte Begleiter und perspektivische Effekte im Kontext prüfen.', 'Acceleration indication in the calibrated Hipparcos–Gaia catalogue; review known companions and perspective effects in context.', 'Indice d’accélération dans le catalogue Hipparcos–Gaia calibré ; examiner les compagnons connus et les effets de perspective dans leur contexte.')
    : hgca.status === 'HGCA_MATCH_NO_STRONG_ACCELERATION_FLAG'
      ? tr('Katalogtreffer ohne starken Beschleunigungshinweis in dieser Prüfung.', 'Catalogue match without a strong acceleration flag in this check.', 'Correspondance de catalogue sans indice d’accélération fort dans ce contrôle.')
      : hgca.status === 'NO_MATCH_IN_HGCA_EDR3' ? tr('Kein Treffer im HGCA-Katalog; keine Beschleunigungsgrenze abgeleitet.', 'No match in the HGCA catalogue; no acceleration limit derived.', 'Aucune correspondance dans le catalogue HGCA ; aucune limite d’accélération déduite.') : tr('HGCA-Prüfung nicht vollständig verfügbar.', 'HGCA check not fully available.', 'Contrôle HGCA pas entièrement disponible.');
  return `<section class="vetting-progress-panel"><strong>${tr('HZ-Nachprüfung · eigene Pixelphotometrie und Zusatzkataloge', 'HZ follow-up · own pixel photometry and additional catalogues', 'Suivi HZ · photométrie pixel propre et catalogues complémentaires')}</strong>
    <p>${esc(localizeText(m.interpretation_de))}</p>
    <p>${tr(`FFI-Abschnitte: ${esc(m.pixel_sectors_audited)} von ${esc(m.pixel_sectors_available)} ausgewertet · vorhergesagte Ereignisse: ${esc(m.covered_events)} · ausreichend abgedeckt: ${esc(m.usable_events)} · mit diagnostischem SNR ≥ 3: ${esc(m.detected_events)}.`, `FFI sectors: ${esc(m.pixel_sectors_audited)} of ${esc(m.pixel_sectors_available)} analysed · predicted events: ${esc(m.covered_events)} · sufficiently covered: ${esc(m.usable_events)} · with diagnostic SNR ≥ 3: ${esc(m.detected_events)}.`, `Secteurs FFI : ${esc(m.pixel_sectors_audited)} sur ${esc(m.pixel_sectors_available)} analysés · événements prédits : ${esc(m.covered_events)} · suffisamment couverts : ${esc(m.usable_events)} · avec un SNR diagnostique ≥ 3 : ${esc(m.detected_events)}.`)}</p>
    <p>${tr('Ereigniszählung aus der Referenzblende mit 1,5 Pixel Radius, Hintergrundabzug und Trendkorrektur mit 2-Tage-Fenster; zusätzlich wurden andere Blenden und Trendfenster geprüft.', 'Event count from the reference aperture with a 1.5-pixel radius, background subtraction and detrending with a 2-day window; other apertures and detrending windows were also checked.', 'Comptage des événements avec l’ouverture de référence de 1,5 pixel de rayon, soustraction du fond et correction de tendance sur une fenêtre de 2 jours ; d’autres ouvertures et fenêtres ont également été testées.')}</p>
    <p>${tr(`Native Archivlichtkurven: ${esc(m.native_products_audited)} Produkte geprüft · SAP/PDCSAP-Widersprüche mit ausreichender Empfindlichkeit: ${esc((m.native_product_disagreements || []).length)}.`, `Native archive light curves: ${esc(m.native_products_audited)} products checked · SAP/PDCSAP disagreements with sufficient sensitivity: ${esc((m.native_product_disagreements || []).length)}.`, `Courbes de lumière d’archive natives : ${esc(m.native_products_audited)} produits vérifiés · désaccords SAP/PDCSAP avec une sensibilité suffisante : ${esc((m.native_product_disagreements || []).length)}.`)}</p>
    <p>${tr('Die eigene Extraktion und Archivlichtkurven verwenden dieselben TESS-Beobachtungen. Eine wiedergefundene Absenkung bestätigt noch keinen Planeten. Radius und habitable Zone bleiben von Signal und angenommener Periode abhängig.', 'Our own extraction and the archive light curves use the same TESS observations. A recovered dip does not yet confirm a planet. Radius and habitable zone remain dependent on the signal and the assumed period.', 'Notre extraction et les courbes d’archive utilisent les mêmes observations TESS. Une baisse retrouvée ne confirme pas encore une planète. Le rayon et la zone habitable dépendent toujours du signal et de la période supposée.')}</p>
    <p>${tr(`${esc(m.single_event_injections)} künstliche Einzelereignisse zu bekannten Zeiten geprüft; keine blinde Vollständigkeitsmessung. Nicht durch die Abtastung ausgeschlossene Alternativperioden: ${esc(m.alternative_periods_not_excluded_by_sampling)}`, `${esc(m.single_event_injections)} injected single events at known times tested; not a blind completeness measurement. Alternative periods not excluded by the sampling: ${esc(m.alternative_periods_not_excluded_by_sampling)}`, `${esc(m.single_event_injections)} événements isolés injectés à des instants connus testés ; pas une mesure aveugle de complétude. Périodes alternatives non exclues par l’échantillonnage : ${esc(m.alternative_periods_not_excluded_by_sampling)}`)}${m.alias_scan_performed ? '' : ' ' + tr('(kein Alias-Test möglich)', '(no alias test possible)', '(aucun test d’alias possible)')}.</p>
    <p>${tr(`Differenzbilder: ${esc(m.localization_offset_reviews || 0)} Hinweise auf einen möglichen Quellenversatz, jeweils manuell zu prüfen. Archivfehler: ${esc(m.archive_errors)}.`, `Difference images: ${esc(m.localization_offset_reviews || 0)} indications of a possible source offset, each to be reviewed manually. Archive errors: ${esc(m.archive_errors)}.`, `Images de différence : ${esc(m.localization_offset_reviews || 0)} indices d’un possible décalage de source, chacun à examiner manuellement. Erreurs d’archive : ${esc(m.archive_errors)}.`)}</p>
    <p><strong>HGCA:</strong> ${hgcaText} ${(hgca.matches || []).map((r) => `HIP ${esc(r.HIP)}, χ² = ${esc(r.chi_squared_constant_pm_2dof)} (2 ${tr('Freiheitsgrade', 'degrees of freedom', 'degrés de liberté')})`).join(' · ')} ${tr('Keine automatische Zuordnung zu dieser TESS-Periode.', 'No automatic association with this TESS period.', 'Aucune association automatique avec cette période TESS.')}</p>
    <p><strong>HARPS:</strong> ${harps.status === 'MEASUREMENTS_AVAILABLE' ? tr(`${esc(harps.measurement_count)} öffentliche RV-Messungen gefunden; Identität und Instrumentepochen vor einem Bahnfit prüfen.`, `${esc(harps.measurement_count)} public RV measurements found; check identity and instrument epochs before an orbital fit.`, `${esc(harps.measurement_count)} mesures VR publiques trouvées ; vérifier l’identité et les époques instrumentales avant tout ajustement orbital.`) : harps.status === 'NO_MATCH_IN_HARPS_RVCAT_V1' ? tr('Kein Treffer in HARPS_RVCAT_V1; andere Archive können Daten enthalten.', 'No match in HARPS_RVCAT_V1; other archives may contain data.', 'Aucune correspondance dans HARPS_RVCAT_V1 ; d’autres archives peuvent contenir des données.') : tr('Verfügbarkeit oder Zuordnung noch ungeklärt.', 'Availability or attribution still unresolved.', 'Disponibilité ou attribution encore non résolue.')} ${tr('Es wurde kein RV-Bahnfit durchgeführt.', 'No RV orbital fit was performed.', 'Aucun ajustement orbital VR n’a été effectué.')}</p>
    <p>${esc(localizeText(m.next_step_de))}</p>
    <small>${tr(`Auswertung: ${esc(source.updatedAt)}. Später verfügbare Archivdaten benötigen eine erneute wissenschaftliche Auswertung.`, `Analysis: ${esc(source.updatedAt)}. Archive data that become available later require a new scientific analysis.`, `Analyse : ${esc(source.updatedAt)}. Les données d’archive disponibles ultérieurement nécessitent une nouvelle analyse scientifique.`)}</small>
    <p><a href="hz-followup-summary.csv" download>${tr('Gesamtauswertung aller geprüften HZ-Kandidaten (CSV)', 'Summary of all reviewed HZ candidates (CSV)', 'Synthèse de tous les candidats HZ examinés (CSV)')}</a></p>
    ${plots.map((path, index) => `<a href="${esc(path)}" target="_blank" rel="noopener noreferrer">${tr('Pixel- und Differenzbild', 'Pixel and difference image', 'Image pixel et de différence')} ${index + 1}</a>`).join(' · ')}
  </section>`;
}

export function renderHzDeep(candidate) {
  const source = candidate?.analysisIntegration?.sources?.hz_deep;
  if (source?.status !== 'CURRENT') return '';
  const m = source.metrics || {};
  const esc = escapeAnalysisText;
  const n = m.nominal_period_test || {};
  const sourceLabels = {
    SOURCE_UNRESOLVED_LOW_SNR: tr('Signal zu schwach für eine belastbare Quellenzuordnung', 'Signal too weak for a reliable source attribution', 'Signal trop faible pour une attribution fiable de la source'),
    SOURCE_UNRESOLVED_BROAD: tr('Quellenposition bleibt unscharf', 'Source position remains poorly constrained', 'La position de la source reste imprécise'),
    SOURCE_MODEL_UNRESOLVED: tr('Szenenmodell oder Nachbarkatalog reicht nicht aus', 'Scene model or neighbour catalogue is insufficient', 'Le modèle de scène ou le catalogue des voisins est insuffisant'),
    SOURCE_MODEL_UNAVAILABLE: tr('PRF-Modellierung nicht verfügbar', 'PRF modelling not available', 'Modélisation PRF indisponible'),
    OFFSET_REQUIRES_REVIEW: tr('Mögliche Nachbarquelle: manuelle Prüfung erforderlich', 'Possible neighbouring source: manual review required', 'Source voisine possible : examen manuel requis'),
    TARGET_REGION_COMPATIBLE_NOT_VALIDATED: tr('Mit Zielsternregion vereinbar; kein Planetenbeleg', 'Compatible with the target-star region; not evidence of a planet', 'Compatible avec la région de l’étoile cible ; pas une preuve de planète')
  };
  const plots = (m.plot_files || []).filter((p) => /^lightcurves\/TIC_\d+_deep_(?:prf|controls)\.png$/.test(p));
  return `<section class="vetting-progress-panel"><strong>${tr('Vertiefte HZ-Prüfung · Quelle, Wiederholung und Empfindlichkeit', 'In-depth HZ review · source, repetition and sensitivity', 'Examen HZ approfondi · source, répétition et sensibilité')}</strong>
    <p>${esc(localizeText(m.interpretation_de))}</p>
    <p><strong>${tr('Quellenmodell', 'Source model', 'Modèle de source')}:</strong> ${esc(sourceLabels[m.source_status] || m.source_status)}. ${tr('Offizielle TESS-Pixelantwort (SPOC-PRF), Gaia-Nachbarn und zeitlich geblockte Rauschtests. Die Häufigkeit einer Quellenwahl im Bootstrap ist keine Planeten- oder Quellenwahrscheinlichkeit.', 'Official TESS pixel response (SPOC PRF), Gaia neighbours and time-blocked noise tests. How often a source is chosen in the bootstrap is not a planet or source probability.', 'Réponse pixel officielle de TESS (PRF SPOC), voisins Gaia et tests de bruit par blocs temporels. La fréquence de choix d’une source dans le bootstrap n’est pas une probabilité de planète ou de source.')}</p>
    <p><strong>${tr('Wiederholung bei der angenommenen Periode', 'Repetition at the assumed period', 'Répétition à la période supposée')}:</strong> ${tr(`${esc(n.additional_covered_events)} weitere ausreichend abgedeckte Termine, ${esc(n.additional_detections)} weitere diagnostische Absenkungen. ${esc(n.conditionally_sensitive_missing_events)} bedingt empfindliche Termine ohne entsprechende Absenkung. Das ist ein modellabhängiger Prüfhinweis, kein endgültiger Periodenausschluss.`, `${esc(n.additional_covered_events)} further sufficiently covered epochs, ${esc(n.additional_detections)} further diagnostic dips. ${esc(n.conditionally_sensitive_missing_events)} conditionally sensitive epochs without a corresponding dip. This is a model-dependent review hint, not a definitive exclusion of the period.`, `${esc(n.additional_covered_events)} autres époques suffisamment couvertes, ${esc(n.additional_detections)} autres baisses diagnostiques. ${esc(n.conditionally_sensitive_missing_events)} époques conditionnellement sensibles sans baisse correspondante. Il s’agit d’un indice de contrôle dépendant du modèle, pas d’une exclusion définitive de la période.`)}</p>
    <p>${tr(`${esc(m.period_hypotheses)} Periodenhypothesen untersucht. Die freie Phasenoptimierung an diesen Perioden ersetzt keine vollständige blinde Suche.`, `${esc(m.period_hypotheses)} period hypotheses examined. Free phase optimisation at these periods does not replace a complete blind search.`, `${esc(m.period_hypotheses)} hypothèses de période examinées. L’optimisation libre de la phase à ces périodes ne remplace pas une recherche aveugle complète.`)}</p>
    ${(m.excluded_sectors || []).length ? `<p>${tr('Ohne nutzbare Referenzphotometrie und deshalb ausgeschlossen', 'Excluded because no usable reference photometry is available', 'Exclus faute de photométrie de référence exploitable')}: ${m.excluded_sectors.map((s) => `S${esc(s.sector)}`).join(', ')}. ${tr('Diese Abschnitte liefern keinen negativen Transitnachweis.', 'These sectors do not provide evidence against a transit.', 'Ces secteurs n’apportent aucune preuve contre un transit.')}</p>` : ''}
    <p><strong>${tr('Empfindlichkeit', 'Sensitivity', 'Sensibilité')}:</strong> ${tr(`${esc(m.injection_trials)} künstliche trapezförmige Ereignisse zu bekannten Zeiten. Getestet wurden die Katalogtiefe und die Tiefe der beobachteten Absenkung. Erkannt bedeutet: diagnostisches SNR ≥ 3 und mindestens 50 % der eingefügten Tiefe zusätzlich wiedergefunden.`, `${esc(m.injection_trials)} injected trapezoidal events at known times. Both the catalogue depth and the depth of the observed dip were tested. Recovered means: diagnostic SNR ≥ 3 and at least 50 % of the injected depth additionally recovered.`, `${esc(m.injection_trials)} événements trapézoïdaux injectés à des instants connus. La profondeur du catalogue et celle de la baisse observée ont été testées. Retrouvé signifie : SNR diagnostique ≥ 3 et au moins 50 % de la profondeur injectée retrouvée en plus.`)}</p>
    <details><summary>${tr('Einfügungsversuche pro Sektor anzeigen', 'Show injection trials per sector', 'Afficher les injections par secteur')}</summary><ul>${(m.sensitivity_controls || []).map((r) => `<li>S${esc(r.sector)} · ${r.depth_label === 'catalogue_apparent_depth' ? tr('Katalogtiefe', 'catalogue depth', 'profondeur du catalogue') : tr('beobachtete Tiefe', 'observed depth', 'profondeur observée')}: ${esc(r.recoveries)}/${esc(r.trials)} ${tr('erkannt', 'recovered', 'retrouvés')}${Number.isFinite(r.recovery_fraction) ? ` (${(100 * r.recovery_fraction).toFixed(0)} %)` : ''}</li>`).join('')}</ul></details>
    <p>${esc(localizeText(m.limitations_de))}</p><p>${esc(localizeText(m.next_step_de))}</p>
    ${plots.map((p) => `<a href="${esc(p)}" target="_blank" rel="noopener noreferrer">${p.endsWith('_prf.png') ? tr('PRF-Quellenmodell', 'PRF source model', 'Modèle de source PRF') : tr('Ereignisse und Einfügungstests', 'Events and injection tests', 'Événements et tests d’injection')}</a>`).join(' · ')}
    <p><a href="hz-deep-summary.csv" download>${tr('Vergleich der vertieft geprüften Kandidaten (CSV)', 'Comparison of the candidates reviewed in depth (CSV)', 'Comparaison des candidats examinés en profondeur (CSV)')}</a></p>
  </section>`;
}

export function renderIntegratedAnalyses(candidate) {
  const analysis = candidate?.analysisIntegration;
  if (!analysis?.sources) return '';
  const esc = escapeAnalysisText;
  const current = Object.values(analysis.sources).filter((source) => source.status === 'CURRENT').length;
  const LABELS = sourceLabels();
  const STATUS = statusLabels();
  return `<section class="vetting-progress-panel integrated-analyses">
    <details><summary><strong>${tr('Zusammengeführte Analysen', 'Integrated analyses', 'Analyses intégrées')}</strong> · ${tr(`${current} aktuelle Quellen`, `${current} current sources`, `${current} sources à jour`)} · ${analysis.reviewRequired ? tr('Nachprüfung erforderlich', 'review required', 'examen requis') : tr('keine zusätzlichen Widersprüche', 'no additional contradictions', 'aucune contradiction supplémentaire')}</summary>
    <p>${tr('Matrix, Tabelle und Detailansicht verwenden dieselbe Bewertung. Die einzelnen Methodenscores bleiben getrennt; ein hoher Zusatzscore ersetzt keine offenen Befunde.', 'Matrix, table and detail view use the same assessment. The individual method scores stay separate; a high supplementary score does not replace open findings.', 'La matrice, le tableau et la vue détaillée utilisent la même évaluation. Les scores de chaque méthode restent séparés ; un score complémentaire élevé ne remplace pas les constats ouverts.')}</p>
    <div class="vetting-progress-grid">${Object.entries(analysis.sources).map(([name, source]) => {
      const state = source.status !== 'CURRENT' || source.effect === 'SUPPLEMENTARY_ONLY' ? 'locked' : source.effect === 'REVIEW_REQUIRED' ? 'review' : 'pass';
      const metrics = Object.entries(source.metrics || {}).filter(([, value]) => value !== null && value !== undefined && value !== '')
        .filter(([key]) => name !== 'native_v3' || !['events', 'products', 'secondary_search', 'sap_pdc', 'odd_even_by_product'].includes(key))
        .filter(([key]) => name !== 'hz_deep' || !['source_model', 'nominal_period_test', 'sensitivity_controls', 'phase_optimized_bls_peaks'].includes(key))
        .map(([key, value]) => `${key}: ${typeof value === 'object' ? JSON.stringify(value) : typeof value === 'string' ? localizeText(value) : value}`).join(' · ');
      return `<article class="vetting-step status-${state}"><strong>${esc(LABELS[name] || name)}</strong>
        <span>${esc(STATUS[source.status] || source.status)}</span>
        <small>${esc({ REVIEW_REQUIRED: tr('Nachprüfung erforderlich', 'Review required', 'Examen requis'), BASE_SCORE_INPUT: tr('Teil der Kernbewertung', 'Part of the core assessment', 'Partie de l’évaluation principale'), SUPPLEMENTARY_ONLY: tr('Nur ergänzender Bericht', 'Supplementary report only', 'Rapport complémentaire uniquement'), TIMING_REVIEW_ONLY: tr('Zeitmessung; keine automatische Ablehnung', 'Timing measurement; no automatic rejection', 'Mesure de timing ; aucun rejet automatique') }[source.effect] || tr('Separater Methodenbefund', 'Separate method result', 'Résultat de méthode distinct'))}</small>
        <p>${esc(localizeText(source.result) || '')}</p><p>${esc(metrics)}</p>
        ${(source.flags || []).length ? `<p>${esc(source.flags.join(' · '))}</p>` : ''}
        ${source.path ? `<small>${esc(source.path)}<br>${esc(source.updatedAt)}</small>` : ''}</article>`;
    }).join('')}</div>
    ${(analysis.notes || []).length ? `<p>${esc(analysis.notes.map(localizeText).join(' · '))}</p>` : ''}
    </details></section>`;
}
