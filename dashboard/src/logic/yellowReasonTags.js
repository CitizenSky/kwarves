import { t, tr, formatMaybe } from '../i18n.js';
import { localizeText } from './displayText.js';

const YELLOW_TAG_LABELS = {
  Y_NTR_LOW: ["wenige Transits", "few transits", "peu de transits"],
  Y_LONG_PERIOD: ["lange Periode", "long period", "période longue"],
  Y_DATA_GAP: ["Datenlücken", "data gaps", "lacunes de données"],
  Y_ACTIVITY_RISK: ["Sternaktivität / BY-Dra-Risiko", "stellar activity / BY Dra risk", "activité stellaire / risque BY Dra"],
  Y_SYSTEMATICS: ["mögliche Systematik", "possible systematics", "systématique possible"],
  Y_SAP_PDCSAP_MISMATCH: ["SAP/PDCSAP uneinheitlich", "SAP/PDCSAP inconsistent", "SAP/PDCSAP incohérents"],
  Y_ODD_EVEN_MISSING: ["Odd/Even noch nicht geprüft", "odd/even not yet checked", "pair/impair pas encore vérifié"],
  Y_MANUAL_REVIEW: ["manuelle Prüfung nötig", "manual review needed", "examen manuel nécessaire"],
  Y_STRONG_BUT_UNCONFIRMED: ["starkes Signal, aber noch nicht bestätigt", "strong signal, but not yet confirmed", "signal fort, mais pas encore confirmé"]
};

export function yellowTagLabel(tag) {
  const entry = YELLOW_TAG_LABELS[tag];
  return entry ? tr(...entry) : tag;
}

// Tag → label in the active language (kept for existing callers).
export const yellowTagLabels = new Proxy({}, {
  get: (_, tag) => (YELLOW_TAG_LABELS[tag] ? yellowTagLabel(tag) : undefined)
});

export function reasonTagList(tags = []) {
  return tags.length
    ? `<div class="reason-tag-list">${tags.map((tag) => `<span class="reason-tag" title="${yellowTagLabel(tag)}">${tag}</span>`).join("")}</div>`
    : `<span class="mini">${t("no_yellow_reason_tags")}</span>`;
}

export function nextCheckList(checks = []) {
  return checks.length
    ? `<div class="next-check-list">${checks.map((check) => `<span class="next-check">${localizeText(check)}</span>`).join("")}</div>`
    : `<span class="mini">${t("no_next_check")}</span>`;
}

export function candidateChip(candidate) {
  return `<button class="chip" type="button" data-stat-tic="${candidate.tic}">TIC ${candidate.tic} \u00b7 ${formatMaybe(candidate.evidenceScore, 0)}</button>`;
}
