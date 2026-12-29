// Full check tree of the candidate card: every method the pipeline uses to filter, score and rank a signal
// (main/docs/FILTER_UND_RANKING.md), grouped, each with status, value and source. Display only: the decision and the
// evidence heatmap still come from computeFinalDecision. "Not checked" is never shown as passed; missing data are no
// evidence against a planet.
import { tr } from '../i18n.js';
import { prevettingOf } from './tierPlacement.js';
import { toiOf, provenanceOf } from './toiCrossmatch.js';
import { hasGaiaReleaseFlag } from './gaiaReleases.js';
import { isHabitableZoneCandidate } from './habitableZone.js';
import { isObservedNow, liveSector } from './liveSector.js';

// statuses: passed, warning, failed, not_run (no result yet), not_applicable, info (no points, context only)
const item = (name, status, value = "", source = "", note = "") => ({ name, status, value, source, note });

const VALIDATIONS = {
  sector_repeatability: ["Sektor-Wiederholbarkeit", "Sector repeatability", "Reproductibilité entre secteurs"],
  source_localization: ["Quellenlokalisierung (Lichtschwerpunkt)", "Source localisation (centroid)", "Localisation de la source (centroïde)"],
  activity_systematics: ["Aktivität / Systematik", "Activity / systematics", "Activité / systématiques"],
  morphology: ["Morphologie", "Morphology", "Morphologie"],
};

function validationStatus(v) {
  if (!v || !v.status) return "not_run";
  if (v.status === "PASS") return "passed";
  if (v.status === "NOT_VALIDATED") return "not_run";
  return "warning";
}

function lightCurveGroup(decision) {
  return (decision?.check_tree || []).map((c) => item(c.name, ["passed", "warning", "failed"].includes(c.status) ? c.status : "not_run",
    "", "", c.reason || ""));
}

function validationGroup(candidate) {
  const v = candidate?.candidateAssessment?.validations || {};
  return Object.entries(VALIDATIONS).map(([key, label]) => {
    const row = v[key];
    const note = key === "morphology" && validationStatus(row) === "not_run"
      ? tr("Doppelstern-Prüfung noch nicht gemessen (kommt mit dem nächsten Messlauf): keine Punkte, kein Gegenbeleg",
           "Eclipsing-binary check not measured yet (next measurement run): no points, no evidence against",
           "Test de binaire à éclipses pas encore mesuré (prochaine mesure) : aucun point, aucune preuve contraire")
      : (row?.reason || row?.status || "");
    return item(tr(...label), validationStatus(row), row ? `${row.points ?? 0} / ${row.maximum ?? 10}` : "–",
      "candidate_assessment.py, validation_checks.py", note);
  });
}

function catalogueGroup(candidate) {
  const out = [];
  const cat = candidate?.catalogueStatus;
  const catStatus = cat === "CATALOGUE_FALSE_POSITIVE" ? "failed" : cat && !["NO_MATCH", "NOT_CHECKED"].includes(cat) ? "info" : cat === "NO_MATCH" ? "info" : "not_run";
  out.push(item(tr("Katalogabgleich (NASA-Exoplanetenarchiv, TOI)", "Catalogue match (NASA Exoplanet Archive, TOI)", "Correspondance catalogue (NASA, TOI)"),
    catStatus, cat || "–", "catalogue_identity.py",
    cat === "NO_MATCH" ? tr("kein bekannter Planet oder TOI bei dieser Periode", "no known planet or TOI at this period", "aucune planète ou TOI connue à cette période") : ""));
  const toi = toiOf(candidate);
  if (toi) {
    const prov = provenanceOf(candidate.tic);
    out.push(item(tr("TOI-Abgleich (ExoFOP)", "TOI crossmatch (ExoFOP)", "Croisement TOI (ExoFOP)"),
      toi.disposition === "FP" || toi.disposition === "FA" ? "failed" : "info", `TOI-${toi.toi} · ${toi.disposition}`, "toi_crossmatch.py", prov?.text || ""));
  }
  const verdict = candidate?.manualVerdict;
  out.push(item(tr("Manuelles Urteil", "Manual verdict", "Verdict manuel"),
    verdict ? (verdict.verdict === "FALSE_POSITIVE" ? "failed" : "info") : "not_applicable",
    verdict ? verdict.verdict : tr("keins", "none", "aucun"), "manual_verdicts.json", verdict ? tr(verdict.textDe, verdict.textEn || verdict.textDe, verdict.textFr || verdict.textEn || verdict.textDe) : ""));
  return out;
}

function gaiaGroup(candidate) {
  const metrics = candidate?.analysisIntegration?.sources?.gaia_dr3?.metrics || null;
  const status = String(candidate?.gaiaAstrometryStatus || "");
  const astro = !status && !metrics ? "not_run" : /NO_STRONG|CLEAN|NO_INDICATOR/.test(status) ? "passed" : status ? "warning" : "not_run";
  const value = metrics ? `RUWE ${metrics.ruwe != null ? Number(metrics.ruwe).toFixed(2) : "–"}` : "–";
  return [
    item(tr("Gaia-DR3-Astrometrie", "Gaia DR3 astrometry", "Astrométrie Gaia DR3"), astro, value, "run_all_gaia_astrometry.py", status),
    item(tr("Gaia DR3/DR4: Begleiter, Bahnlösung, Bedeckung", "Gaia DR3/DR4: companion, orbit, eclipse", "Gaia DR3/DR4 : compagnon, orbite, éclipse"),
      hasGaiaReleaseFlag(candidate) ? "warning" : (candidate?.gaiaReleaseComparison ? "passed" : "not_run"), "", "gaia_companion_followup"),
  ];
}

function hzGroup(candidate) {
  if (!isHabitableZoneCandidate(candidate)) return [];
  const vet = prevettingOf(candidate);
  const vetStatus = !vet ? "not_run" : vet.status === "SAUBER" ? "passed" : vet.status === "PRUEFEN" ? "warning"
    : vet.status === "AUFFAELLIG" ? "failed" : "not_run";
  const out = [item(tr("Automatische HZ-Vorprüfung (16 Warnzeichen)", "Automatic HZ pre-vetting (16 flags)", "Pré-vérification ZH automatique (16 signaux)"),
    vetStatus, vet ? vet.status : "–", "batch_vet.py, deep_check.py", vet?.flags?.length ? vet.flags.join(", ") : "")];
  if (vet?.flags?.includes("GAPS")) {
    out.push(item(tr("Lückenregel (near_gap)", "Gap rule (near_gap)", "Règle des lacunes (near_gap)"), "warning", "", "single_transit_search.near_gap",
      tr("Ereignisse an Datenlücken oder Momentum-Dumps", "events at data gaps or momentum dumps", "événements près de lacunes")));
  }
  out.push(item(tr("HZ-Stufe nach Methoden (Venner et al. 2026)", "HZ tier by method (Venner et al. 2026)", "Niveau ZH par méthode (Venner et al. 2026)"),
    vet?.hzTier ? (vet.hzTier === "D" ? "warning" : "info") : "not_run", vet?.hzTier || "–", "hzMethodTier.js",
    tr("S nur, wenn alle Fehlalarm-Szenarien mit unabhängigen Methoden ausgeschlossen sind", "S only when every false-alarm scenario is ruled out by independent methods", "S seulement si tous les scénarios sont exclus")));
  return out;
}

function contextGroup(candidate) {
  const rv = candidate?.rvFeasibilityStatus || candidate?.rvFeasibility?.status;
  const single = candidate?.singleTransitSearchStatus || candidate?.singleTransitSearch?.status;
  const sector = liveSector();
  return [
    item(tr("Einzeltransit-Suche", "Single-transit search", "Recherche de transit unique"), single ? "info" : "not_run", single || "–", "single_transit_search.py"),
    item(tr("RV-Machbarkeit", "RV feasibility", "Faisabilité RV"), rv ? "info" : "not_run", rv || "–", "rv_feasibility.py",
      tr("Vorhersage, keine Messung; keine Punkte", "prediction, not a measurement; no points", "prédiction, pas une mesure ; aucun point")),
    item(tr("Archiv-RV (DACE)", "Archive RV (DACE)", "RV d’archive (DACE)"), candidate?.daceRvStatus ? "info" : "not_run", candidate?.daceRvStatus || "–", "publish_dace_rv.py"),
    item(tr("Erdähnlichkeit", "Earth similarity", "Similarité terrestre"), candidate?.earthSimilarityStatus ? "info" : "not_run", candidate?.earthSimilarityStatus || "–", "earth_similarity.py"),
    item(tr("TESS beobachtet gerade", "TESS observing now", "TESS observe en ce moment"), isObservedNow(candidate, sector) ? "info" : "not_applicable",
      isObservedNow(candidate, sector) ? `S${sector.sector}` : "–", "tess-point"),
  ];
}

export function fullCheckTree(candidate, decision) {
  return [
    { id: "lightcurve", title: tr("Lichtkurve – Neubewertung der Original-Lichtkurve", "Light curve – reassessment of the original light curve", "Courbe de lumière – réévaluation de la courbe originale"), items: lightCurveGroup(decision) },
    { id: "validations", title: tr("Validierungen (Evidenz, 4 × 10 Punkte)", "Validations (evidence, 4 × 10 points)", "Validations (4 × 10 points)"), items: validationGroup(candidate) },
    { id: "catalogue", title: tr("Katalog und Urteile", "Catalogue and verdicts", "Catalogue et verdicts"), items: catalogueGroup(candidate) },
    { id: "gaia", title: tr("Gaia", "Gaia", "Gaia"), items: gaiaGroup(candidate) },
    { id: "hz", title: tr("HZ-Prüfkette", "HZ vetting chain", "Chaîne de vérification ZH"), items: hzGroup(candidate) },
    { id: "context", title: tr("Weitere Angaben (ohne Punkte)", "Further information (no points)", "Autres informations (sans points)"), items: contextGroup(candidate) },
  ].filter((g) => g.items.length);
}
