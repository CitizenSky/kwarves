// Legend entry of the star maps for the temporary "TESS is observing now" marker (logic/liveSector.js).
import { tr } from '../i18n.js';
import { formatNumber } from '../i18n.js';

function shortDate(value) {
  const [y, m, d] = String(value || '').split('-');
  return d && m && y ? `${d}.${m}.${y}` : value;
}

export function updateLiveSectorLegend(sector, count) {
  const el = typeof document !== 'undefined' ? document.getElementById('liveSectorLegend') : null;
  if (!el) return;
  if (!sector) { el.hidden = true; return; }
  el.hidden = false;
  // short label without a date: iOS Safari's data detectors made the long label tappable and swallowed the tap
  const label = el.querySelector('.live-sector-text');
  if (label) label.textContent = tr('Weißer Punkt = TESS beobachtet gerade', 'White dot = TESS observing now', 'Point blanc = TESS observe en ce moment') + ` (${formatNumber(count)})`;
  el.title = tr(
    `Weißer Punkt am Stern in der Karte, grüner Punkt in den Listen: TESS beobachtet diese Sterne gerade (Sektor ${sector.sector}, bis ${shortDate(sector.end)}). Antippen filtert Karte und Liste.`,
    `White dot next to the star on the map, green dot in the lists: TESS is observing these stars now (Sector ${sector.sector}, until ${shortDate(sector.end)}). Tap to filter map and list.`,
    `Point blanc près de l’étoile sur la carte, point vert dans les listes : TESS observe ces étoiles en ce moment (secteur ${sector.sector}, jusqu’au ${shortDate(sector.end)}). Toucher pour filtrer.`);
}
