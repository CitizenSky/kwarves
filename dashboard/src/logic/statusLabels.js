import { tr } from '../i18n.js';

// Readable names for pipeline status codes. The raw code stays available as tooltip and in the search.
const LABELS = {
  NATIVE_INSUFFICIENT_SIGNAL: ["Signal zu schwach", "Signal too weak", "Signal trop faible"],
  NATIVE_SECONDARY_REVIEW: ["Sekundärer Einbruch prüfen", "Check secondary dip", "Vérifier le creux secondaire"],
  NATIVE_SIGNAL_REVIEW: ["Signal in Prüfung", "Signal under review", "Signal en examen"],
  CATALOGUE_FALSE_POSITIVE: ["Katalog: False Positive", "Catalogue: false positive", "Catalogue : faux positif"],
  MANUAL_FALSE_POSITIVE: ["Manuell geprüft: kein Planet", "Checked by hand: not a planet", "Vérifié à la main : pas une planète"],
  NEEDS_MORE_DATA: ["Mehr Daten nötig", "More data needed", "Plus de données nécessaires"],
  SPC_ART: ["Starkes Signal, Artefakt möglich", "Strong signal, artifact possible", "Signal fort, artefact possible"],
  SPC_STRONG: ["Starker Kandidat", "Strong candidate", "Candidat fort"],
  SPC_FOLLOWUP_READY: ["Bereit für Nachbeobachtung", "Ready for follow-up", "Prêt pour le suivi"],
  SPC_RV_NEEDED: ["RV-Messung nötig", "RV measurement needed", "Mesure VR nécessaire"],
  FP: ["False Positive", "False positive", "Faux positif"],
  COMPLETED_CONFIRMED: ["Bestätigt, abgeschlossen", "Confirmed, closed", "Confirmé, clôturé"],
  CONFIRMED_ARCHIVE: ["Bestätigt (Archiv)", "Confirmed (archive)", "Confirmé (archive)"],
  COMPLETED_FALSE_POSITIVE: ["Fehlalarm, archiviert", "False positive, archived", "Faux positif, archivé"],
  FALSE_POSITIVE_ARCHIVE: ["Fehlalarm (Archiv)", "False positive (archive)", "Faux positif (archive)"],
  VALIDATION_PENDING: ["Validierung ausstehend", "Validation pending", "Validation en attente"],
  KONSERVATIVE_HZ: ["Konservative HZ", "Conservative HZ", "ZH conservatrice"],
  OPT_HZ_INNEN: ["Optimistische HZ (innen)", "Optimistic HZ (inner)", "ZH optimiste (intérieure)"],
  OPT_HZ_AUSSEN: ["Optimistische HZ (außen)", "Optimistic HZ (outer)", "ZH optimiste (extérieure)"],
  ZU_HEISS: ["Zu heiß für die HZ", "Too hot for the HZ", "Trop chaud pour la ZH"],
  ZU_KALT: ["Zu kalt für die HZ", "Too cold for the HZ", "Trop froid pour la ZH"]
};

export function statusText(code) {
  const entry = LABELS[String(code || "").trim()];
  return entry ? tr(entry[0], entry[1], entry[2]) : code;
}

export function hasStatusText(code) {
  return Boolean(LABELS[String(code || "").trim()]);
}

// Readable label with the raw code as tooltip; unknown codes are shown as they are.
export function statusHtml(code) {
  if (!code) return "";
  const text = statusText(code);
  return text === code ? String(code) : `<span title="${code}">${text}</span>`;
}
