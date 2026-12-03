import { tr } from '../i18n.js';

// RV feasibility = predicted stellar wobble if the transit is a planet (follow-up aid, no evidence).
// RV measurement = measured wobble; evidence only once an orbit fit matches the transit.

const FEASIBILITY_LABELS = {
  GREEN: ["RV machbar", "RV feasible", "VR faisable"],
  ORANGE: ["RV grenzwertig", "RV marginal", "VR limite"],
  RED: ["RV nicht machbar", "RV not feasible", "VR non faisable"],
  UNKNOWN: ["RV unbekannt", "RV unknown", "VR inconnue"],
  NOT_APPLICABLE: ["RV entfällt (False Positive)", "RV not applicable (false positive)", "VR sans objet (faux positif)"]
};

const FEASIBILITY_REASONS = {
  FEASIBLE: ["K ≥ 3 m/s und Vmag ≤ 12", "K ≥ 3 m/s and Vmag ≤ 12", "K ≥ 3 m/s et Vmag ≤ 12"],
  STAR_TOO_FAINT: ["Amplitude ausreichend, Stern aber zu lichtschwach (Vmag > 12)", "Amplitude sufficient, but the star is too faint (Vmag > 12)", "Amplitude suffisante, mais étoile trop faible (Vmag > 12)"],
  NO_VMAG: ["Amplitude ausreichend, Helligkeit unbekannt", "Amplitude sufficient, brightness unknown", "Amplitude suffisante, magnitude inconnue"],
  MARGINAL_AMPLITUDE: ["Amplitude 1–3 m/s, nur mit sehr präzisen Spektrografen messbar", "Amplitude 1–3 m/s, measurable only with very precise spectrographs", "Amplitude de 1 à 3 m/s, mesurable seulement avec des spectrographes très précis"],
  AMPLITUDE_TOO_SMALL: ["Amplitude unter 1 m/s", "Amplitude below 1 m/s", "Amplitude inférieure à 1 m/s"],
  NO_PLANET_RADIUS: ["Kein Planetenradius bekannt", "No planet radius known", "Rayon planétaire inconnu"],
  OUTSIDE_MASS_RELATION: ["Radius außerhalb 1,5–4 R⊕, Masse nicht abschätzbar", "Radius outside 1.5–4 R⊕, mass cannot be estimated", "Rayon hors de 1,5–4 R⊕, masse non estimable"],
  NO_STELLAR_MASS: ["Sternmasse unbekannt", "Stellar mass unknown", "Masse stellaire inconnue"],
  NO_PERIOD: ["Periode unbekannt", "Period unknown", "Période inconnue"],
  FALSE_POSITIVE: ["Kein Planet, daher kein Planetenwackeln", "No planet, so no planetary wobble", "Pas de planète, donc pas d’oscillation planétaire"]
};

const MEASUREMENT_LABELS = {
  NOT_MEASURED: ["nicht gemessen", "not measured", "non mesurée"],
  MEASUREMENTS_WITHOUT_ORBIT_FIT: ["Messungen vorhanden, kein Bahnfit", "measurements available, no orbit fit", "mesures disponibles, sans ajustement orbital"],
  RV_SIGNAL_MATCHES_TRANSIT: ["RV-Signal passt zum Transit", "RV signal matches the transit", "signal VR compatible avec le transit"],
  RV_SIGNAL_INCONSISTENT: ["RV-Signal widerspricht dem Transit", "RV signal contradicts the transit", "signal VR en contradiction avec le transit"]
};

const VISIBILITY = {
  GOOD: ["gut beobachtbar", "well placed", "bien placée"],
  POSSIBLE: ["beobachtbar (tief)", "observable (low)", "observable (basse)"],
  NOT_OBSERVABLE: ["nicht beobachtbar", "not observable", "non observable"]
};

const pick = (entry, fallback) => (entry ? tr(entry[0], entry[1], entry[2]) : fallback);

export function rvFeasibilityView(candidate) {
  const record = candidate?.rvFeasibility;
  const status = candidate?.rvFeasibilityStatus || record?.status || null;
  if (!status) return null;
  const k = Number.isFinite(Number(record?.kMs)) && record?.kMs !== null ? Number(record.kMs) : null;
  // a known radius outside 1.5-4 R_earth is not "unknown": the mass relation just does not apply
  const label = status === "UNKNOWN" && record?.reason === "OUTSIDE_MASS_RELATION"
    ? tr("RV nicht abschätzbar", "RV not estimable", "VR non estimable")
    : pick(FEASIBILITY_LABELS[status], status);
  const reason = pick(FEASIBILITY_REASONS[record?.reason], record?.reason || "");
  return {
    status,
    k,
    label,
    reason,
    className: `rv-${status.toLowerCase().replace(/_/g, "-")}`,
    summary: k !== null ? `${label} · K ≈ ${k.toFixed(2)} m/s` : label,
    title: [label, k !== null ? `K ≈ ${k.toFixed(2)} m/s` : "", reason,
      tr("Vorhersage aus dem Transitradius, keine Messung", "Predicted from the transit radius, not measured", "Prédiction à partir du rayon de transit, pas une mesure")]
      .filter(Boolean).join(" · ")
  };
}

// Spectrograph visibility from the declination (best altitude at culmination); follow-up aid only.
export function rvInstrumentsView(candidate) {
  const instruments = candidate?.rvFeasibility?.instruments;
  if (!instruments || typeof instruments !== "object") return null;
  const rows = Object.entries(instruments).map(([name, value]) => {
    const visibility = value?.visibility || "NOT_OBSERVABLE";
    const airmass = Number(value?.minAirmass);
    return {
      name,
      visibility,
      observable: visibility !== "NOT_OBSERVABLE",
      text: `${name} ${visibility === "NOT_OBSERVABLE" ? "–" : "✓"}`,
      title: `${name} (${value?.site || "-"}): ${pick(VISIBILITY[visibility], visibility)}`
        + (Number.isFinite(airmass) && visibility !== "NOT_OBSERVABLE" ? `, ${tr("Luftmasse", "airmass", "masse d’air")} ${airmass.toFixed(2)}` : "")
    };
  });
  const observable = rows.filter((row) => row.observable).map((row) => row.name);
  return {
    rows,
    observable,
    onlyNorth: observable.length === 1 && observable[0] === "HARPS-N",
    summary: rows.map((row) => row.text).join(" · "),
    title: rows.map((row) => row.title).join(" · ")
  };
}

export function rvMeasurementLabel(candidate) {
  const status = candidate?.rvMeasurementStatus || candidate?.rvMeasurement?.status;
  if (!status) return null;
  const count = Number(candidate?.rvMeasurement?.measurementCount) || 0;
  const label = pick(MEASUREMENT_LABELS[status], status);
  return count > 0 ? `${label} (${count})` : label;
}

export function isRvFeasible(candidate) {
  return (candidate?.rvFeasibilityStatus || candidate?.rvFeasibility?.status) === "GREEN";
}
