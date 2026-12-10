import { formatNumber, t } from '../i18n.js';
import { distanceScale } from '../logic/starCoordinates.js';

export function renderDistanceScale(pixelsPerLy, width, mode) {
  const scale = document.getElementById("stellarDistanceScale");
  const distance = distanceScale(pixelsPerLy, Math.min(110, width / 3));
  if (scale && width > 0) {
    scale.firstElementChild.textContent = t(`map_scale_${mode}`, { distance: formatNumber(distance) });
    scale.lastElementChild.style.width = `${distance * pixelsPerLy}px`;
  }
  return distance;
}
