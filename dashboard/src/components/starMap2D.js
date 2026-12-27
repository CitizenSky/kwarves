import { state, colors, mapZoom, mapPan } from '../state.js';
import { t, formatNumber } from '../i18n.js';
import { els, data, selectedMapFocus, candidateMapColor, points2d } from '../dataLoader.js';
import { filteredMapCandidates } from './candidateList.js';
import { mapRadius, stellarPosition } from '../logic/starCoordinates.js';
import { renderDistanceScale } from './starMapScale.js';
import { candidateHzColor, isConfirmedPlanet } from '../logic/colorFor.js';
import { liveSector, isObservedNow, LIVE_SECTOR_COLOR } from '../logic/liveSector.js';
import { updateLiveSectorLegend } from './liveSectorLegend.js';

export function setupCanvas(canvas) {
  const rect = canvas.getBoundingClientRect();
  const scale = window.devicePixelRatio || 1;
  canvas.width = Math.max(1, Math.floor(rect.width * scale));
  canvas.height = Math.max(1, Math.floor(rect.height * scale));
  const ctx = canvas.getContext("2d");
  ctx.setTransform(scale, 0, 0, scale, 0, 0);
  return { ctx, width: rect.width, height: rect.height };
}

export function draw2dMap() {
  if (state.mapMode !== "2d") return;
  const { ctx, width, height } = setupCanvas(els.mapCanvas);
  if (width <= 0 || height <= 0) return;
  const candidates = filteredMapCandidates().filter((candidate) => candidate.color !== "gray" && stellarPosition(candidate));
  const selected = selectedMapFocus(candidates);
  const focus = selected ? stellarPosition(selected) : { x: 0, z: 0 };
  const pixelsPerLy = Math.max(1, Math.min(width, height)) * 0.42 * mapZoom / mapRadius(data.candidates);
  const sunX = width / 2 + mapPan.x - focus.x * pixelsPerLy;
  const sunY = height / 2 + mapPan.y + focus.z * pixelsPerLy;
  const scaleLy = renderDistanceScale(pixelsPerLy, width, "2d");
  document.getElementById("visibleCount").textContent = formatNumber(candidates.length);
  points2d.length = 0;
  ctx.clearRect(0, 0, width, height);
  const gradient = ctx.createRadialGradient(width * 0.5, height * 0.5, 20, width * 0.5, height * 0.5, width * 0.7);
  gradient.addColorStop(0, "#18282b");
  gradient.addColorStop(1, "#0c1416");
  ctx.fillStyle = gradient;
  ctx.fillRect(0, 0, width, height);

  ctx.strokeStyle = "rgba(255,255,255,0.08)";
  ctx.lineWidth = 1;
  const ringStep = scaleLy * pixelsPerLy;
  const farthestCorner = Math.hypot(Math.max(sunX, width - sunX), Math.max(sunY, height - sunY));
  const nearestEdge = Math.hypot(Math.max(0, -sunX, sunX - width), Math.max(0, -sunY, sunY - height));
  for (let r = Math.max(1, Math.ceil(nearestEdge / ringStep)) * ringStep; r < farthestCorner; r += ringStep) {
    ctx.beginPath();
    ctx.arc(sunX, sunY, r, 0, Math.PI * 2);
    ctx.stroke();
  }

  const plotted = [];
  const live = liveSector();
  updateLiveSectorLegend(live, candidates.filter((candidate) => isObservedNow(candidate, live)).length);
  candidates.forEach((candidate) => {
    const position = stellarPosition(candidate);
    const x = sunX + position.x * pixelsPerLy;
    const y = sunY - position.z * pixelsPerLy;
    if (x < -30 || x > width + 30 || y < -30 || y > height + 30) return;
    const isSelected = state.selected && state.selected.tic === candidate.tic;
    var size = Math.max(0.9, Math.min(2.4, Math.sqrt(candidate.snr || 1) * 0.23 + 0.5));
    const confirmed = isConfirmedPlanet(candidate);
    if (confirmed) size = Math.max(size, 2.6);
    if (isSelected) size = Math.max(size, 2.8);
    plotted.push({ x, y, size, candidate, isSelected, confirmed, observedNow: isObservedNow(candidate, live) });
  });

  // draw small points first (better layering)
  plotted.sort(function (a, b) { return (a.confirmed - b.confirmed) || (a.size - b.size); });

  for (var i = 0; i < plotted.length; i++) {
    var p = plotted[i];
    ctx.globalAlpha = p.confirmed ? 1 : 0.75;
    ctx.beginPath();
    ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
    ctx.fillStyle = candidateMapColor(p.candidate);
    ctx.fill();

    // subtle glow for selected point
    if (p.isSelected) {
      ctx.globalAlpha = 0.18;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.size + 1.8, 0, Math.PI * 2);
      ctx.fillStyle = "#fff";
      ctx.fill();
      ctx.globalAlpha = 1;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
      ctx.strokeStyle = "rgba(255,255,255,0.85)";
      ctx.lineWidth = 1.2;
      ctx.stroke();
    }
    if (p.confirmed) {
      ctx.globalAlpha = 0.9;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.size + 3.2, 0, Math.PI * 2);
      ctx.strokeStyle = colors.confirmed;
      ctx.lineWidth = 1.2;
      ctx.stroke();
    }
    const hzColor = candidateHzColor(p.candidate);
    if (hzColor) {
      ctx.globalAlpha = 1;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.size + 1.6, 0, Math.PI * 2);
      ctx.strokeStyle = hzColor;
      ctx.lineWidth = 0.9;
      ctx.stroke();
    }
    // TESS is observing this star in the running sector (temporary marker, logic/liveSector.js)
    // a small white dot at the upper right of the star, not a ring around it
    if (p.observedNow) {
      const offset = (p.size + 1.8) * Math.SQRT1_2;
      ctx.globalAlpha = 0.95;
      ctx.beginPath();
      ctx.arc(p.x + offset, p.y - offset, 1.0, 0, Math.PI * 2);
      ctx.fillStyle = LIVE_SECTOR_COLOR;
      ctx.fill();
    }
  }
  ctx.globalAlpha = 1;

  plotted.forEach(function (p) {
    points2d.push({ x: p.x, y: p.y, radius: p.size + 8, candidate: p.candidate });
  });

  ctx.beginPath();
  ctx.arc(sunX, sunY, 11, 0, Math.PI * 2);
  ctx.fillStyle = "rgba(244, 201, 109, 0.16)";
  ctx.fill();
  ctx.beginPath();
  ctx.arc(sunX, sunY, 4.5, 0, Math.PI * 2);
  ctx.fillStyle = colors.sun;
  ctx.fill();
  ctx.beginPath();
  ctx.arc(sunX, sunY, 7, 0, Math.PI * 2);
  ctx.strokeStyle = "rgba(255, 242, 212, 0.78)";
  ctx.lineWidth = 1.2;
  ctx.stroke();

  ctx.fillStyle = "rgba(255,255,255,0.72)";
  ctx.font = "700 12px Inter, system-ui, sans-serif";
  ctx.fillText(t("chart_legend_map"), 14, 22);
}

