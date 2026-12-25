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

// Where the period on a reference card comes from: found by our own search, or taken from ExoFOP because our own
// period was wrong (ANCHORED) or a multiple / fraction of the TOI period (SAME with a factor). OTHER: no reference.
export function provenanceOf(tic) {
  const m = matches.get(String(tic));
  if (!m) return null;
  if (m.relation === "SAME_SINGLE") {
    // our period counts as our own only when our deep check measured at least two transits and none is missing
    // (ownDips / epochsWithoutDip from special/deep_validation via toi_crossmatch.py); otherwise it is unproven
    const dips = Number(m.ownDips), missing = Number(m.epochsWithoutDip);
    if (m.ownDips != null && dips >= 2 && missing === 0) {
      return { own: true, text: tr(`Periode: eigene, ${dips} gemessene Transits (bei ExoFOP nur Einzeltransit ohne Periode)`, `Period: our own, ${dips} measured transits (ExoFOP lists a single transit without period)`, `Période : la nôtre, ${dips} transits mesurés (ExoFOP ne liste qu’un transit unique sans période)`) };
    }
    if (m.ownDips != null && missing > 0) {
      return { own: false, text: tr(`Einzeltransit selbst gefunden; unsere Periode ist nicht belegt: ${dips} gemessener Transit, an ${missing} Terminen mit Daten kein Transit`, `Single transit found by us; our period is not established: ${dips} measured transit, no transit at ${missing} times with data`, `Transit unique trouvé par nous ; notre période n’est pas établie : ${dips} transit mesuré, aucun transit à ${missing} dates avec données`) };
    }
    if (m.ownDips != null) {
      return { own: false, text: tr(`Einzeltransit selbst gefunden; unsere Periode ist nicht belegt (nur ${dips} gemessener Transit)`, `Single transit found by us; our period is not established (only ${dips} measured transit)`, `Transit unique trouvé par nous ; notre période n’est pas établie (seulement ${dips} transit mesuré)`) };
    }
    return { own: false, text: tr("Einzeltransit selbst gefunden; unsere Periode ist noch nicht geprüft", "Single transit found by us; our period has not been checked yet", "Transit unique trouvé par nous ; notre période n’a pas encore été vérifiée") };
  }
  if (m.relation === "SAME" && String(m.detail || "").startsWith("gleiche Periode")) {
    return { own: true, text: tr("Periode: eigene, stimmt mit ExoFOP überein", "Period: our own, agrees with ExoFOP", "Période : la nôtre, en accord avec ExoFOP") };
  }
  if (m.relation === "SAME") {
    return { own: false, text: tr("Transit selbst gefunden, Periode von ExoFOP (unsere war ein Vielfaches oder Bruchteil)", "Transit found by us, period from ExoFOP (ours was a multiple or fraction)", "Transit trouvé par nous, période d’ExoFOP (la nôtre était un multiple ou une fraction)") };
  }
  if (m.relation === "ANCHORED") {
    return { own: false, text: tr("Ereignis selbst gefunden, Periode von ExoFOP (unsere war falsch)", "Event found by us, period from ExoFOP (ours was wrong)", "Événement trouvé par nous, période d’ExoFOP (la nôtre était fausse)") };
  }
  return null;
}

// Evidence shown on a reference card: our evidence belongs to our own period, so it is shown only where the card shows
// that period. With an ExoFOP period (ours wrong or an alias) or an archived own signal it is "–".
export function referenceEvidence(tic, candidate = {}) {
  const source = provenanceOf(tic);
  if (source && !source.own) return "–";
  if (candidate.evidenceScore == null || candidate.investigationStatus === "COMPLETED_FALSE_POSITIVE") return "–";
  return Number(candidate.evidenceScore).toFixed(0);
}

// badge text "TOI-1683.01 · CP" and a tooltip with the relation to our signal
export function toiBadge(candidate) {
  const m = toiOf(candidate);
  if (!m) return null;
  const relation = RELATION[m.relation] ? tr(...RELATION[m.relation]) : m.relation;
  const others = (m.allTois || []).length > 1 ? ` · ${tr("alle", "all", "tous")}: ${m.allTois.join(", ")}` : "";
  return { text: `TOI-${m.toi} · ${m.disposition}`, title: `${relation}${m.detail ? ` (${m.detail})` : ""}${others}`, other: m.relation === "OTHER" };
}
