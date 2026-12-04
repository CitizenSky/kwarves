import { describe, expect, it } from 'vitest';
import { surveyDetections, surveyEvidenceView, surveyProgressText, surveyRowView, surveyStatusLabel } from '../src/logic/surveyDetections.js';
import { surveyTableHtml } from '../src/components/surveyPanel.js';

const periodic = {
  tic: 101, status: 'CANDIDATE', star: { distanceLy: 42.13 }, sectors: [1, 2],
  signal: { period: 12.3456789, planetRadiusEarth: 1.42, snr: 11.27, detectedEvents: 4, coveredEvents: 5, flags: ['ODD_EVEN_REVIEW', 'DEPTH_VARIATION_REVIEW'] },
  hz: 'ZU_HEISS', hzBorderline: { hzBorderline: true, hzPossible: true }
};
const single = {
  tic: 202, status: 'SINGLE_TRANSIT_CANDIDATE', star: { distanceLy: 88 }, signal: null, hz: 'UNKNOWN',
  starFlags: ['SATURATED_STAR'],
  singleTransit: { status: 'SINGLE_TRANSIT', period: { lowDays: 31.2, highDays: 410.7 }, hz: { optimistic: 0.35 },
    leadEvent: { planetRadiusEarth: 2.1, snr: 9.4 } }
};
const payload = { surveyGenerated: '2026-12-03', progress: { DONE: 10, NO_DATA: 2, KNOWN: 5, PENDING: 3 }, detections: [periodic, single] };

describe('survey detections', () => {
  it('labels the statuses', () => {
    expect(surveyStatusLabel('CANDIDATE')).toMatch(/Kandidat|Candidate/);
    expect(surveyStatusLabel('UNKNOWN_X')).toBe('UNKNOWN_X');
  });

  it('builds a row for a periodic signal with borderline HZ', () => {
    const row = surveyRowView(periodic);
    expect(row.periodText).toBe('12.346 d');
    expect(row.radiusText).toBe('1.42 R⊕');
    expect(row.transitsText).toBe('4/5');
    expect(row.isHz).toBe(true);
    expect(row.hzText).toMatch(/Grenzfall|borderline/);
    expect(row.distanceText).toBe('42.1 ly');
    expect(row.flagsText).toMatch(/Tiefe schwankt|depth varies/);
  });

  it('shows the period range and HZ share of a single transit', () => {
    const row = surveyRowView(single);
    expect(row.periodText).toBe('31–411 d');
    expect(row.radiusText).toBe('2.10 R⊕');
    expect(row.transitsText).toBe('1');
    expect(row.hzText).toMatch(/35 %/);
    expect(row.flagsText).toMatch(/gesättigt|saturated/);
  });

  it('filters by TIC and reports progress', () => {
    expect(surveyDetections(payload, '202').map((r) => r.tic)).toEqual([202]);
    expect(surveyDetections(payload, '').length).toBe(2);
    expect(surveyProgressText(payload)).toMatch(/12 .*20/);
    expect(surveyProgressText({ detections: [] })).toMatch(/noch keine|not published/);
  });

  it('renders the table and an empty message', () => {
    expect(surveyTableHtml(payload)).toContain('TIC 101');
    expect(surveyTableHtml({ detections: [] })).toMatch(/Keine Survey-Funde|No survey detections/);
  });

  it('shows native evidence points with the matrix rank, or why there are none', () => {
    const scored = { ...periodic, signal: { ...periodic.signal, status: 'CANDIDATE' }, evidencePoints: 83,
      nativeAssessment: { publishStatus: 'CURRENT', matrixRank: 12, matrixCandidates: 2049 } };
    expect(surveyEvidenceView(scored).evidenceText).toMatch(/83/);
    expect(surveyEvidenceView(scored).rankText).toMatch(/12 .*2049/);
    expect(surveyTableHtml({ detections: [scored] })).toMatch(/83 (Punkte|points)/);
    const outdated = { ...scored, evidencePoints: 0, nativeAssessment: { publishStatus: 'OUTDATED_CORE' } };
    expect(surveyEvidenceView(outdated).evidenceText).toMatch(/veraltet|outdated/);
    expect(surveyEvidenceView({ ...scored, nativeAssessment: null }).evidenceText).toMatch(/ausstehend|pending/);
    expect(surveyEvidenceView(single).evidenceText).toBe('-');
  });

  it('writes Gaia DR4 and archive RVs as readable text, or that they are not checked yet', () => {
    const checked = { ...periodic, gaiaDr4: { status: 'NSS_SOLUTION_REPORTED', solutionTables: ['nss_two_body_orbit'] },
      gaiaReleaseComparison: { companionOrbitPeriodMatch: { period_days: 12.3457, factor: 1 } },
      daceRv: { status: 'NO_PUBLIC_DACE_DATA', evidencePoints: 0 } };
    const row = surveyRowView(checked);
    expect(row.gaiaText).toBe('Gaia DR4: Begleiter-Lösung · Gaia-Begleiterbahn P 12.346 d passt zum Transit: wahrscheinlich Doppelstern');
    expect(row.rvText).toBe('RV-Messungen (Archiv): keine öffentlichen Messungen');
    expect(surveyRowView(periodic).gaiaText).toBe('Gaia DR4: noch nicht geprüft');
    expect(surveyTableHtml({ detections: [checked] })).toMatch(/wahrscheinlich Doppelstern/);
  });
});
