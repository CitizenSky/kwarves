import { describe, it } from 'vitest';
import assert from 'node:assert/strict';
import { distanceScale, mapRadius, stellarPosition } from './starCoordinates.js';

// Approximate catalogue coordinates in degrees and distances in light-years.
const proxima = { raDeg: 217.4292, decDeg: -62.6795, distance: 4.2465 };
const barnard = { raDeg: 269.4521, decDeg: 4.6934, distance: 5.963 };
const sirius = { raDeg: 101.2872, decDeg: -16.7161, distance: 8.60 };

function close(actual, expected, tolerance = 1e-10) {
  assert.ok(Math.abs(actual - expected) < tolerance, `${actual} ≈ ${expected}`);
}

describe('stellar map geometry', () => {
  it('uses the catalogue distance on the equatorial axes and for nearby stars', () => {
    const distance = 10;
    for (const [raDeg, decDeg, expected] of [[0, 0, [10, 0, 0]], [90, 0, [0, 10, 0]], [0, 90, [0, 0, 10]]]) {
      Object.values(stellarPosition({ raDeg, decDeg, distance }))
        .forEach((value, i) => close(value, expected[i]));
    }
    for (const star of [proxima, barnard, sirius]) {
      close(Math.hypot(...Object.values(stellarPosition(star))), star.distance);
    }
    assert.equal(mapRadius([proxima, barnard, sirius]), sirius.distance);
  });

  it('preserves three independent stellar baselines and distinguishes their XZ projections', () => {
    // Spatial reference values from d² = r₁² + r₂² − 2r₁r₂ cos(angular separation).
    for (const [first, second, spatial, projected] of [
      [proxima, barnard, 6.55871, 4.51404],
      [proxima, sirius, 9.35274, 1.30080],
      [barnard, sirius, 14.41354, 3.34508]
    ]) {
      const a = stellarPosition(first);
      const b = stellarPosition(second);
      close(Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z), spatial, 0.00001);
      close(Math.hypot(a.x - b.x, a.z - b.z), projected, 0.00001);
    }
  });

  it('recovers the direction of legacy Gaia positions and ignores invented positions', () => {
    const map = { x: 0, y: 0.32, z: 0.32 };
    const position = stellarPosition({ distance: 10, map, mapSource: 'gaia_dr3' });
    close(position.x, 0);
    close(position.y, Math.sqrt(50));
    close(position.z, Math.sqrt(50));
    assert.equal(stellarPosition({ distance: 10, map, mapSource: 'heuristic_fallback' }), null);
    assert.equal(stellarPosition({ ...sirius, distance: 0 }), null);
    assert.equal(stellarPosition({ ...sirius, decDeg: null }), null);
  });

  it('chooses a physical scale length for the current pixels per light-year', () => {
    assert.equal(distanceScale(1, 110), 100);
    assert.equal(distanceScale(5, 110), 20);
    assert.equal(distanceScale(20, 110), 5);
  });
});
