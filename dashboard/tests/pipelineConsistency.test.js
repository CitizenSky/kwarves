import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import crypto from 'node:crypto';
import { describe, expect, it } from 'vitest';

const dashboardRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const projectRoot = path.resolve(dashboardRoot, '../..');
const matrixCsvPath = path.join(projectRoot, 'candidate_matrix/candidate_matrix.csv');
const hasLocalPipeline = fs.existsSync(matrixCsvPath);
// parts of candidateAssessment kept only in the detail file, read from main/summary_fields.py so both stay in sync
const ASSESSMENT_DETAIL_ONLY = [...fs.readFileSync(path.join(dashboardRoot, '../main/summary_fields.py'), 'utf8')
  .match(/ASSESSMENT_DETAIL_ONLY = \(([^)]*)\)/)[1].matchAll(/"([A-Za-z0-9_]+)"/g)].map((m) => m[1]);
const summaryAssessment = (a) => (a && typeof a === 'object'
  ? Object.fromEntries(Object.entries(a).filter(([k]) => !ASSESSMENT_DETAIL_ONLY.includes(k))) : a);

function readJson(relativePath) {
  return JSON.parse(fs.readFileSync(path.join(dashboardRoot, relativePath), 'utf8'));
}

// CSV field splitting with slices: building fields character by character created huge rope strings for the
// 50 kB JSON columns of 5000+ rows and exhausted the Node heap
function parseCsvLine(line) {
  const fields = [];
  let i = 0;
  while (i <= line.length) {
    if (line[i] === '"') {
      let j = i + 1;
      let value = '';
      for (;;) {
        const quote = line.indexOf('"', j);
        if (quote < 0) { value += line.slice(j); i = line.length + 1; break; }
        value += line.slice(j, quote);
        if (line[quote + 1] === '"') { value += '"'; j = quote + 2; continue; }
        i = quote + 2;  // skip closing quote and comma
        break;
      }
      fields.push(value);
    } else {
      const comma = line.indexOf(',', i);
      const stop = comma < 0 ? line.length : comma;
      fields.push(line.slice(i, stop));
      i = stop + 1;
    }
  }
  return fields;
}

function readCandidateMatrixRow(tic) {
  const header = parseCsvLine(fs.readFileSync(matrixCsvPath, 'utf8').split(/\r?\n/, 1)[0]);
  return matrixRows(header).get(Number(tic)) || null;
}

// The matrix CSV is large (300 MB with 5000+ candidates): keep only the columns a test compares, so the
// whole table never sits in memory as objects with every column.
const MATRIX_COLUMNS = ['tic_id', 'status', 'status_color', 'extended_class', 'evidence_score', 'decision_reason',
  'analysis_sources_json', 'catalogue_json'];

function matrixRows(columns) {
  const text = fs.readFileSync(matrixCsvPath, 'utf8');
  const rows = new Map();
  let start = text.indexOf('\n');
  const headers = parseCsvLine(text.slice(0, start).replace(/\r$/, ''));
  const index = columns.map((name) => headers.indexOf(name));
  const ticIndex = headers.indexOf('tic_id');
  while (start >= 0 && start < text.length - 1) {
    // CSV fields may contain line breaks inside quotes: find the end of the record by balancing quotes
    let end = start + 1;
    let quotes = 0;
    for (;;) {
      const next = text.indexOf('\n', end);
      const stop = next < 0 ? text.length : next;
      for (let i = end; i < stop; i += 1) if (text.charCodeAt(i) === 34) quotes += 1;
      end = stop;
      if (quotes % 2 === 0 || next < 0) break;
      end += 1;
    }
    const line = text.slice(start + 1, end).replace(/\r$/, '');
    if (line) {
      const values = parseCsvLine(line);
      rows.set(Number(values[ticIndex]), Object.fromEntries(columns.map((name, i) => [name, values[index[i]]])));
    }
    start = end < text.length ? end : -1;
  }
  return rows;
}

function resolveDashboardRelativePath(relativePath) {
  return path.resolve(dashboardRoot, relativePath);
}

function sha256(filePath) {
  return crypto.createHash('sha256').update(fs.readFileSync(filePath)).digest('hex');
}

describe('pipeline end-to-end consistency', () => {
  it('keeps the confirmed-control audit separate from production scores', () => {
    const audit = readJson('matrix-calibration-audit.json');
    const confirmed = readJson('candidates-summary.json').candidates.filter((c) => c.catalogueStatus === 'CONFIRMED_PLANET' && !readJson(c.detailsPath).catalogueReference?.validationReferences?.length);
    const reassessed = new Map(readJson('reassessment-v3-run.json').candidates.map((c) => [c.tic, c]));
    expect(audit.production_scores_changed).toBe(false);
    expect(audit.targets).toBe(confirmed.length);
    expect(new Set(audit.controls.map((r) => r.tic))).toEqual(new Set(confirmed.map((c) => c.tic)));
    for (const control of audit.controls) {
      const candidate = confirmed.find((c) => c.tic === control.tic);
      expect(control.score).toBe(reassessed.get(candidate.tic).previous_score);
      expect(candidate.localSignalScore).toBe(reassessed.get(candidate.tic).new_score);
      expect(Object.values(control.components).reduce((sum, value) => sum + value, 0)).toBe(control.score);
      expect(control.native_product.status).toBe('SUCCESS');
      expect(control.native_product.tic).toBe(control.tic);
      expect(control.native_comparison.fits_sha256).toMatch(/^[a-f0-9]{64}$/);
    }
  });
  it('integrates a Gaia companion review for exactly the NSS candidates without confirming planets', () => {
    const manifest = readJson('gaia-companion-run.json');
    const targets = new Map(manifest.candidates.map((r) => [r.tic, r]));
    // archived signals (confirmed planets, false positives) keep their Gaia row but need no companion review
    const archived = new Set(readJson('candidates-summary.json').candidates.filter((c) => c.investigationStatus !== 'ACTIVE').map((c) => c.tic));
    const nss = readJson('gaia-astrometry-run.json').candidates.filter((r) => r.gaia_status === 'NSS_SOLUTION_REPORTED' && !archived.has(r.tic));
    expect(targets.size).toBeGreaterThan(0);
    expect(new Set(targets.keys())).toEqual(new Set(nss.map((r) => r.tic)));
    expect(manifest.multiple_planets_established).toBe(0);
    for (const candidate of readJson('candidates-summary.json').candidates) {
      const source = readJson(candidate.detailsPath).analysisIntegration.sources.gaia_companion;
      if (!targets.has(candidate.tic)) {
        if (!archived.has(candidate.tic)) expect(source.status).toBe('NOT_COMPUTED');  // archived keep their last review
        continue;
      }
      const row = targets.get(candidate.tic);
      expect(source.status).toBe('CURRENT');
      expect(source.effect).toBe('SUPPLEMENTARY_ONLY');
      expect(source.metrics.status).toBe(row.category);
      expect(source.metrics.rv.measurement_count).toBe(row.harps_measurements);
      expect(source.metrics.multiple_planets_established).toBe(false);
      expect(source.metrics.new_planet_confirmed).toBe(false);
    }
    expect(fs.existsSync(path.join(dashboardRoot, 'lightcurves/gaia_companion_harps_review.png'))).toBe(true);
  }, 120000);
  it('publishes a Gaia review for every candidate without inferring planet multiplicity', () => {
    const manifest = readJson('gaia-astrometry-run.json');
    const candidates = readJson('candidates-summary.json').candidates;
    expect(manifest.targets).toBe(candidates.length);
    const reviewed = new Map(manifest.candidates.map((row) => [row.tic, row]));
    expect(reviewed.size).toBe(candidates.length);
    expect(manifest.planet_multiplicity_determined).toBe(0);
    for (const candidate of candidates) {
      const row = reviewed.get(candidate.tic);
      const detail = readJson(candidate.detailsPath);
      const source = detail.analysisIntegration.sources.gaia_dr3;
      expect(source.status).toBe('CURRENT');
      expect(source.metrics.status).toBe(row.gaia_status);
      expect(candidate.gaiaAstrometryStatus).toBe(row.gaia_status);
      expect(source.metrics.source_id).toBe(row.dr3_source_id);
      expect(typeof source.metrics.source_id).toBe('string');
      expect(source.metrics.planet_multiplicity_status).toBe('NOT_DETERMINABLE_FROM_DR3_CATALOGUE');
    }
  }, 120000);
  it('publishes exactly the deep review manifest and keeps summary/detail results consistent', () => {
    const manifest = readJson('hz-deep-run.json');
    const targets = new Set(manifest.candidates.map((r) => r.tic));
    expect(targets.size).toBe(manifest.targets);
    for (const c of readJson('candidates-summary.json').candidates) {
      const d = readJson(c.detailsPath);const source = d.analysisIntegration.sources.hz_deep;
      if (targets.has(c.tic)) {
        expect(source.status).toBe('STALE');
        expect(source.flags).toContain('REPLACED_BY_NATIVE_PHOTOMETRY_V3');
      }
      else expect(['NOT_COMPUTED', 'STALE']).toContain(source.status);
      expect(c.hzDeepStatus).toEqual(d.hzDeepStatus);
      if (targets.has(c.tic)) {
        expect(c.hzDeepStatus).toBeNull();
        expect(c.hzDeepSourceStatus).toBeNull();
        expect(d.matrixColor).not.toBe('GREEN');
        for (const plot of source.metrics.plot_files || []) expect(fs.existsSync(path.join(dashboardRoot, plot))).toBe(true);
      }
    }
  }, 120000);
  it('keeps the HZ follow-up replaced by native photometry and Gaia current for every HZ candidate', () => {
    const candidates = readJson('candidates-summary.json').candidates;
    const hz = candidates.filter((row) => ['KONSERVATIVE_HZ', 'OPT_HZ_INNEN'].includes(row.hz));
    expect(hz.length).toBeGreaterThan(0);
    let followed = 0;
    for (const row of candidates) {
      const detail = readJson(row.detailsPath);
      const source = detail.analysisIntegration.sources.hz_followup;
      if (hz.includes(row)) {
        // Candidates that entered the HZ after the follow-up run (survey imports, new HZ class) wait for the next one.
        if (source.status !== 'NOT_COMPUTED') {
          followed += 1;
          expect(source.status).toBe('STALE');
          expect(source.flags).toContain('REPLACED_BY_NATIVE_PHOTOMETRY_V3');
        }
        expect(row.hzFollowupStatus).toBeNull();
        expect(detail.analysisIntegration.sources.gaia_dr3.status).toBe('CURRENT');
        expect(typeof detail.gaiaSourceId).toBe('string');
        expect(detail.gaiaSourceId).toBe(detail.analysisIntegration.sources.gaia_dr3.metrics.source_id);
        for (const plot of source.metrics.plot_files || []) {
          expect(fs.existsSync(path.join(dashboardRoot, plot))).toBe(true);
        }
      } else if (source.status !== 'NOT_COMPUTED') {
        // Left the HZ after a new HZ class (TIC stellar mass): the old follow-up stays replaced, never current.
        expect(source.status).toBe('STALE');
        expect(source.flags).toContain('REPLACED_BY_NATIVE_PHOTOMETRY_V3');
      }
    }
    expect(followed).toBeGreaterThan(0);
  }, 120000);
  it('uses the canonical integrated decision in every summary, detail and matrix row', () => {
    const summary = readJson('candidates-summary.json');
    const sourceRows = hasLocalPipeline ? matrixRows(MATRIX_COLUMNS) : new Map();
    if (hasLocalPipeline) expect(sourceRows.size).toBe(summary.candidates.length);
    for (const candidate of summary.candidates) {
      const detail = readJson(candidate.detailsPath);
      const analysis = detail.analysisIntegration;
      expect(analysis.version).toBe(11);
      expect(detail.catalogueReference).toEqual(analysis.catalogue);
      for (const field of ['catalogueStatus', 'catalogueLabel', 'cataloguePlanetNames', 'catalogueToiIds']) {
        expect(candidate[field]).toEqual(detail[field]);
      }
      expect(Object.keys(analysis.sources)).toHaveLength(16);
      expect(analysis.sources.native_v3.status).toBe('CURRENT');
      expect(analysis.sources.native_v3.metrics.evidence_score).toBe(detail.localSignalScore);
      expect(detail.candidateAssessment.score).toBe(detail.evidenceScore);
      // the summary keeps a reduced assessment (main/summary_fields.py); the full one is accepted until the next stage
      expect([detail.candidateAssessment, summaryAssessment(detail.candidateAssessment)]).toContainEqual(candidate.candidateAssessment);
      if (detail.investigationStatus === 'COMPLETED_CONFIRMED') { expect(detail.evidenceScore).toBe(100); expect(detail.researchEligible).toBe(false); } else if (detail.investigationStatus === 'COMPLETED_FALSE_POSITIVE') { expect(detail.evidenceScore).toBe(0); expect(detail.researchEligible).toBe(false); expect(detail.matrixStatus).toBe('FP'); expect(['MANUAL_FALSE_POSITIVE', 'CATALOGUE_FALSE_POSITIVE']).toContain(detail.candidateAssessment.basis); } else { expect(detail.evidenceScore).toBeLessThanOrEqual(100); expect(detail.evidenceScore).toBeCloseTo(detail.candidateAssessment.signalPoints + detail.candidateAssessment.validationPoints, 6); }
      expect(Object.values(analysis.sources.native_v3.metrics.score_components).reduce((sum, n) => sum+n,0)).toBe(detail.localSignalScore);
      expect(detail.matrixStatus).toBe(analysis.decision.status);
      expect(detail.status).toBe(detail.matrixStatus);
      expect(detail.matrixColor).toBe(analysis.decision.color);
      expect(detail.color).toBe({ DARK_GREEN: 'darkgreen', GREEN: 'green', YELLOW: 'yellow', PURPLE: 'violet', RED: 'red', GRAY: 'gray' }[analysis.decision.color]);
      expect(detail.matrixClass).toBe(analysis.decision.class);
      expect(detail.evidenceScore).toBe(analysis.decision.score);
      expect(detail.finalDecision.status).toBe({ COMPLETED_CONFIRMED: 'COMPLETED_CONFIRMED', SPC: 'GREEN_SPC', SPC_ART: 'PURPLE_SPC_ART', NEEDS_MORE_DATA: 'YELLOW_RECHECK', FP: 'RED_FP', IGNORE: 'LOW_CONFIDENCE' }[analysis.decision.status]);
      for (const field of ['matrixStatus', 'matrixColor', 'matrixClass', 'evidenceScore', 'decisionReason', 'nextStep', 'analysisReviewRequired']) {
        expect(candidate[field]).toEqual(detail[field]);
      }
      expect(candidate).not.toHaveProperty('analysisIntegration');
      if (analysis.reviewRequired) {
        expect(detail.matrixColor).not.toBe('GREEN');
        expect(detail.vvtStatus).not.toBe('EXOFOP_READY');
        expect(detail.multiMethodCleanForExofop).toBe(false);
      }
      if (hasLocalPipeline) {
        const row = sourceRows.get(candidate.tic);
        expect(row.status).toBe(detail.matrixStatus);
        expect(row.status_color).toBe(detail.matrixColor);
        expect(row.extended_class).toBe(detail.matrixClass);
        expect(Number(row.evidence_score)).toBe(detail.evidenceScore);
        expect(row.decision_reason).toBe(detail.decisionReason);
        expect(JSON.parse(row.analysis_sources_json)).toEqual(analysis);
        expect(JSON.parse(row.catalogue_json)).toEqual(detail.catalogueReference);
      }
    }
  }, 120000);

  it.skipIf(!hasLocalPipeline)('keeps Candidate Matrix source fields required by dashboard vetting', () => {
    const header = parseCsvLine(fs.readFileSync(matrixCsvPath, 'utf8').split(/\r?\n/, 1)[0]);
    const requiredHeaders = [
      'tic_id',
      'evidence_score',
      'hz_status',
      'source_spc_class',
      'snr',
      'visible_transits',
      'distance_ly',
      'status',
      'status_color',
      'extended_class',
      'score_interpretation',
      'individual_transit_count',
      'visible_transit_count',
      'robust_transit_count',
      'depth_scatter_ppt',
      'median_single_transit_snr',
      'individual_transit_plot_path',
      'individual_transit_statistics_json',
      'individual_transit_events_json',
    ];

    expect(header).toEqual(expect.arrayContaining(requiredHeaders));

    const row = readCandidateMatrixRow(75878355);
    const detail = readJson('candidate-details/TIC_75878355.json');
    expect(row.tic_id).toBe('75878355');
    expect(row.status_color).toBe(detail.matrixColor);
    expect(row.extended_class).toBe(detail.matrixClass);
    expect(Number(row.evidence_score)).toBe(detail.evidenceScore);
    expect(Number(row.snr)).toBeGreaterThan(0);
    expect(Number(row.visible_transits)).toBeGreaterThanOrEqual(0);
    expect(Number(row.distance_ly)).toBeGreaterThan(0);
  });

  it('persists real Level-5 single-transit data and keeps synthetic fallback disabled', () => {
    for (const tic of [75878355, 239187696]) {
      const detail = readJson(`candidate-details/TIC_${tic}.json`);
      const stats = detail.individualTransitStatistics;
      const events = detail.individualTransitEvents.length;
      const visible = detail.individualTransitEvents.filter((event) => event.visible).length;
      const robust = detail.individualTransitEvents.filter((event) => Number(event.localSnr) >= 5 && Number(event.depthPpt) > 0).length;

      expect(stats.source).toBe('NATIVE_V3');
      expect(stats.csvAvailable).toBe(true);
      expect(stats.individualTransitCount).toBe(events);
      expect(stats.visibleTransitCount).toBe(visible);
      expect(stats.robustTransitCount).toBe(robust);
      expect(events).toBeGreaterThanOrEqual(0);
      expect(visible).toBeLessThanOrEqual(events);
      expect(robust).toBeLessThanOrEqual(visible);
      if (hasLocalPipeline) {
        const lines = fs.readFileSync(resolveDashboardRelativePath(stats.csvPath), 'utf8').trimEnd().split(/\r?\n/);
        const headers = parseCsvLine(lines.shift());
        const rows = lines.map(parseCsvLine);
        const countFlag = (name) => rows.filter((row) => /^(true|1)$/i.test(row[headers.indexOf(name)])).length;
        expect(events).toBe(rows.length);
        expect(visible).toBe(countFlag('visible'));
        expect(robust).toBe(countFlag('robust'));
      }
      expect(Number(stats.depthScatterPpt)).toBeGreaterThanOrEqual(0);
      if (visible) expect(Number(stats.medianSingleTransitSnr)).toBeGreaterThan(0);
      expect(stats.individualTransitPlotPath).toContain(`v3_TIC_${tic}_events.svg`);
      if (hasLocalPipeline) {
        expect(fs.existsSync(resolveDashboardRelativePath(stats.individualTransitPlotPath))).toBe(true);
      }

      expect(detail.individualTransitEvents).toHaveLength(events);
      expect(detail.individualTransitEvents.filter((event) => event.visible)).toHaveLength(visible);
      expect(detail.individualTransitPlotPath).toBe(stats.individualTransitPlotPath);
      expect(detail.stage2FallbackUsed).toBe(false);
      expect(String(detail.stage2ComputationStatus || '')).not.toContain('RUNTIME_FALLBACK');
    }
  });

  it('exports VVT fields and treats TTV as review signal instead of hard blocker', () => {
    const detail = readJson('candidate-details/TIC_239187696.json');

    expect(detail).toEqual(expect.objectContaining({
      vvtScore: expect.any(Number),
      vvtStatus: expect.stringMatching(/^(EXOFOP_READY|NEEDS_REVIEW|BLOCKED|WAIT_FOR_DATA)$/),
      vvtBlockingIssues: expect.any(Array),
      vvtReviewNotes: expect.any(Array),
    }));
    expect(detail.ttvStatus).toBe(detail.ttvOcMetrics.ttvStatus);
    expect(detail.vvtBlockingIssues.join(' ')).not.toMatch(/TTV|TIMING|SCATTER/i);
    if (['POSSIBLE_TTV', 'STRONG_TTV', 'IRREGULAR_TTV', 'TIMING_OR_DEPTH_SCATTER_RISK'].includes(detail.ttvStatus)) {
      expect(detail.vvtReviewNotes.join(' ')).toMatch(/manual timing review/i);
      expect(detail.vvtReviewNotes.join(' ')).toMatch(/not a hard blocker/i);
    }
  });

  it('keeps summary records lightweight and full vetting data in lazy detail records', () => {
    const summary = readJson('candidates-summary.json');
    const summaryCandidate = summary.candidates.find((candidate) => candidate.tic === 75878355);
    const detail = readJson('candidate-details/TIC_75878355.json');

    expect(summaryCandidate).toBeTruthy();
    expect(summaryCandidate.detailsPath).toBe('candidate-details/TIC_75878355.json');
    expect(summaryCandidate).toEqual(expect.objectContaining({
      tic: 75878355,
      evidenceScore: expect.any(Number),
      hz: expect.any(String),
      snr: expect.any(Number),
      visibleTransits: expect.any(Number),
      distance: expect.any(Number),
      status: expect.any(String),
      matrixClass: expect.any(String),
      displayLabels: expect.any(Array),
      vvtScore: expect.any(Number),
      vvtStatus: expect.any(String),
      hasRealLightcurve: true,
      hasRealVettingData: true,
      realVettingDataSource: 'NATIVE_V3',
    }));

    const heavyFields = [
      'individualTransitEvents',
      'individualTransitStatistics',
      'foldedLightCurveShape',
      'methodEvidenceFlags',
      'astroMonitor',
      'fullVetting',
      'spcArtStage2',
    ];
    for (const field of heavyFields) {
      expect(summaryCandidate).not.toHaveProperty(field);
      expect(detail).toHaveProperty(field);
    }
  });

  it('keeps dashboard light curves matched to their candidate TICs', () => {
    const summary = readJson('candidates-summary.json');
    const referencedDeployFiles = new Set();
    const curves = readJson('native-lightcurves.json').candidates;

    for (const candidate of summary.candidates) {
      const detail = readJson(`candidate-details/TIC_${candidate.tic}.json`);
      const deployPath = detail.lightcurveImgDeploy || detail.lightcurveImg;
      const localPath = detail.lightcurveImgLocal;

      expect(candidate.lightcurveImg).toBe(`lightcurves/v3_TIC_${candidate.tic}_lightcurve.png`);
      expect(detail.lightcurveImg).toBe(candidate.lightcurveImg);
      expect(deployPath).toBe(candidate.lightcurveImg);
      expect(localPath).toBe(candidate.lightcurveImg);

      const deployFullPath = resolveDashboardRelativePath(deployPath);
      expect(fs.existsSync(deployFullPath)).toBe(true);
      const metadata = curves[String(candidate.tic)];
      expect(metadata.points).toBeGreaterThan(0);
      const deployHash = sha256(deployFullPath);  // hashed once: 5000+ images
      expect(metadata.image_sha256).toBe(deployHash);
      expect(fs.readFileSync(deployFullPath).subarray(0, 8).toString('hex')).toBe('89504e470d0a1a0a');
      expect(metadata.event_plot).toBe(`lightcurves/v3_TIC_${candidate.tic}_events.svg`);
      expect(detail.nativeLightcurve).toEqual(metadata);
      if (hasLocalPipeline) {
        const localFullPath = resolveDashboardRelativePath(localPath);
        expect(fs.existsSync(localFullPath)).toBe(true);
        if (localFullPath !== deployFullPath) expect(sha256(localFullPath)).toBe(deployHash);
      }

      expect(referencedDeployFiles.has(path.basename(deployPath))).toBe(false);
      referencedDeployFiles.add(path.basename(deployPath));
    }

    const deployedLightcurves = fs.readdirSync(path.join(dashboardRoot, 'lightcurves'))
      .filter((fileName) => /^v3_TIC_\d+_lightcurve\.png$/.test(fileName));
    expect(deployedLightcurves.sort()).toEqual([...referencedDeployFiles].sort());
  }, 600000);

  it('serves a root deployment that points to an existing current bundle', () => {
    const indexHtml = fs.readFileSync(path.join(dashboardRoot, 'index.html'), 'utf8');
    const scriptMatch = indexHtml.match(/<script type="module" crossorigin src="\.\/(assets\/[^"]+\.js)"><\/script>/);
    const stylesheetMatch = indexHtml.match(/<link rel="stylesheet" crossorigin href="\.\/(assets\/[^"]+\.css)">/);

    expect(scriptMatch?.[1]).toBeTruthy();
    expect(stylesheetMatch?.[1]).toBeTruthy();
    expect(fs.existsSync(path.join(dashboardRoot, scriptMatch[1]))).toBe(true);
    expect(fs.existsSync(path.join(dashboardRoot, stylesheetMatch[1]))).toBe(true);
    // the built page carries the same filter buttons as the source page
    const sourceHtml = fs.readFileSync(path.join(dashboardRoot, 'index.src.html'), 'utf8');
    expect(indexHtml.match(/data-color-filter="/g)).toHaveLength(sourceHtml.match(/data-color-filter="/g).length);
    expect(indexHtml).toContain('data-color-filter="spc-prep"');
    expect(indexHtml).toContain('data-color-filter="vvt"');
    expect(indexHtml).toContain('data-color-filter="ttv"');
  });
});
