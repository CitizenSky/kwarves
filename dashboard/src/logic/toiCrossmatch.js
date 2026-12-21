// TOI hosts among our stars (special/catalogue/toi_crossmatch.py, data: data/toi-crossmatch.json): which TOI the star
// has, its TESS disposition and whether our signal is that TOI. Shown as a badge in the candidate list; no evidence.
import { tr } from '../i18n.js';

const matches = new Map();

export function setToiCrossmatch(data = {}) {
  matches.clear();
  Object.entries(data || {}).forEach(([tic, entry]) => { if (entry && entry.toi) matches.set(String(tic), entry); });
}

export function toiOf(candidate) {
  return matches.get(String(candidate?.tic)) || null;
}

const RELATION = {
  SAME: ["unser Signal ist dieser TOI", "our signal is this TOI", "notre signal est ce TOI"],
  SAME_SINGLE: ["unser Signal ist dieser TOI (Einzeltransit)", "our signal is this TOI (single transit)", "notre signal est ce TOI (transit unique)"],
  ANCHORED: ["unser Ereignis ist ein Transit dieses TOI, unsere Periode stimmt nicht", "our event is a transit of this TOI, our period is wrong", "notre événement est un transit de ce TOI, notre période est fausse"],
  OTHER: ["anderes Signal als der TOI", "a signal other than the TOI", "un signal autre que le TOI"],
};

// badge text "TOI-1683.01 · CP" and a tooltip with the relation to our signal
export function toiBadge(candidate) {
  const m = toiOf(candidate);
  if (!m) return null;
  const relation = RELATION[m.relation] ? tr(...RELATION[m.relation]) : m.relation;
  const others = (m.allTois || []).length > 1 ? ` · ${tr("alle", "all", "tous")}: ${m.allTois.join(", ")}` : "";
  return { text: `TOI-${m.toi} · ${m.disposition}`, title: `${relation}${m.detail ? ` (${m.detail})` : ""}${others}`, other: m.relation === "OTHER" };
}
