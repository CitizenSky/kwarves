// What an evidence score meant on the benchmark (special/benchmark/README.md, "Validierung des Evidenzwerts",
// results/evidence_2026-12-28/evaluation.json, test + confirmation set): share of real planets among the candidate
// signals per score band, with a 95 % Wilson interval. The benchmark holds as many planet as false-alarm stars, so
// the shares are not planet probabilities on the sky. Display only; the score itself is unchanged.
import { tr } from '../i18n.js';

export const EVIDENCE_CALIBRATION = {
  source: "Benchmark 2026-12-28 (Test + Bestätigung, 49 Planeten, 20 Fehlalarme)",
  bands: [
    { min: 0, max: 60, real: 1, n: 6, ci: [0.03, 0.56] },
    { min: 60, max: 70, real: 4, n: 12, ci: [0.14, 0.61] },
    { min: 70, max: 80, real: 11, n: 15, ci: [0.48, 0.89] },
    { min: 80, max: 101, real: 33, n: 36, ci: [0.78, 0.97] },
  ],
};

export function calibrationBand(score, table = EVIDENCE_CALIBRATION) {
  if (score === null || score === undefined || score === "") return null;   // no score is not a score of 0
  const value = Number(score);
  if (!Number.isFinite(value)) return null;
  return table.bands.find((b) => value >= b.min && value < b.max) || null;
}

const pct = (x) => `${Math.round(x * 100)} %`;

export function calibrationText(score, table = EVIDENCE_CALIBRATION) {
  const b = calibrationBand(score, table);
  if (!b) return "";
  const range = `${b.min}–${Math.min(b.max, 100)}`;
  return tr(
    `Im Benchmark waren Signale mit einem Wert von ${range} in ${b.real} von ${b.n} Fällen echte Planeten (${pct(b.real / b.n)}, 95-%-Intervall ${pct(b.ci[0])}–${pct(b.ci[1])}). Die Stichprobe enthält gleich viele Planeten- wie Fehlalarm-Sterne: keine Planetenwahrscheinlichkeit am Himmel. Häufigste Fehlalarme: Doppelsterne.`,
    `On the benchmark, signals scoring ${range} were real planets in ${b.real} of ${b.n} cases (${pct(b.real / b.n)}, 95 % interval ${pct(b.ci[0])}–${pct(b.ci[1])}). The sample holds as many planet as false-alarm stars: not a planet probability on the sky. Most false alarms: eclipsing binaries.`,
    `Dans le benchmark, les signaux notés ${range} étaient de vraies planètes dans ${b.real} cas sur ${b.n} (${pct(b.real / b.n)}, intervalle à 95 % ${pct(b.ci[0])}–${pct(b.ci[1])}). L’échantillon contient autant d’étoiles à planète que de fausses alertes : ce n’est pas une probabilité de planète. Fausses alertes les plus fréquentes : binaires à éclipses.`);
}

export function renderEvidenceCalibration(score, table = EVIDENCE_CALIBRATION) {
  const text = calibrationText(score, table);
  return text ? `<div class="evidence-calibration"><strong>${tr("Was bedeutet der Wert?", "What does the score mean?", "Que signifie la note ?")}</strong> ${text} <span class="mini">${table.source}</span></div>` : "";
}
