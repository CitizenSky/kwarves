import { tr } from '../i18n.js';
import { statusText } from './statusLabels.js';
import { gaiaDr4Text } from './gaiaReleases.js';
import { daceRvView } from './rvFeasibility.js';

// K-dwarf survey detections (dashboard/survey-detections.json, written by main/publish_survey_detections.py).
// Evidence points come from the same native reassessment as the matrix candidates (survey/native_assessment.py);
// detections stay out of the candidate list until the Mac pipeline takes them over.

const STATUS = {
  CANDIDATE: ["Kandidat (neu)", "Candidate (new)", "Candidat (nouveau)", "green"],
  SINGLE_TRANSIT_CANDIDATE: ["Einzeltransit", "Single transit", "Transit unique", "yellow"],
  REVIEW: ["Prüfen", "Review", "À vérifier", "orange"]
};

const FLAGS = {
  ONLY_TWO_TRANSITS: ["nur 2 Transite", "only 2 transits", "seulement 2 transits"],
  ODD_EVEN_REVIEW: ["Odd/Even auffällig", "odd/even mismatch", "pair/impair suspect"],
  SECONDARY_REVIEW: ["Sekundärtransit", "secondary eclipse", "éclipse secondaire"],
  DEPTH_VARIATION_REVIEW: ["Tiefe schwankt", "depth varies", "profondeur variable"],
  TOO_LARGE_FOR_PLANET: ["zu groß für einen Planeten", "too large for a planet", "trop grand pour une planète"],
  SATURATED_STAR: ["gesättigter Stern", "saturated star", "étoile saturée"],
  CENTROID_SHIFT_REVIEW: ["Lichtschwerpunkt wandert im Transit: Quelle evtl. Nachbarstern", "centroid moves in transit: source may be a neighbour star", "le photocentre se déplace pendant le transit : source peut-être voisine"]
};

const fmt = (value, digits) => Number(value).toFixed(digits);

// Catalogue status: is the signal already a known planet, TOI or eclipsing binary?
export function surveyCatalogText(row) {
  const catalog = row?.catalog;
  if (!catalog) return tr("Kataloge: noch nicht geprüft", "Catalogues: not checked yet", "Catalogues : pas encore vérifiés");
  const planet = (catalog.knownPlanets || []).find((p) => p.periodMatch);
  const toi = (catalog.tois || []).find((t) => t.periodMatch);
  const alias = (entry) => (entry?.periodMatch && entry.periodMatch !== 1 ? tr(" (bei doppelter/halber Periode)", " (at twice/half the period)", " (au double/à la moitié de la période)") : "");
  const missing = (catalog.missingSources || []).length
    ? tr(" · TESS-Doppelsternkatalog nicht erreichbar", " · TESS EB catalogue unreachable", " · catalogue EB TESS inaccessible") : "";
  switch (catalog.status) {
    case "KNOWN_PLANET":
      return tr(`Bekannter Planet: ${planet?.name || `TOI ${toi?.toi}`}`, `Known planet: ${planet?.name || `TOI ${toi?.toi}`}`, `Planète connue : ${planet?.name || `TOI ${toi?.toi}`}`) + alias(planet || toi);
    case "KNOWN_TOI":
      return tr(`Bekannter TESS-Kandidat TOI ${toi.toi}`, `Known TESS candidate TOI ${toi.toi}`, `Candidat TESS connu TOI ${toi.toi}`) + alias(toi);
    case "KNOWN_FALSE_POSITIVE":
      return toi
        ? tr(`Bekannter Fehlalarm: TOI ${toi.toi} (${toi.disposition})`, `Known false positive: TOI ${toi.toi} (${toi.disposition})`, `Faux positif connu : TOI ${toi.toi} (${toi.disposition})`)
        : tr("Bekannter Doppelstern (TESS-Katalog)", "Known eclipsing binary (TESS catalogue)", "Binaire à éclipses connue (catalogue TESS)");
    case "OTHER_SIGNAL_KNOWN": {
      const names = [...(catalog.knownPlanets || []).map((p) => `${p.name} (${fmt(p.periodDays, 2)} d)`),
        ...(catalog.tois || []).map((t) => `TOI ${t.toi} (${fmt(t.periodDays, 2)} d)`)].slice(0, 3).join(", ");
      return tr(`Neu bei bekanntem System: ${names}`, `New in a known system: ${names}`, `Nouveau dans un système connu : ${names}`) + missing;
    }
    default:
      return tr("Neu: in keinem Katalog", "New: in no catalogue", "Nouveau : dans aucun catalogue") + missing;
  }
}

export function surveyIsKnown(row) {
  return ["KNOWN_PLANET", "KNOWN_TOI", "KNOWN_FALSE_POSITIVE"].includes(row?.catalog?.status);
}

function activityText(row) {
  const act = row?.activity;
  if (!act?.prewhitened) return "";
  return tr(`aktiver Stern: Rotation ${fmt(act.rotationDays, 2)} d vor der Suche herausgerechnet`, `active star: rotation ${fmt(act.rotationDays, 2)} d removed before the search`, `étoile active : rotation ${fmt(act.rotationDays, 2)} j retirée avant la recherche`);
}

function singlePeriodText(row) {
  const period = row?.singleTransit?.period;
  if (row?.signal || !period) return "";
  const parts = [];
  if (finite(period.fromDurationDays) !== null) parts.push(tr(`aus der Transitdauer ≈ ${Math.round(period.fromDurationDays)} d`, `from the transit duration ≈ ${Math.round(period.fromDurationDays)} d`, `d’après la durée du transit ≈ ${Math.round(period.fromDurationDays)} j`));
  const ranges = (period.allowedRanges || []).slice(0, 3).map(([a, b]) => `${Math.round(a)}–${Math.round(b)} d`);
  if (ranges.length) parts.push(tr(`mit den Datenlücken verträglich: ${ranges.join(", ")}`, `consistent with the data gaps: ${ranges.join(", ")}`, `compatible avec les lacunes : ${ranges.join(", ")}`));
  return parts.length ? tr("Periode ", "Period ", "Période ") + parts.join("; ") : "";
}

const finite = (value) => (value !== null && value !== undefined && value !== "" && Number.isFinite(Number(value)) ? Number(value) : null);

export function surveyStatusLabel(status) {
  const entry = STATUS[status];
  return entry ? tr(entry[0], entry[1], entry[2]) : String(status || "-");
}

export function surveyStatusClass(status) {
  return STATUS[status]?.[3] || "gray";
}

export function surveyFlagText(flag) {
  const entry = FLAGS[flag];
  return entry ? tr(entry[0], entry[1], entry[2]) : String(flag);
}

export function surveyDetections(payload, query = "") {
  const rows = Array.isArray(payload?.detections) ? payload.detections : [];
  const text = String(query || "").trim().toLowerCase();
  if (!text) return rows;
  return rows.filter((row) => [row.tic, `tic ${row.tic}`, row.status, surveyStatusLabel(row.status), row.hz]
    .some((value) => String(value ?? "").toLowerCase().includes(text)));
}

const NATIVE_STATUS = {
  NO_NATIVE_PRODUCTS: ["keine SPOC-Daten", "no SPOC data", "pas de données SPOC"],
  OUTDATED_CORE: ["Nachprüfung veraltet", "reassessment outdated", "revérification obsolète"],
  OUTDATED_SIGNAL: ["Signal geändert", "signal changed", "signal modifié"],
  COMPLETED_CONFIRMED: ["bestätigter Planet", "confirmed planet", "planète confirmée"]
};

export function surveyEvidenceView(row) {
  const native = row?.nativeAssessment || null;
  const points = finite(row?.evidencePoints);
  if (native?.publishStatus === "CURRENT" && points !== null) {
    const rank = finite(native.matrixRank);
    const total = finite(native.matrixCandidates);
    return {
      evidenceText: tr(`${points} Punkte`, `${points} points`, `${points} points`),
      rankText: rank !== null && total ? tr(`Rang ${rank} von ${total}`, `rank ${rank} of ${total}`, `rang ${rank} sur ${total}`) : ""
    };
  }
  const entry = NATIVE_STATUS[native?.publishStatus];
  if (entry) return { evidenceText: tr(entry[0], entry[1], entry[2]), rankText: "" };
  // Single and duo transits have no period hypothesis for the native reassessment.
  if (!["CANDIDATE", "REVIEW"].includes(row?.signal?.status)) return { evidenceText: "-", rankText: "" };
  return { evidenceText: tr("ausstehend", "pending", "en attente"), rankText: "" };
}

export function surveyRowView(row) {
  const signal = row?.signal || null;
  const single = row?.singleTransit || null;
  const lead = single?.leadEvent || {};
  const period = finite(signal?.period);
  const radius = finite(signal?.planetRadiusEarth ?? lead.planetRadiusEarth);
  const snr = finite(signal?.snr ?? lead.snr);
  const distance = finite(row?.star?.distanceLy);
  const low = finite(single?.period?.lowDays);
  const high = finite(single?.period?.highDays);
  let periodText = "-";
  if (period !== null) periodText = `${period.toFixed(period < 10 ? 4 : 3)} d`;
  else if (low !== null && high !== null) periodText = `${Math.round(low)}–${Math.round(high)} d`;
  let hzText = row?.hz && row.hz !== "UNKNOWN" ? statusText(row.hz) : "-";
  if (row?.hzBorderline?.hzBorderline) hzText += ` · ${tr("HZ-Grenzfall", "HZ borderline", "cas limite ZH")}`;
  const optimistic = finite(single?.hz?.optimistic);
  if (period === null && optimistic !== null && optimistic > 0) {
    hzText = tr(`HZ-Anteil ${Math.round(optimistic * 100)} %`, `HZ share ${Math.round(optimistic * 100)} %`, `part ZH ${Math.round(optimistic * 100)} %`);
  }
  const flags = [...new Set([...(signal?.flags || []), ...(row?.starFlags || []).filter((f) => f === "SATURATED_STAR")])];
  return {
    tic: Number(row?.tic),
    status: surveyStatusLabel(row?.status),
    statusClass: surveyStatusClass(row?.status),
    ...surveyEvidenceView(row),
    distanceText: distance !== null ? `${distance.toFixed(1)} ly` : "-",
    periodText,
    radiusText: radius !== null ? `${radius.toFixed(2)} R⊕` : "-",
    snrText: snr !== null ? snr.toFixed(1) : "-",
    transitsText: signal ? `${signal.detectedEvents ?? "-"}/${signal.coveredEvents ?? "-"}` : (single?.status === "DUO_TRANSIT" ? "2" : single ? "1" : "-"),
    hzText,
    isHz: ["KONSERVATIVE_HZ", "OPT_HZ_INNEN", "OPT_HZ_AUSSEN"].includes(row?.hz) || row?.hzBorderline?.hzPossible === true,
    flagsText: [...flags.map(surveyFlagText), activityText(row), singlePeriodText(row)].filter(Boolean).join(", "),
    catalogText: surveyCatalogText(row),
    isKnown: surveyIsKnown(row),
    gaiaText: row?.gaiaDr4 ? gaiaDr4Text(row.gaiaDr4, row.gaiaReleaseComparison) : tr("Gaia DR4: noch nicht geprüft", "Gaia DR4: not checked yet", "Gaia DR4 : pas encore vérifié"),
    rvText: row?.daceRv
      ? `${tr("RV-Messungen (Archiv)", "RV measurements (archive)", "Mesures VR (archive)")}: ${daceRvView(row).text}`
      : tr("RV-Archiv: noch nicht geprüft", "RV archive: not checked yet", "Archive VR : pas encore vérifiée"),
    sectorsText: (row?.sectors || []).join(", "),
    exofopUrl: row?.exofopUrl || `https://exofop.ipac.caltech.edu/tess/target.php?id=${Number(row?.tic)}`
  };
}

export function surveyProgressText(payload) {
  const progress = payload?.progress || {};
  const searched = (Number(progress.DONE) || 0) + (Number(progress.NO_DATA) || 0);
  const total = Object.values(progress).reduce((sum, value) => sum + (Number(value) || 0), 0);
  if (!total) return tr("Der Survey hat noch keine Ergebnisse veröffentlicht.", "The survey has not published results yet.", "Le relevé n’a pas encore publié de résultats.");
  const skipped = Number(progress.KNOWN) || 0;
  return tr(
    `${searched} von ${total} Sternen durchsucht, ${skipped} mit vorhandenem Kandidaten übersprungen. Stand ${payload.surveyGenerated || "-"}.`,
    `${searched} of ${total} stars searched, ${skipped} with an existing candidate skipped. As of ${payload.surveyGenerated || "-"}.`,
    `${searched} étoiles sur ${total} analysées, ${skipped} avec un candidat existant ignorées. État ${payload.surveyGenerated || "-"}.`
  );
}

// What happens to the survey signals: new periodic ones go into the matrix (main/import_survey_candidates.py on the Mac);
// single transits are not taken over yet.
export function surveyFindsText(payload) {
  const detections = payload?.detections || [];
  if (!detections.length) return "";
  const single = detections.filter((d) => d.status === "SINGLE_TRANSIT_CANDIDATE").length;
  const periodic = detections.length - single;
  return tr(
    `${detections.length} Signale gefunden: ${periodic} periodische werden nach dem Katalogabgleich in die Matrix übernommen, wenn sie neu sind (bekannte Planeten und Fehlalarme bleiben draußen); ${single} Einzeltransits haben keine feste Periode und werden noch nicht übernommen.`,
    `${detections.length} signals found: ${periodic} periodic ones enter the matrix after the catalogue check if they are new (known planets and false positives stay out); ${single} single transits have no fixed period and are not taken over yet.`,
    `${detections.length} signaux trouvés : ${periodic} périodiques entrent dans la matrice après le recoupement des catalogues s’ils sont nouveaux (planètes connues et faux positifs exclus) ; ${single} transits uniques n’ont pas de période fixe et ne sont pas encore repris.`
  );
}

// Injection and recovery (dashboard/survey-completeness.json): share of injected planets found.
export function surveyCompletenessView(summary) {
  if (!summary?.trials) return { text: tr("Vollständigkeit: noch nicht gemessen.", "Completeness: not measured yet.", "Complétude : pas encore mesurée."), rows: [], periods: [] };
  const periods = (summary.periodBins || []).slice(0, -1).map((lo, i) => `${lo}–${summary.periodBins[i + 1]} d`);
  const radii = (summary.radiusBins || []).slice(0, -1).map((lo, i) => [lo, summary.radiusBins[i + 1]]);
  const rows = radii.map(([lo, hi]) => ({
    label: `${lo}–${hi} R⊕`,
    cells: (summary.cells || []).filter((c) => c.radius[0] === lo && c.radius[1] === hi)
      .map((c) => (c.trials ? `${Math.round(c.fraction * 100)} % (${c.trials})` : "–"))
  }));
  const found = Object.entries(summary.recovered || {}).filter(([k]) => k !== "NONE").reduce((a, [, v]) => a + v, 0);
  return {
    text: tr(`Vollständigkeit der Suche (Version ${summary.searchVersion}): ${found} von ${summary.trials} künstlichen Transits in echten Lichtkurven von ${summary.stars} Sternen wiedergefunden. Gezählt sind nur Versuche mit mindestens einem Transit in den Daten. Anteil gefunden (Anzahl Versuche) nach Planetenradius und Periode:`,
      `Search completeness (version ${summary.searchVersion}): ${found} of ${summary.trials} artificial transits in real light curves of ${summary.stars} stars recovered. Only trials with at least one transit in the data count. Share found (trials) by planet radius and period:`,
      `Complétude de la recherche (version ${summary.searchVersion}) : ${found} sur ${summary.trials} transits artificiels retrouvés dans les courbes réelles de ${summary.stars} étoiles. Seuls les essais avec au moins un transit dans les données comptent. Part trouvée (essais) selon le rayon et la période :`),
    periods,
    rows
  };
}
