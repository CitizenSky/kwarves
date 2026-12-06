import { state } from '../state.js';
import { PIPELINE_PHRASES, PIPELINE_TEMPLATES } from './pipelineText.js';

// The decision logic (finalDecision.js, vvtScoring.js) produces English check names and
// sentences that also act as identifiers. They are translated here, at display time only.

const CHECK_LABELS = {
  "TESS Data": ["TESS-Daten", "TESS data", "Données TESS"],
  "TESS Data Status": ["TESS-Datenstatus", "TESS data status", "Statut des données TESS"],
  "Signal Detection": ["Signalerkennung", "Signal detection", "Détection du signal"],
  "Folded Light Curve": ["Gefaltete Lichtkurve", "Folded light curve", "Courbe de lumière repliée"],
  "Sector Coverage": ["Sektorabdeckung", "Sector coverage", "Couverture des secteurs"],
  "Transit Count": ["Anzahl Transits", "Transit count", "Nombre de transits"],
  "SAP/PDCSAP": ["SAP/PDCSAP", "SAP/PDCSAP", "SAP/PDCSAP"],
  "Odd/Even": ["Odd/Even", "Odd/even", "Pair/impair"],
  "Secondary Eclipse": ["Sekundäre Bedeckung", "Secondary eclipse", "Éclipse secondaire"],
  "Activity/Rotation": ["Aktivität/Rotation", "Activity/rotation", "Activité/rotation"],
  "Individual Transits": ["Einzeltransits", "Individual transits", "Transits individuels"],
  "Depth Stability": ["Tiefenstabilität", "Depth stability", "Stabilité de la profondeur"],
  "SPC_ART Stage 2": ["SPC_ART Stufe 2", "SPC_ART stage 2", "SPC_ART étape 2"],
  "Vetting Checks": ["Vetting-Prüfungen", "Vetting checks", "Contrôles de vetting"],
  "Integrated analyses": ["Zusammengeführte Analysen", "Integrated analyses", "Analyses intégrées"],
  "Decision": ["Entscheidung", "Decision", "Décision"],
  "Candidate": ["Kandidat", "Candidate", "Candidat"],
  "Known Object": ["Bekanntes Objekt", "Known object", "Objet connu"],
  "Bestätigter Planet": ["Bestätigter Planet", "Confirmed planet", "Planète confirmée"]
};

// Exact sentences: English (or German) source → [de, en, fr]
const PHRASES = {
  "No TESS sectors available": ["Keine TESS-Sektoren verfügbar", "No TESS sectors available", "Aucun secteur TESS disponible"],
  "No BLS/TLS signal detected": ["Kein BLS/TLS-Signal erkannt", "No BLS/TLS signal detected", "Aucun signal BLS/TLS détecté"],
  "No BLS/TLS signal detected.": ["Kein BLS/TLS-Signal erkannt.", "No BLS/TLS signal detected.", "Aucun signal BLS/TLS détecté."],
  "V-shape transit suggests EB rather than planet": ["V-förmiger Transit deutet eher auf einen Bedeckungsveränderlichen als auf einen Planeten hin", "V-shape transit suggests EB rather than planet", "Un transit en V suggère une binaire à éclipses plutôt qu’une planète"],
  "Asymmetric transit shape; possible blend or grazing": ["Asymmetrische Transitform; möglicher Blend oder streifender Transit", "Asymmetric transit shape; possible blend or grazing", "Forme de transit asymétrique ; blend ou transit rasant possible"],
  "Odd/Even inconsistent": ["Odd/Even inkonsistent", "Odd/even inconsistent", "Pair/impair incohérent"],
  "Odd/Even consistent": ["Odd/Even konsistent", "Odd/even consistent", "Pair/impair cohérent"],
  "Secondary eclipse detected": ["Sekundäre Bedeckung erkannt", "Secondary eclipse detected", "Éclipse secondaire détectée"],
  "No secondary eclipse": ["Keine sekundäre Bedeckung", "No secondary eclipse", "Pas d’éclipse secondaire"],
  "SAP/PDCSAP mismatch": ["SAP/PDCSAP weichen ab", "SAP/PDCSAP mismatch", "Écart SAP/PDCSAP"],
  "SAP/PDCSAP consistent": ["SAP/PDCSAP konsistent", "SAP/PDCSAP consistent", "SAP/PDCSAP cohérents"],
  "SAP/PDCSAP not compared": ["SAP/PDCSAP nicht verglichen", "SAP/PDCSAP not compared", "SAP/PDCSAP non comparés"],
  "High rotation/activity risk": ["Hohes Rotations-/Aktivitätsrisiko", "High rotation/activity risk", "Risque élevé de rotation/activité"],
  "Rotation risk: low": ["Rotationsrisiko: gering", "Rotation risk: low", "Risque de rotation : faible"],
  "Signal reproducibility": ["Reproduzierbarkeit des Signals", "Signal reproducibility", "Reproductibilité du signal"],
  "Folded Light Curve classification": ["Klassifikation der gefalteten Lichtkurve", "Folded light curve classification", "Classification de la courbe repliée"],
  "Depth stability measurement": ["Messung der Tiefenstabilität", "Depth stability measurement", "Mesure de la stabilité de la profondeur"],
  "Activity/Rotation check": ["Aktivitäts-/Rotationsprüfung", "Activity/rotation check", "Contrôle activité/rotation"],
  "Individual transit review": ["Prüfung der Einzeltransits", "Individual transit review", "Examen des transits individuels"],
  "Transit shape not computed because raw folded-light-curve metrics are missing from the data export.": ["Transitform nicht berechnet, weil die Rohmetriken der gefalteten Lichtkurve im Datenexport fehlen.", "Transit shape not computed because raw folded-light-curve metrics are missing from the data export.", "Forme du transit non calculée : les métriques brutes de la courbe repliée manquent dans l’export."],
  "Transit shape not computed because fewer than two visible transits are available.": ["Transitform nicht berechnet, weil weniger als zwei sichtbare Transits vorliegen.", "Transit shape not computed because fewer than two visible transits are available.", "Forme du transit non calculée : moins de deux transits visibles."],
  "Transit shape metric exists neither in candidate_matrix nor in Stage 2 raw measurements.": ["Die Transitform-Metrik fehlt sowohl in candidate_matrix als auch in den Rohmessungen der Stufe 2.", "Transit shape metric exists neither in candidate_matrix nor in Stage 2 raw measurements.", "La métrique de forme du transit n’existe ni dans candidate_matrix ni dans les mesures brutes de l’étape 2."],
  "Depth stability not computed because individual-transit depth measurements are missing from the data export.": ["Tiefenstabilität nicht berechnet, weil die Tiefenmessungen der Einzeltransits im Datenexport fehlen.", "Depth stability not computed because individual-transit depth measurements are missing from the data export.", "Stabilité de la profondeur non calculée : les profondeurs des transits individuels manquent dans l’export."],
  "Depth stability not computed because fewer than two visible transits are available.": ["Tiefenstabilität nicht berechnet, weil weniger als zwei sichtbare Transits vorliegen.", "Depth stability not computed because fewer than two visible transits are available.", "Stabilité de la profondeur non calculée : moins de deux transits visibles."],
  "Depth stability metric exists neither in candidate_matrix nor in Stage 2 raw measurements.": ["Die Metrik zur Tiefenstabilität fehlt sowohl in candidate_matrix als auch in den Rohmessungen der Stufe 2.", "Depth stability metric exists neither in candidate_matrix nor in Stage 2 raw measurements.", "La métrique de stabilité de la profondeur n’existe ni dans candidate_matrix ni dans les mesures brutes de l’étape 2."],
  "Review individual transits, folded light curve, depth stability, and activity/rotation.": ["Einzeltransits, gefaltete Lichtkurve, Tiefenstabilität und Aktivität/Rotation prüfen.", "Review individual transits, folded light curve, depth stability, and activity/rotation.", "Examiner les transits individuels, la courbe repliée, la stabilité de la profondeur et l’activité/rotation."],
  "Mark as false positive unless new data reproduces the signal.": ["Als False Positive markieren, sofern neue Daten das Signal nicht reproduzieren.", "Mark as false positive unless new data reproduces the signal.", "Marquer comme faux positif sauf si de nouvelles données reproduisent le signal."],
  "Move to recheck/SPC preparation after documenting Stage 2 evidence.": ["Nach Dokumentation der Stufe-2-Evidenz in Recheck/SPC-Vorbereitung verschieben.", "Move to recheck/SPC preparation after documenting Stage 2 evidence.", "Passer en revérification/préparation SPC après documentation des preuves de l’étape 2."],
  "Keep SPC_ART and resolve artifact/systematics concerns before follow-up.": ["SPC_ART beibehalten und Artefakt-/Systematikbedenken vor dem Follow-up klären.", "Keep SPC_ART and resolve artifact/systematics concerns before follow-up.", "Conserver SPC_ART et lever les doutes artefact/systématique avant le suivi."],
  "No candidate data available": ["Keine Kandidatendaten verfügbar", "No candidate data available", "Aucune donnée de candidat disponible"],
  "No TESS observations available.": ["Keine TESS-Beobachtungen verfügbar.", "No TESS observations available.", "Aucune observation TESS disponible."],
  "No TESS observations available": ["Keine TESS-Beobachtungen verfügbar", "No TESS observations available", "Aucune observation TESS disponible"],
  "Wait for TESS observations": ["Auf TESS-Beobachtungen warten", "Wait for TESS observations", "Attendre des observations TESS"],
  "No TESS data available": ["Keine TESS-Daten verfügbar", "No TESS data available", "Aucune donnée TESS disponible"],
  "Signal detection failed.": ["Signalerkennung fehlgeschlagen.", "Signal detection failed.", "Échec de la détection du signal."],
  "Folded light curve indicates EB or artifact.": ["Die gefaltete Lichtkurve deutet auf einen Bedeckungsveränderlichen oder ein Artefakt hin.", "Folded light curve indicates EB or artifact.", "La courbe repliée indique une binaire à éclipses ou un artefact."],
  "Candidate excluded from follow-up.": ["Kandidat vom Follow-up ausgeschlossen.", "Candidate excluded from follow-up.", "Candidat exclu du suivi."],
  "Signal not reproducible": ["Signal nicht reproduzierbar", "Signal not reproducible", "Signal non reproductible"],
  "SPC_ART Stage 2: signal is not reproducible in individual transits.": ["SPC_ART Stufe 2: Das Signal ist in den Einzeltransits nicht reproduzierbar.", "SPC_ART stage 2: signal is not reproducible in individual transits.", "SPC_ART étape 2 : le signal n’est pas reproductible dans les transits individuels."],
  "SPC_ART Stage 2 required: artifact/systematics concerns remain.": ["SPC_ART Stufe 2 erforderlich: Artefakt-/Systematikbedenken bestehen weiter.", "SPC_ART stage 2 required: artifact/systematics concerns remain.", "SPC_ART étape 2 requise : des doutes artefact/systématique subsistent."],
  "artifact/systematics concerns remain": ["Artefakt-/Systematikbedenken bestehen weiter", "artifact/systematics concerns remain", "des doutes artefact/systématique subsistent"],
  "Insufficient sector coverage for reliable transit detection.": ["Sektorabdeckung reicht für eine verlässliche Transiterkennung nicht aus.", "Insufficient sector coverage for reliable transit detection.", "Couverture des secteurs insuffisante pour une détection fiable."],
  "Insufficient observed transits for reliable assessment.": ["Zu wenige beobachtete Transits für eine verlässliche Bewertung.", "Insufficient observed transits for reliable assessment.", "Trop peu de transits observés pour une évaluation fiable."],
  "Starker Transit-Kandidat, aber Aktivität/Rotation ist ein kritischer Störfaktor.": ["Starker Transit-Kandidat, aber Aktivität/Rotation ist ein kritischer Störfaktor.", "Strong transit candidate, but activity/rotation is a critical confounder.", "Candidat de transit solide, mais l’activité/rotation est un facteur perturbateur critique."],
  "Weak signal with rotation/activity risk; likely false positive.": ["Schwaches Signal mit Rotations-/Aktivitätsrisiko; wahrscheinlich False Positive.", "Weak signal with rotation/activity risk; likely false positive.", "Signal faible avec risque de rotation/activité ; probablement un faux positif."],
  "Weak signal with rotation/activity risk; manual review required.": ["Schwaches Signal mit Rotations-/Aktivitätsrisiko; manuelle Prüfung erforderlich.", "Weak signal with rotation/activity risk; manual review required.", "Signal faible avec risque de rotation/activité ; examen manuel requis."],
  "Manual review required.": ["Manuelle Prüfung erforderlich.", "Manual review required.", "Examen manuel requis."],
  "Complete missing vetting checks before ExoFOP submission.": ["Fehlende Vetting-Prüfungen vor einer ExoFOP-Meldung abschließen.", "Complete missing vetting checks before ExoFOP submission.", "Terminer les contrôles de vetting manquants avant toute soumission ExoFOP."],
  "All ExoFOP checks passed.": ["Alle ExoFOP-Prüfungen bestanden.", "All ExoFOP checks passed.", "Tous les contrôles ExoFOP sont réussis."],
  "Ready for ExoFOP upload and follow-up prioritization.": ["Bereit für ExoFOP-Upload und Follow-up-Priorisierung.", "Ready for ExoFOP upload and follow-up prioritization.", "Prêt pour le dépôt ExoFOP et la priorisation du suivi."],
  "Abgeschlossen; keine weiteren Untersuchungen.": ["Abgeschlossen; keine weiteren Untersuchungen.", "Closed; no further investigation.", "Clôturé ; aucune investigation supplémentaire."],
  "Abgeschlossener Archivstatus": ["Abgeschlossener Archivstatus", "Closed archive status", "Statut d’archive clôturé"],
  "Unresolved integrated analysis findings require review": ["Offene Befunde der zusammengeführten Analysen müssen geprüft werden", "Unresolved integrated analysis findings require review", "Des résultats non résolus des analyses intégrées doivent être examinés"],
  "Missing candidate data": ["Kandidatendaten fehlen", "Missing candidate data", "Données du candidat manquantes"],
  "No TESS/lightcurve data available": ["Keine TESS-/Lichtkurvendaten verfügbar", "No TESS/lightcurve data available", "Aucune donnée TESS/courbe de lumière disponible"],
  "Transit evidence is not strong enough for VVT release": ["Die Transit-Evidenz reicht für eine VVT-Freigabe nicht aus", "Transit evidence is not strong enough for VVT release", "Les preuves de transit ne suffisent pas pour une validation VVT"],
  "Blend/contamination risk needs resolution": ["Blend-/Kontaminationsrisiko muss geklärt werden", "Blend/contamination risk needs resolution", "Le risque de blend/contamination doit être levé"],
  "Known false-positive or eclipsing-binary risk": ["Bekanntes Risiko für False Positive oder Bedeckungsveränderlichen", "Known false-positive or eclipsing-binary risk", "Risque connu de faux positif ou de binaire à éclipses"],
  "Known-object catalog match needs manual review": ["Katalogtreffer eines bekannten Objekts muss manuell geprüft werden", "Known-object catalog match needs manual review", "La correspondance avec un objet connu doit être examinée manuellement"],
  "Activity/variability risk needs resolution": ["Aktivitäts-/Variabilitätsrisiko muss geklärt werden", "Activity/variability risk needs resolution", "Le risque d’activité/variabilité doit être levé"],
  "Variability check is not complete": ["Variabilitätsprüfung ist nicht abgeschlossen", "Variability check is not complete", "Le contrôle de variabilité n’est pas terminé"],
  "No strong TTV flag": ["Kein starker TTV-Hinweis", "No strong TTV flag", "Aucun signal TTV fort"],
  "TTV check waits for more measured individual transits": ["TTV-Prüfung wartet auf weitere gemessene Einzeltransits", "TTV check waits for more measured individual transits", "Le contrôle TTV attend davantage de transits individuels mesurés"],
  "WAIT_FOR_DATA: insufficient sector or visible-transit coverage": ["WAIT_FOR_DATA: zu wenige Sektoren oder sichtbare Transits", "WAIT_FOR_DATA: insufficient sector or visible-transit coverage", "WAIT_FOR_DATA : couverture insuffisante en secteurs ou transits visibles"],
  "Manual lightcurve review": ["Manuelle Lichtkurvenprüfung", "Manual lightcurve review", "Examen manuel de la courbe de lumière"],
  "Manual review before release": ["Manuelle Prüfung vor Freigabe", "Manual review before release", "Examen manuel avant validation"],
  "No transit signal detected": ["Kein Transitsignal erkannt", "No transit signal detected", "Aucun signal de transit détecté"],
  "Signal not reproducible in individual transits": ["Signal in Einzeltransits nicht reproduzierbar", "Signal not reproducible in individual transits", "Signal non reproductible dans les transits individuels"]
};

// Templates with variable parts: regex on the source text → [de, en, fr] with $1… placeholders
const TEMPLATES = [
  [/^(\d+) TESS sector\(s\) available$/, ["$1 TESS-Sektor(en) verfügbar", "$1 TESS sector(s) available", "$1 secteur(s) TESS disponible(s)"]],
  [/^(\d+) sector\(s\) available$/, ["$1 Sektor(en) verfügbar", "$1 sector(s) available", "$1 secteur(s) disponible(s)"]],
  [/^(\d+) sector\(s\), need (\d+)\+$/, ["$1 Sektor(en), benötigt $2+", "$1 sector(s), need $2+", "$1 secteur(s), $2+ requis"]],
  [/^(\d+) visible transit\(s\)$/, ["$1 sichtbare(r) Transit(s)", "$1 visible transit(s)", "$1 transit(s) visible(s)"]],
  [/^(\d+) visible transit\(s\), need (\d+)\+$/, ["$1 sichtbare(r) Transit(s), benötigt $2+", "$1 visible transit(s), need $2+", "$1 transit(s) visible(s), $2+ requis"]],
  [/^BLS\/TLS signal detected \(SNR: ([^)]*)\)$/, ["BLS/TLS-Signal erkannt (SNR: $1)", "BLS/TLS signal detected (SNR: $1)", "Signal BLS/TLS détecté (SNR : $1)"]],
  [/^(\d+) sector\(s\), need (\d+)\+ for period ([\d.]+) days$/, ["$1 Sektor(en), benötigt $2+ für Periode $3 Tage", "$1 sector(s), need $2+ for period $3 days", "$1 secteur(s), $2+ requis pour une période de $3 jours"]],
  [/^BLS\/TLS signal detected \(Score: ([^)]*)\)$/, ["BLS/TLS-Signal erkannt (Score: $1)", "BLS/TLS signal detected (Score: $1)", "Signal BLS/TLS détecté (score : $1)"]],
  [/^Transit shape (\S+); needs Stage 2 review$/, ["Transitform $1; Prüfung in Stufe 2 nötig", "Transit shape $1; needs Stage 2 review", "Forme du transit $1 ; examen de l’étape 2 nécessaire"]],
  [/^Transit shape: (.+)$/, ["Transitform: $1", "Transit shape: $1", "Forme du transit : $1"]],
  [/^Odd\/Even: not run$/, ["Odd/Even: nicht ausgeführt", "Odd/even: not run", "Pair/impair : non exécuté"]],
  [/^Odd\/Even: (.+)$/, ["Odd/Even: $1", "Odd/even: $1", "Pair/impair : $1"]],
  [/^Secondary eclipse: not checked$/, ["Sekundäre Bedeckung: nicht geprüft", "Secondary eclipse: not checked", "Éclipse secondaire : non vérifiée"]],
  [/^Secondary eclipse: (.+)$/, ["Sekundäre Bedeckung: $1", "Secondary eclipse: $1", "Éclipse secondaire : $1"]],
  [/^Rotation risk: not assessed$/, ["Rotationsrisiko: nicht bewertet", "Rotation risk: not assessed", "Risque de rotation : non évalué"]],
  [/^Rotation risk: (.+)$/, ["Rotationsrisiko: $1", "Rotation risk: $1", "Risque de rotation : $1"]],
  [/^Folded LC: (.*?); Shape: (.*?); Depth: (.*)$/, ["Gefaltete LK: $1; Form: $2; Tiefe: $3", "Folded LC: $1; Shape: $2; Depth: $3", "Courbe repliée : $1 ; forme : $2 ; profondeur : $3"]],
  [/^Folded LC: (.*?); Activity: (.*)$/, ["Gefaltete LK: $1; Aktivität: $2", "Folded LC: $1; Activity: $2", "Courbe repliée : $1 ; activité : $2"]],
  [/^Source: (.*?); fallback=(yes|no); (.*)$/, ["Quelle: $1; Fallback=$2; $3", "Source: $1; fallback=$2; $3", "Source : $1 ; repli=$2 ; $3"]],
  [/^SPC_ART Stage 2 required: (.+)$/, ["SPC_ART Stufe 2 erforderlich: $1", "SPC_ART stage 2 required: $1", "SPC_ART étape 2 requise : $1"]],
  [/^False positive indicator: (.+)\.$/, ["Hinweis auf False Positive: $1.", "False positive indicator: $1.", "Indicateur de faux positif : $1."]],
  [/^Follow-up checks incomplete: (.+)\.$/, ["Follow-up-Prüfungen unvollständig: $1.", "Follow-up checks incomplete: $1.", "Contrôles de suivi incomplets : $1."]],
  [/^TTV status (.+)$/, ["TTV-Status $1", "TTV status $1", "Statut TTV $1"]],
  [/^(.+): manual timing review; not a hard blocker by itself$/, ["$1: manuelle Timing-Prüfung; für sich allein kein hartes Ausschlusskriterium", "$1: manual timing review; not a hard blocker by itself", "$1 : examen manuel du timing ; pas un blocage strict à lui seul"]]
];

// Pipeline sentences: exact ones by text, the ones with numbers ("#") as regular expressions.
const PIPELINE_EXACT = new Map();
const PIPELINE_NUMBERED = [];
for (const [source, ...variants] of PIPELINE_PHRASES) {
  if (source.includes("#")) {
    const pattern = new RegExp("^" + source.split("#").map((part) => part.replace(/[.*+?^${}()|[\]\\/]/g, "\\$&")).join("(-?\\d+(?:[.,]\\d+)?)") + "$");
    PIPELINE_NUMBERED.push([pattern, variants]);
  } else {
    PIPELINE_EXACT.set(source, variants);
  }
}

// English uses a decimal point; German and French keep the decimal comma of the source text.
function fillNumbers(text, values, lang = 0) {
  let index = 0;
  return text.replace(/#/g, () => {
    const value = values[index++] ?? "#";
    return lang === 1 ? value.replace(/(\d),(\d)/, "$1.$2") : value;
  });
}

function langIndex() {
  return state.lang === "en" ? 1 : state.lang === "fr" ? 2 : 0;
}

export function checkLabel(name) {
  const entry = CHECK_LABELS[name];
  return entry ? entry[langIndex()] : name;
}

export function localizeText(text) {
  if (text === null || text === undefined) return text;
  const value = String(text).trim();
  const translated = localizeSentence(value);
  if (translated !== null) return translated;
  // Long pipeline texts: translate sentence by sentence; unknown sentences stay as they are.
  const sentences = value.split(/(?<=[.!?])\s+(?=[A-ZÄÖÜ])/);
  if (sentences.length > 1) return sentences.map((sentence) => localizeSentence(sentence) ?? sentence).join(" ");
  return value;
}

function localizeSentence(value) {
  const index = langIndex();
  const exact = PHRASES[value];
  if (exact) return exact[index];
  const pipeline = PIPELINE_EXACT.get(value);
  if (pipeline) return pipeline[index];
  for (const [pattern, variants] of PIPELINE_NUMBERED) {
    const match = value.match(pattern);
    if (match) return fillNumbers(variants[index], match.slice(1), index);
  }
  for (const [pattern, variants] of PIPELINE_TEMPLATES) {
    const match = value.match(pattern);
    if (match) return variants[index].replace(/\$(\d)/g, (_, n) => match[Number(n)]);
  }
  for (const [pattern, variants] of TEMPLATES) {
    if (pattern.test(value)) {
      const match = value.match(pattern);
      const filled = variants[index].replace(/\$(\d)/g, (_, n) => localizeText(match[Number(n)]));
      // Lists of check names inside a template ("False positive indicator: Odd/Even, SAP/PDCSAP.")
      return filled;
    }
  }
  if (value.includes(", ") && value.split(", ").every((part) => CHECK_LABELS[part] || PHRASES[part])) {
    return value.split(", ").map((part) => (CHECK_LABELS[part] ? checkLabel(part) : localizeText(part))).join(", ");
  }
  if (CHECK_LABELS[value]) return checkLabel(value);
  return null;
}

export function localizeList(items) {
  return (items || []).map(localizeText);
}
