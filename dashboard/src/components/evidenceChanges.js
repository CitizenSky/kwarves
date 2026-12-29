// Re-ranked candidates of the latest pipeline stage (main/evidence_changes.py -> dashboard/evidence-changes.js):
// TIC, old and new evidence, difference, rank before and after. Shown at the top of the notification panel; a click
// selects the candidate like the other notifications (data-notification-tic). Display only.
import { tr } from '../i18n.js';

export const evidenceChanges = (typeof window !== "undefined" && window.ASTRO_EVIDENCE_CHANGES) || { stages: [] };

const MAX_ROWS = 50;

// categories as the dashboard names them (matrixColor YELLOW is shown as orange)
const CATEGORY = {
  GREEN: ["Grün", "Green", "Vert"], DARK_GREEN: ["Grün (bestätigt)", "Green (confirmed)", "Vert (confirmé)"],
  YELLOW: ["Orange", "Orange", "Orange"], PURPLE: ["Violett", "Violet", "Violet"], RED: ["Rot", "Red", "Rouge"],
};

function category(value) {
  const key = String(value || "").toUpperCase();
  return CATEGORY[key] ? tr(...CATEGORY[key]) : (value || "–");
}

function num(value) {
  return value === null || value === undefined ? "–" : Number(value).toLocaleString("de-DE", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
}

function signed(value) {
  if (value === null || value === undefined) return "";
  const text = num(Math.abs(value));
  return value > 0 ? `+${text}` : value < 0 ? `−${text}` : "±0,0";
}

function stageLabel(stage) {
  const m = /^(\d{4})-(\d{2})-(\d{2})_(\d{2})(\d{2})$/.exec(stage || "");
  return m ? `${m[3]}.${m[2]}.${m[1]} ${m[4]}:${m[5]}` : (stage || "–");
}

export function latestStage(source = evidenceChanges) {
  return (source.stages || [])[0] || null;
}

export function changeRows(stage) {
  if (!stage) return [];
  const rows = (stage.changed || []).map((r) => ({ ...r, kind: "changed" }));
  const added = (stage.added || []).map((r) => ({ ...r, kind: "added", before: null, delta: null, rankBefore: null }));
  return [...rows, ...added];
}

export function renderEvidenceChanges(source = evidenceChanges) {
  const stage = latestStage(source);
  if (!stage) return "";
  const rows = changeRows(stage);
  const c = stage.counts || {};
  const head = tr(
    `Neu bewertet in der Etappe ${stageLabel(stage.stage)}: ${c.changed || 0} geändert (${c.up || 0} höher, ${c.down || 0} niedriger), ${c.categoryChanged || 0} mit anderer Kategorie, ${c.added || 0} neu`,
    `Re-ranked in the stage of ${stageLabel(stage.stage)}: ${c.changed || 0} changed (${c.up || 0} up, ${c.down || 0} down), ${c.categoryChanged || 0} changed category, ${c.added || 0} new`,
    `Réévalués lors de l’étape du ${stageLabel(stage.stage)} : ${c.changed || 0} modifiés (${c.up || 0} en hausse, ${c.down || 0} en baisse), ${c.categoryChanged || 0} changent de catégorie, ${c.added || 0} nouveaux`);
  const list = rows.slice(0, MAX_ROWS).map((r) => {
    const dir = r.kind === "added" ? "new" : (r.delta || 0) > 0 ? "up" : (r.delta || 0) < 0 ? "down" : "same";
    const evidence = r.kind === "added"
      ? `${tr("neu", "new", "nouveau")} · ${num(r.after)}`
      : `${num(r.before)} → ${num(r.after)} <span class="ev-delta ev-${dir}">${signed(r.delta)}</span>`;
    const rank = r.rankAfter ? ` · ${tr("Rang", "Rank", "Rang")} ${r.rankBefore ?? "–"} → ${r.rankAfter}` : "";
    const moved = r.kind === "changed" && r.categoryChanged !== undefined
      ? r.categoryChanged : r.kind === "changed" && r.colorBefore !== r.colorAfter;
    const cat = moved ? `<p class="ev-category">${tr("Kategorie", "Category", "Catégorie")} ${category(r.colorBefore)} → <strong>${category(r.colorAfter)}</strong></p>`
      : r.kind === "added" ? `<p>${tr("Kategorie", "Category", "Catégorie")} ${category(r.colorAfter)}</p>` : "";
    return `<button class="notification-item evidence-change${moved ? " category-change" : ""}" type="button" data-notification-tic="${r.tic}">
      <strong>TIC ${r.tic}</strong><p>${tr("Evidenz", "Evidence", "Preuve")} ${evidence}${rank}</p>${cat}</button>`;
  }).join("");
  const more = rows.length > MAX_ROWS ? `<p class="mini">${tr(`… und ${rows.length - MAX_ROWS} weitere`, `… and ${rows.length - MAX_ROWS} more`, `… et ${rows.length - MAX_ROWS} autres`)}</p>` : "";
  const empty = rows.length ? "" : `<p class="mini">${tr("Keine Evidenzwerte geändert.", "No evidence values changed.", "Aucune valeur de preuve modifiée.")}</p>`;
  return `<section class="evidence-changes"><h4>${head}</h4>${list}${more}${empty}</section>`;
}
