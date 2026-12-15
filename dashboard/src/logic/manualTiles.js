// Manual tiles: the project owner sorts candidates into four own tiles (admin dropdown in the candidate card).
// Own markings only: evidence, colour and status of the pipeline stay unchanged.
// Stored in dashboard/data/manual-tiles.json (published as ./manual-tiles.json); written through the GitHub API
// with a token that only the owner keeps in their browser, so visitors can see but never change them.
import { tr } from '../i18n.js';

export const MANUAL_TILES = [
  { id: "FAVORIT", label: ["Favoriten", "Favourites", "Favoris"], note: ["besonders interessant", "particularly interesting", "particulièrement intéressant"], color: "#b88220" },
  { id: "BEOBACHTEN", label: ["Warten auf neue Daten", "Waiting for new data", "En attente de données"], note: ["neue TESS-Sektoren abwarten", "wait for new TESS sectors", "attendre de nouveaux secteurs TESS"], color: "#315dba" },
  { id: "EIGENE_PRUEFUNG", label: ["In eigener Prüfung", "Under own review", "En vérification propre"], note: ["Prüfung läuft", "review in progress", "vérification en cours"], color: "#6956c5" },
  { id: "EIGENE_ZWEIFEL", label: ["Eher kein Planet", "Probably not a planet", "Probablement pas une planète"], note: ["eigene Zweifel", "own doubts", "doutes propres"], color: "#bf3e36" },
];
const PENDING_KEY = "kwarves_manual_tiles_pending_v1"; // own changes until the deploy has published them

let published = {};
let pending = readPending();

function readPending() {
  try { return JSON.parse(localStorage.getItem(PENDING_KEY) || "{}"); } catch { return {}; }
}
function writePending() {
  try { localStorage.setItem(PENDING_KEY, JSON.stringify(pending)); } catch { /* private mode */ }
}

export function tileLabel(tile) {
  return tr(...tile.label);
}

export async function loadManualTiles() {
  try {
    const response = await fetch(`./manual-tiles.json?v=${Date.now()}`);
    published = response.ok ? (await response.json()).assignments || {} : {};
  } catch { published = {}; }
  // a pending change is dropped once the published file shows the same value
  for (const [tic, id] of Object.entries(pending)) if ((published[tic] ?? null) === id) delete pending[tic];
  writePending();
}

export function assignments() {
  const merged = { ...published, ...pending };
  for (const tic of Object.keys(merged)) if (!merged[tic]) delete merged[tic];
  return merged;
}

export function manualTileOf(tic) {
  return assignments()[String(tic)] || null;
}

export function setPendingAssignment(tic, id) {
  pending[String(tic)] = id || null;
  writePending();
}

export function isPending(tic) {
  return Object.prototype.hasOwnProperty.call(pending, String(tic));
}
