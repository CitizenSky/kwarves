import { describe, expect, it } from 'vitest';
import { renderIntegratedAnalyses, renderFocusedFollowup, renderGaiaDr3Review, renderGaiaCompanionReview, renderHzFollowup, renderHzDeep } from '../src/components/integratedAnalyses.js';

describe('Gaia companion mass and RV review', () => {
  it('keeps missing upper bounds missing and hides scatter until identity is verified', () => {
    const source = { status: 'CURRENT', metrics: {
      interpretation_de: '<model>', mass_models: [{ combination_method: 'SB1+M1', m2: '', m2_lower: '.007', m2_upper: '' }],
      rv: { measurement_count: 2, identity_status: 'IDENTITY_REQUIRES_REVIEW', rv_peak_to_peak_kms: 123.4567 }
    } };
    const candidate = { analysisIntegration: { sources: { gaia_companion: source } } };
    const html = renderGaiaCompanionReview(candidate);
    expect(html).toContain('&lt;model&gt;');
    expect(html).toContain('oben: —');
    expect(html).not.toContain('123.4567');
    expect(html).toContain('Kein Mehrplanetensystem');
    source.status = 'STALE';
    expect(renderGaiaCompanionReview(candidate)).toBe('');
  });
});
import { evaluateVvt } from '../src/logic/vvtScoring.js';
import { computeFinalDecision } from '../src/logic/finalDecision.js';
import { isVvtShortlistCandidate } from '../src/logic/candidateFilters.js';

describe('integrated analyses', () => {
  it('shows conditional deep checks without claiming calibrated completeness or a planet', () => {
    const c = { analysisIntegration: { sources: { hz_deep: { status: 'CURRENT', metrics: {
      interpretation_de: '<uncertain>', source_status: 'SOURCE_UNRESOLVED_LOW_SNR',
      nominal_period_test: { additional_covered_events: 1, additional_detections: 0, conditionally_sensitive_missing_events: 0 },
      sensitivity_controls: [{ sector: 57, depth_label: 'catalogue_apparent_depth', trials: 40, recoveries: 12, recovery_fraction: .3 }],
      plot_files: ['lightcurves/TIC_352786602_deep_prf.png', 'javascript:alert(1)']
    } } } } };
    const html = renderHzDeep(c);
    expect(html).toContain('&lt;uncertain&gt;');
    expect(html).toContain('Signal zu schwach');
    expect(html).toContain('12/40 erkannt (30 %)');
    expect(html).toContain('keine vollständige blinde Suche');
    expect(html).not.toContain('javascript:');
    c.analysisIntegration.sources.hz_deep.status = 'STALE';
    expect(renderHzDeep(c)).toBe('');
  });
  it('keeps HZ pixel detections, catalogue availability and planet validation separate', () => {
    const candidate = { analysisIntegration: { sources: { hz_followup: { status: 'CURRENT', metrics: {
      interpretation_de: '<uncertain>', usable_events: 3, detected_events: 2,
      hgca: { status: 'HGCA_ACCELERATION_REVIEW', matches: [{ HIP: '104214', chi_squared_constant_pm_2dof: 317 }] },
      harps: { status: 'MEASUREMENTS_AVAILABLE', measurement_count: 45 },
      plot_files: ['lightcurves/TIC_123_hz_pixel_0.png', 'javascript:alert(1)']
    } } } } };
    const html = renderHzFollowup(candidate);
    expect(html).toContain('&lt;uncertain&gt;');
    expect(html).toContain('bestätigt noch keinen Planeten');
    expect(html).toContain('45 öffentliche RV-Messungen');
    expect(html).toContain('kein RV-Bahnfit');
    expect(html).toContain('HIP 104214');
    expect(html).not.toContain('javascript:');
    candidate.analysisIntegration.sources.hz_followup.status = 'STALE';
    expect(renderHzFollowup(candidate)).toBe('');
  });
  it('shows distinct NSS solutions and official Gaia identity links without counting planets', () => {
    const html = renderGaiaDr3Review({ analysisIntegration: { sources: { gaia_dr3: { status: 'CURRENT', metrics: {
      nss_solutions: [{ solution_type: 'SB2', period_days: 5.9773 }, { solution_type: 'OrbitalTargetedSearch', period_days: 32.266 }],
      association: { original_source_id: '111', resolved_source_id: '222' }
    } } } } });
    expect(html).toContain('SB2: 5.97730 Tage');
    expect(html).toContain('nicht automatisch mehrere Begleiter');
    expect(html).toContain('DR2 111 → DR3 222');
  });
  it('shows Gaia diagnostics without claiming a planet or a measured orbit', () => {
    const candidate = { analysisIntegration: { sources: { gaia_dr3: { status: 'CURRENT', metrics: {
      ruwe: 1.122, astrometric_excess_noise_mas: .096, nss_query_complete: true,
      nss_rows: { orbit: 0, acceleration: 0 }, interpretation_de: '<No planet evidence>',
      source_id: '1264654395913772416', limitations_de: 'Kein Bahnfit aus Einzelmessungen'
    } } } } };
    const html = renderGaiaDr3Review(candidate);
    expect(html).toContain('0.096 mas');
    expect(html).toContain('veröffentlichte Lösungen: 0');
    expect(html).toContain('&lt;No planet evidence&gt;');
    expect(html).toContain('1264654395913772416');
    candidate.analysisIntegration.sources.gaia_dr3.metrics.nss_query_complete = false;
    expect(renderGaiaDr3Review(candidate)).toContain('nicht vollständig geklärt');
    candidate.analysisIntegration.sources.gaia_dr3.status = 'STALE';
    expect(renderGaiaDr3Review(candidate)).toBe('');
  });
  it('shows current focused findings with conditional size/HZ and only safe plot links', () => {
    const candidate = { analysisIntegration: { sources: { focused_followup: { status: 'CURRENT', metrics: {
      interpretation_de: '<risk>', product_count: 7, single_event_injection_count: 54,
      plot_files: ['lightcurves/TIC_229902009_focus_event_1.png','javascript:alert(1)']
    } } } } };
    const html = renderFocusedFollowup(candidate);
    expect(html).toContain('&lt;risk&gt;');
    expect(html).toContain('Radius und habitable Zone gelten nur unter der Annahme');
    expect(html).toContain('lightcurves/TIC_229902009_focus_event_1.png');
    expect(html).not.toContain('javascript:');
    candidate.analysisIntegration.sources.focused_followup.status = 'STALE';
    expect(renderFocusedFollowup(candidate)).toBe('');
  });
  it('shows source freshness, independent scores and safely escaped findings', () => {
    const html = renderIntegratedAnalyses({ analysisIntegration: { reviewRequired: true, sources: {
      evidence: { status: 'CURRENT', effect: 'REVIEW_REQUIRED', result: '<script>alert(1)</script>', metrics: { evidence_score: 75 }, flags: ['SAP_ONLY_SIGNAL'] },
      gp_bic: { status: 'STALE', metrics: { evidence_score: 98 } },
      tls_artifact: { status: 'NOT_COMPUTED' }
    } } });
    expect(html).toContain('Zusammengeführte Analysen');
    expect(html).toContain('Veraltet / ausgeschlossen');
    expect(html).toContain('Nicht berechnet');
    expect(html).toContain('evidence_score: 75');
    expect(html).not.toContain('<script>');
  });

  it('does not release cached green decisions when integrated findings need review', () => {
    const candidate = { analysisReviewRequired: true, finalDecision: { status: 'GREEN_SPC', vettingStage2Class: 'GREEN_SPC' } };
    const decision = computeFinalDecision(candidate);
    expect(decision.status).toBe('YELLOW_RECHECK');
    expect(decision.blockers.join(' ')).toContain('integrated analysis');
    expect(evaluateVvt(candidate).vvtStatus).not.toBe('EXOFOP_READY');
  });

  it('excludes unresolved integration findings even when a cached VVT result is ready', () => {
    const candidate = { analysisReviewRequired: true, vvtStatus: 'EXOFOP_READY', vvtScore: 99,
      evidenceScore: 99, vvtBlockingIssues: [], hasRealVettingData: true, lightcurveImg: 'real.png' };
    expect(isVvtShortlistCandidate(candidate)).toBe(false);
  });
  it('keeps a diagnostic FP label from overwriting the shared data-limited classification', () => {
    const candidate = { matrixStatus: 'NEEDS_MORE_DATA', analysisStatus: 'REVIEW_REQUIRED',
      decisionReason: 'More data needed', nextStep: 'Wait for sectors',
      finalDecision: { status: 'RED_FP', vettingStage2Class: 'RED_FP', check_tree: [{ name: 'Decision', status: 'failed' }] } };
    const decision = computeFinalDecision(candidate);
    expect(decision.status).toBe('YELLOW_RECHECK');
    expect(decision.reason).toBe('More data needed');
    expect(decision.check_tree.filter((item) => item.name === 'Decision')).toHaveLength(1);
  });
});
