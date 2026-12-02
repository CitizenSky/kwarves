import { tr } from '../i18n.js';

// Single-transit search: lone or paired transit-like events that a periodic search misses.
// A detection is a follow-up target, never evidence for a planet.

const STATUS_LABELS = {
  SINGLE_TRANSIT: ["Einzeltransit", "Single transit", "Transit unique"],
  DUO_TRANSIT: ["Doppeltransit", "Duo transit", "Double transit"],
  MULTI_TRANSIT: ["Mehrere Einzelevents", "Multiple single events", "Plusieurs événements isolés"],
  SYSTEMATICS_ONLY: ["Nur Systematik-Events", "Systematics only", "Seulement des systématiques"],
  NO_EVENT: ["Kein Einzelevent ≥ 7σ", "No single event ≥ 7σ", "Aucun événement isolé ≥ 7σ"],
  NO_DATA: ["Keine Daten", "No data", "Aucune donnée"]
};

const FLAG_LABELS = {
  DURATION_INCONSISTENT_WITH_GAPS: ["Dauer passt nicht zu den erlaubten Perioden (streifend oder exzentrisch?)", "Duration does not fit the allowed periods (grazing or eccentric?)", "Durée incompatible avec les périodes permises (rasant ou excentrique ?)"],
  DURATION_INCONSISTENT_WITH_ALIASES: ["Dauer passt zu keinem Alias (streifend oder exzentrisch?)", "Duration fits no alias (grazing or eccentric?)", "Durée incompatible avec les alias (rasant ou excentrique ?)"],
  NO_CONSISTENT_PERIOD: ["Keine Periode passt zu allen Events", "No period fits all events", "Aucune période ne convient à tous les événements"],
  TOO_LARGE_FOR_PLANET: ["Zu tief für einen Planeten", "Too deep for a planet", "Trop profond pour une planète"],
  SATURATED_STAR: ["Stern übersättigt (TESS-Helligkeit < 6) – Einzelevents unsicher", "Saturated star (TESS mag < 6) – single events unreliable", "Étoile saturée (mag TESS < 6) – événements isolés peu fiables"],
  BLENDED_APERTURE: ["Messöffnung stark überlagert (CROWDSAP < 0,8)", "Aperture strongly blended (CROWDSAP < 0.8)", "Ouverture fortement contaminée (CROWDSAP < 0,8)"]
};

const DETECTIONS = new Set(["SINGLE_TRANSIT", "DUO_TRANSIT", "MULTI_TRANSIT"]);
const pick = (entry, fallback) => (entry ? tr(entry[0], entry[1], entry[2]) : fallback);
const finite = (value) => (value !== null && value !== undefined && Number.isFinite(Number(value)) ? Number(value) : null);

// Our long-period search. Not the legacy field singleTransitStatus of the SPC-ART stage
// (STABLE / NEEDS_REVIEW / NOT_REPRODUCIBLE), which describes the individual-transit check.
export function singleTransitStatus(candidate) {
  return candidate?.singleTransitSearchStatus || candidate?.singleTransitSearch?.status || null;
}

export function isSingleTransitDetection(candidate) {
  return DETECTIONS.has(singleTransitStatus(candidate));
}

export function periodRangeText(search) {
  const low = finite(search?.periodLowDays);
  const high = finite(search?.periodHighDays);
  if (low === null) return "-";
  if (high === null || high >= 999) return `P ≥ ${low.toFixed(1)} d`;
  if (Math.abs(high - low) < 0.05) return `P ≈ ${low.toFixed(2)} d`;
  return `P ${low.toFixed(1)}–${high.toFixed(1)} d`;
}

export function singleTransitView(candidate) {
  const search = candidate?.singleTransitSearch;
  const status = singleTransitStatus(candidate);
  if (!status) return null;
  const hz = finite(search?.hzProbabilityOptimistic);
  const label = pick(STATUS_LABELS[status], status);
  const detection = DETECTIONS.has(status);
  const hzText = hz !== null ? tr(`HZ-Wahrscheinlichkeit ${Math.round(hz * 100)} %`, `HZ probability ${Math.round(hz * 100)}%`, `probabilité ZH ${Math.round(hz * 100)} %`) : "";
  const flags = (search?.flags || []).map((flag) => pick(FLAG_LABELS[flag], flag));
  const caveat = tr("Folgeziel, keine Evidenz", "Follow-up target, not evidence", "Cible de suivi, pas une preuve");
  return {
    status,
    label,
    detection,
    hz,
    hzText,
    periodText: detection ? periodRangeText(search) : "",
    eventText: detection && search?.depthPpm ? `${search.depthPpm} ppm · ${search.durationHours ?? "-"} h · SNR ${search.snr ?? "-"}` : "",
    flags,
    className: `single-${status.toLowerCase().replace(/_/g, "-")}`,
    summary: [label, detection ? periodRangeText(search) : "", hzText].filter(Boolean).join(" · "),
    title: [label, ...flags, caveat].join(" · ")
  };
}
