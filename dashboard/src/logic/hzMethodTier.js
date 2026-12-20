// Tier of an HZ candidate from independent methods (Venner et al. 2026, ApJL 997, L38, Sect. 3.3).
// For small planets on long orbits the light curve can mostly refute (artefacts, systematics) but hardly confirm.
// The tier therefore rests on the method that excludes each false-positive scenario:
//   on-target binary     - radial velocities (decisive); clean Gaia astrometry and no secondary count half
//   background binary    - pixel/PRF analysis and high-resolution imaging; a quiet centroid counts half
//   hierarchical triple  - astrometry, radial velocities and imaging (companion limits)
//   systematics          - the light-curve pre-vetting (special/deep_validation/batch_vet.py)
// S only when all four are excluded; partial evidence counts half; a refuted scenario or a flagged pre-vetting → D;
// a pre-vetting with exactly one soft flag ("review") moves one tier down.
// The evidence score (mostly light curve) only orders candidates within a tier. Ordering aid, not evidence:
// evidence, colour and status of the pipeline stay unchanged. Missing data never refute.
import { measurements } from './longSmallVetting.js';

export const HZ_SCENARIOS = {
  onTargetBinary: ["Doppelstern auf dem Stern", "Eclipsing binary on target", "Binaire à éclipses sur la cible"],
  backgroundBinary: ["Doppelstern im Hintergrund", "Background binary", "Binaire d’arrière-plan"],
  hierarchicalTriple: ["Gebundenes Dreifachsystem", "Hierarchical triple", "Système triple hiérarchique"],
  systematics: ["Instrumenteneffekt / Systematik", "Instrumental systematics", "Systématique instrumentale"],
};

// hard light-curve flags refute the systematics scenario; soft ones (gaps, rotation) alone leave it open
const LC_SYSTEMATICS_HARD = ["SAP_DEFICIT", "COMMON_MODE", "MISSING_DIP", "TIMING"];
const LC_SYSTEMATICS_SOFT = ["GAPS", "ROTATION"];
const usable = (x) => (x && (x.state === "ok" || x.state === "fail") ? x : null);

// measurements from the detail file plus the light-curve pre-vetting (vet) and manual method checks (manual)
export function hzMeasurements(candidate, detail = {}, vet = null, manual = null) {
  const m = measurements(candidate, detail);
  const flags = vet?.flags || [];
  const notes = vet?.notes || {};
  m.rv = usable(manual?.rv) || m.rv;
  m.imaging = usable(manual?.imaging);
  // a resolved bound companion inside the TESS pixel that can produce the signal (e.g. from Gaia): only a failure counts
  m.companion = manual?.companion?.state === "fail" ? manual.companion : null;
  m.prf = usable(manual?.prf);
  m.contamination = flags.includes("CONTAMINATION") ? { state: "fail", note: "Fremdlicht im Messfeld zu hoch" } : null;
  const centroid = Number(notes.centroid_sigma_max);
  m.centroidLc = flags.includes("CENTROID") ? { state: "fail", note: "Lichtschwerpunkt wandert (> 10σ)" }
    : Number.isFinite(centroid) && centroid < 5 ? { state: "ok", note: `Lichtschwerpunkt ≤ ${centroid.toFixed(1)}σ` } : null;
  m.oddEvenLc = flags.includes("ODD_EVEN") ? { state: "fail", note: "gerade/ungerade verschieden" } : null;
  const lcHard = flags.filter((f) => LC_SYSTEMATICS_HARD.includes(f));
  const lcSoft = flags.filter((f) => LC_SYSTEMATICS_SOFT.includes(f));
  m.lcSystematics = !vet || vet.status === "NICHT_PRUEFBAR" ? null
    : lcHard.length || vet.status === "AUFFAELLIG" && lcSoft.length ? { state: "fail", note: `Vorprüfung: ${[...lcHard, ...lcSoft].join(", ")}` }
      : lcSoft.length ? { state: "doubt", note: `Vorprüfung: ${lcSoft.join(", ")}` }
        : { state: "ok", note: "Vorprüfung ohne Systematik-Warnzeichen" };
  return m;
}

function scenario(refuting, required, partialFrom) {
  const fail = refuting.find((x) => x?.state === "fail");
  if (fail) return { state: "refuted", basis: [fail.note], missing: [] };
  const missing = required.filter(([x]) => x?.state !== "ok").map(([, what]) => what);
  if (!missing.length) return { state: "excluded", basis: required.map(([x]) => x.note), missing: [] };
  const partial = partialFrom.filter((x) => x?.state === "ok");
  return { state: partial.length ? "partial" : "open", basis: partial.map((x) => x.note), missing };
}

export function hzScenarios(candidate, detail = {}, vet = null, manual = null) {
  const m = hzMeasurements(candidate, detail, vet, manual);
  // without a pre-vetting the production gap check can refute or support in part, never exclude alone
  const lcRun = Boolean(vet && vet.status !== "NICHT_PRUEFBAR");
  return {
    onTargetBinary: scenario([m.rv, m.astrometry, m.secondary, m.oddEvenLc, m.known],
      [[m.rv, "Radialgeschwindigkeiten"]], [m.astrometry, m.secondary]),
    backgroundBinary: scenario([m.contamination, m.centroidLc, m.prf, m.imaging],
      [[m.prf, "Pixel-/PRF-Prüfung"], [m.imaging, "hochauflösende Aufnahmen"]], [m.centroidLc, m.prf, m.imaging]),
    hierarchicalTriple: scenario([m.astrometry, m.imaging, m.companion],
      [[m.astrometry, "Astrometrie ohne Begleiter"], [m.rv, "Radialgeschwindigkeiten"], [m.imaging, "hochauflösende Aufnahmen"]],
      [m.astrometry, m.rv, m.imaging]),
    systematics: lcRun
      ? scenario([m.lcSystematics], [[m.lcSystematics, "Lichtkurven-Vorprüfung"]], [])
      : scenario([m.gaps], [[null, "Lichtkurven-Vorprüfung"]], [m.gaps]),
  };
}

export function hzMethodTier(scenarios, vet = null) {
  const states = Object.values(scenarios).map((s) => s.state);
  const excluded = states.filter((s) => s === "excluded").length;
  const partial = states.filter((s) => s === "partial").length;
  const refuted = states.includes("refuted") || vet?.status === "AUFFAELLIG";
  const score = excluded + partial / 2;
  const order = ["S", "A", "B", "C", "D"];
  let tier = refuted ? "D" : excluded === states.length ? "S" : score >= 3 ? "A" : score >= 2 ? "B" : score >= 1 ? "C" : "D";
  if (vet?.status === "PRUEFEN") tier = order[Math.min(order.indexOf(tier) + 1, order.length - 1)];
  return { tier, excluded, partial, refuted, score };
}
