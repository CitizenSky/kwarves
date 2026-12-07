// The four manual tiles below the archive tiles: count per tile; a click opens the list of its candidates
// right below the tile (same behaviour as the archive tiles). A click on a TIC selects the candidate.
import { data } from '../dataLoader.js';
import { tr } from '../i18n.js';
import { MANUAL_TILES, assignments, tileLabel } from '../logic/manualTiles.js';

const open = new Set();

export function renderManualTiles() {
  const mount = document.getElementById("manualTiles");
  if (!mount) return;
  const byTic = new Map((data.candidates || []).map((c) => [String(c.tic), c]));
  const current = assignments();
  mount.innerHTML = MANUAL_TILES.map((tile) => {
    const rows = Object.entries(current).filter(([, id]) => id === tile.id).map(([tic]) => byTic.get(tic) || { tic: Number(tic) });
    const list = rows.map((c) => `<tr><td><button class="small-button" type="button" data-select-tic="${Number(c.tic)}">TIC ${Number(c.tic)}</button></td>
      <td>${c.evidenceScore != null ? Number(c.evidenceScore).toFixed(0) : "–"}</td><td>${c.period ? Number(c.period).toFixed(2) + " d" : "–"}</td></tr>`).join("")
      || `<tr><td colspan="3">${tr("Noch keine Kandidaten.", "No candidates yet.", "Pas encore de candidats.")}</td></tr>`;
    const isOpen = open.has(tile.id);
    return `<button class="card kpi-manual${isOpen ? " is-open" : ""}" type="button" data-manual-tile="${tile.id}" aria-expanded="${isOpen}" style="--tile:${tile.color}">
        <p class="big-number">${rows.length}</p><span class="metric-line">${tileLabel(tile)}</span><span class="kpi-note">${tr(...tile.note)}</span></button>
      <div class="kpi-manual-list"${isOpen ? "" : " hidden"}><table><thead><tr><th>TIC</th><th>${tr("Gesamt", "Overall", "Global")}</th><th>${tr("Periode", "Period", "Période")}</th></tr></thead><tbody>${list}</tbody></table></div>`;
  }).join("");
}

export function toggleManualTile(id) {
  if (open.has(id)) open.delete(id); else open.add(id);
  renderManualTiles();
}
