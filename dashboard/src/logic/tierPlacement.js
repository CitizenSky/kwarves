// Tier placement of the tier list (components/tierList.js): fixed evidence thresholds; HZ candidates with an
// automatic pre-vetting (special/deep_validation/batch_vet.py) are placed by its result. Ordering aid only:
// evidence, colour and status stay unchanged.
export const TIER_ORDER = ["S", "A", "B", "C", "D"];

export function evidenceTier(candidate) {
  const evidence = Number(candidate?.evidenceScore || 0);
  if (evidence >= 70) return "S";
  if (evidence >= 60) return "A";
  if (evidence >= 50) return "B";
  if (evidence >= 40) return "C";
  return "D";
}

// automatic pre-vetting per TIC: { status: SAUBER | PRUEFEN | AUFFAELLIG | NICHT_PRUEFBAR, flags: [...] }
const prevetting = new Map();

export function setPrevetting(rows = []) {
  prevetting.clear();
  rows.forEach((row) => { if (row && row.tic != null) prevetting.set(String(row.tic), { status: row.status, flags: row.flags || [], hzTier: row.hzTier || null }); });
}

export function prevettingOf(candidate) {
  return prevetting.get(String(candidate?.tic)) || null;
}

// HZ candidates with a method-based tier (logic/hzMethodTier.js) take that tier: independent methods decide,
// the light curve can only refute. Otherwise: clean keeps the evidence tier, one soft flag ("review") moves one
// tier down, flagged goes to D; not checkable keeps the evidence tier (missing data are no evidence against a planet).
export function tierOf(candidate, vet = prevettingOf(candidate)) {
  const base = evidenceTier(candidate);
  if (!vet) return base;
  if (vet.hzTier && TIER_ORDER.includes(vet.hzTier)) return vet.hzTier;
  if (vet.status === "AUFFAELLIG") return "D";
  if (vet.status === "PRUEFEN") return TIER_ORDER[Math.min(TIER_ORDER.indexOf(base) + 1, TIER_ORDER.length - 1)];
  return base;
}

// Reference candidates (data/reference-candidates.json: known TOIs kept for comparison) are shown in their own
// sub-category and left out of the KPI tabs of the tier list, which rank our new signals only.
const referenceTics = new Set();

export function setReferenceTics(list = []) {
  referenceTics.clear();
  list.forEach((r) => { if (r && r.tic != null) referenceTics.add(String(r.tic)); });
}

export function isReferenceCandidate(candidate) {
  return referenceTics.has(String(candidate?.tic));
}
