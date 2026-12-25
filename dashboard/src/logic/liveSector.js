// Stars TESS is observing right now: the running sector from the mission table (state.js, tess-point mid-times)
// by the viewer's date, and the stars whose tess-point footprint (plannedSectors / currentSector, written by
// main/publish_tess_recheck.py) contains it. Temporary by design: when the sector ends, the marker disappears
// without a new data build. Display only, no evidence.
import { tessMission } from '../state.js';

export const LIVE_SECTOR_COLOR = "#8fb8ff";

function day(value) {
  const d = new Date(`${value}T00:00:00Z`);
  return Number.isFinite(d.getTime()) ? d : null;
}

export function liveSector(now = new Date()) {
  const today = new Date(Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate()));
  for (const row of tessMission.year8Sectors || []) {
    const start = day(row.start), end = day(row.end);
    if (start && end && start <= today && today <= end) return { sector: row.sector, start: row.start, end: row.end };
  }
  return null;
}

export function isObservedNow(candidate, sector = liveSector()) {
  if (!sector || !candidate) return false;
  const planned = Array.isArray(candidate.plannedSectors) ? candidate.plannedSectors.map(Number) : [];
  return Number(candidate.currentSector) === sector.sector || planned.includes(sector.sector);
}
