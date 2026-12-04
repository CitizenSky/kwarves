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
  SATURATED_STAR: ["gesättigter Stern", "saturated star", "étoile saturée"]
};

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
    flagsText: flags.map(surveyFlagText).join(", "),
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
