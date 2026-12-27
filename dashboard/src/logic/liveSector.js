// Stars TESS is observing right now: the running sector from the mission table (state.js, tess-point mid-times)
// by the viewer's date, and the stars whose tess-point footprint (plannedSectors / currentSector, written by
// main/publish_tess_recheck.py) contains it. Temporary by design: when the sector ends, the marker disappears
// without a new data build. Display only, no evidence.
import { tessMission } from '../state.js';

export const LIVE_SECTOR_COLOR = "#f1f5f9";   // white dot next to the star in the maps (legend: "Weißer Punkt")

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

function shortDate(value) {
  const [y, m, d] = String(value || "").split("-");
  return d && m && y ? `${d}.${m}.${y}` : value;
}

// small green light next to a candidate while TESS observes its star (list, tier list, candidate card)
export function liveSectorDot(candidate, sector = liveSector(), tr = (de) => de) {
  if (!isObservedNow(candidate, sector)) return "";
  const title = tr(`TESS beobachtet gerade (Sektor ${sector.sector}, bis ${shortDate(sector.end)})`,
                   `TESS is observing now (Sector ${sector.sector}, until ${shortDate(sector.end)})`,
                   `TESS observe en ce moment (secteur ${sector.sector}, jusqu’au ${shortDate(sector.end)})`);
  return `<span class="live-dot" role="img" aria-label="${title}" title="${title}"></span>`;
}

export function isObservedNow(candidate, sector = liveSector()) {
  if (!sector || !candidate) return false;
  const planned = Array.isArray(candidate.plannedSectors) ? candidate.plannedSectors.map(Number) : [];
  return Number(candidate.currentSector) === sector.sector || planned.includes(sector.sector);
}
