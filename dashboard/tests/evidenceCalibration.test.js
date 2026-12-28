import { describe, expect, it } from 'vitest';
import { calibrationBand, calibrationText, EVIDENCE_CALIBRATION } from '../src/logic/evidenceCalibration.js';

describe('evidence calibration from the benchmark', () => {
  it('maps a score to its benchmark band', () => {
    expect(calibrationBand(85).real).toBe(33);
    expect(calibrationBand(80).n).toBe(36);
    expect(calibrationBand(79.9).n).toBe(15);
    expect(calibrationBand(100).n).toBe(36);
    expect(calibrationBand(12).n).toBe(6);
    expect(calibrationBand(null)).toBe(null);
  });

  it('states counts, interval and that it is no planet probability', () => {
    const text = calibrationText(72);
    expect(text).toContain('11 von 15');
    expect(text).toContain('73 %');
    expect(text).toContain('48 %–89 %');
    expect(text).toContain('keine Planetenwahrscheinlichkeit');
  });

  it('covers every score from 0 to 100 without gaps', () => {
    for (let s = 0; s <= 100; s += 0.5) expect(calibrationBand(s)).not.toBe(null);
    expect(EVIDENCE_CALIBRATION.bands.reduce((a, b) => a + b.n, 0)).toBe(69);
  });
});
