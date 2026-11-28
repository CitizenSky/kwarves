import { describe, expect, it } from 'vitest';
import { renderIntegratedAnalyses } from '../src/components/integratedAnalyses.js';
import { evaluateVvt } from '../src/logic/vvtScoring.js';
import { computeFinalDecision } from '../src/logic/finalDecision.js';
import { isVvtShortlistCandidate } from '../src/logic/candidateFilters.js';

describe('integrated analyses', () => {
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
});
