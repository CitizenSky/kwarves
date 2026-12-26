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
  const label = el.querySelector('.live-sector-text');
  if (label) {
    label.textContent = tr(
      `Silbergrauer Ring (in Listen grüner Punkt) = TESS beobachtet gerade (Sektor ${sector.sector}, bis ${shortDate(sector.end)}): ${formatNumber(count)} Sterne`,
      `Silver ring (green dot in lists) = TESS is observing now (Sector ${sector.sector}, until ${shortDate(sector.end)}): ${formatNumber(count)} stars`,
      `Anneau argenté (point vert dans les listes) = TESS observe en ce moment (secteur ${sector.sector}, jusqu’au ${shortDate(sector.end)}) : ${formatNumber(count)} étoiles`);
  }
}
