const radians = Math.PI / 180;

// Equatorial axes: X at RA 0°, Y at RA 90°, Z towards the north celestial pole.
export function stellarPosition(candidate) {
  let { raDeg, decDeg } = candidate;
  const { distance } = candidate;
  if (!Number.isFinite(distance) || distance <= 0) return null;

  // Older summaries only store a rounded, radially compressed Gaia vector.
  // Its angles still encode the catalogue direction. Discard its radius.
  if (raDeg === undefined && decDeg === undefined && candidate.mapSource === "gaia_dr3") {
    const { x, y, z } = candidate.map || {};
    if (![x, y, z].every(Number.isFinite) || Math.hypot(x, y, z) === 0) return null;
    raDeg = (Math.atan2(y, x) / radians + 360) % 360;
    decDeg = Math.atan2(z, Math.hypot(x, y)) / radians;
  }
  if (!Number.isFinite(raDeg) || raDeg < 0 || raDeg > 360 ||
      !Number.isFinite(decDeg) || Math.abs(decDeg) > 90) return null;

  const ra = raDeg * radians;
  const dec = decDeg * radians;
  const equatorial = distance * Math.cos(dec);
  return { x: equatorial * Math.cos(ra), y: equatorial * Math.sin(ra), z: distance * Math.sin(dec) };
}

export function mapRadius(candidates) {
  return candidates.reduce((max, candidate) =>
    stellarPosition(candidate) ? Math.max(max, candidate.distance) : max, 1);
}

export function distanceScale(pixelsPerLy, targetPixels) {
  const targetLy = targetPixels / pixelsPerLy;
  const magnitude = 10 ** Math.floor(Math.log10(targetLy));
  return ([5, 2, 1].find(step => step * magnitude <= targetLy) || 1) * magnitude;
}
