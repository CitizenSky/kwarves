import { tr, formatSectorList } from '../i18n.js';

// Transit check in TESS full-frame-image light curves (TESS-SPOC / QLP). Report only, no evidence points.
const VERDICTS = {
  CONFIRMS: ["Transit in FFI-Daten bestätigt", "Transit confirmed in FFI data", "Transit confirmé dans les données FFI"],
  CONFIRMS_SHIFTED: ["Transit in FFI-Daten bestätigt (Zeitpunkt verschoben)", "Transit confirmed in FFI data (time shifted)", "Transit confirmé dans les FFI (instant décalé)"],
  CONTRADICTS: ["FFI-Daten widersprechen dem Transit", "FFI data contradict the transit", "Les données FFI contredisent le transit"],
  INCONCLUSIVE: ["FFI-Daten unklar", "FFI data inconclusive", "Données FFI non concluantes"],
  NOT_COVERED: ["Transitzeiten nicht in den FFI-Daten", "Transit times not in the FFI data", "Instants de transit hors des données FFI"],
  NO_FFI_PRODUCT: ["Noch keine FFI-Lichtkurve veröffentlicht", "No FFI light curve published yet", "Pas encore de courbe FFI publiée"]
};

const pick = (entry, fallback) => (entry ? tr(entry[0], entry[1], entry[2]) : fallback);

export function ffiCheckView(candidate) {
  const check = candidate?.ffiCheck;
  const verdict = candidate?.ffiCheckVerdict || check?.verdict;
  if (!verdict) return null;
  const sectors = check?.analysedSectors?.length ? formatSectorList(check.analysedSectors) : "";
  const ratio = Number.isFinite(Number(check?.depthRatio)) && check?.depthRatio !== null ? Number(check.depthRatio) : null;
  const details = [
    sectors ? `${sectors}${check?.providers?.length ? ` (${check.providers.join("/")})` : ""}` : "",
    ratio !== null ? tr(`Tiefe ${Math.round(ratio * 100)} % der erwarteten`, `depth ${Math.round(ratio * 100)}% of expected`, `profondeur ${Math.round(ratio * 100)} % de l’attendue`) : "",
    check?.shiftDays && verdict === "CONFIRMS_SHIFTED" ? tr(`Versatz ${Number(check.shiftDays).toFixed(2)} d`, `offset ${Number(check.shiftDays).toFixed(2)} d`, `décalage ${Number(check.shiftDays).toFixed(2)} j`) : "",
    (check?.flags || []).includes("DEPTH_MISMATCH") ? tr("periodischer Einbruch mit anderer Tiefe", "periodic dip with a different depth", "creux périodique d’une autre profondeur") : ""
  ].filter(Boolean);
  const label = pick(VERDICTS[verdict], verdict);
  return {
    verdict,
    label,
    details,
    supports: verdict === "CONFIRMS" || verdict === "CONFIRMS_SHIFTED",
    contradicts: verdict === "CONTRADICTS",
    className: verdict === "CONTRADICTS" ? "ffi-contradicts" : (verdict.startsWith("CONFIRMS") ? "ffi-confirms" : "ffi-neutral"),
    title: [label, ...details, tr("Vollbild-Lichtkurven (TESS-SPOC/QLP), Prüfung an den vorhergesagten Transitzeiten; keine Evidenzpunkte", "Full-frame light curves (TESS-SPOC/QLP), checked at the predicted transit times; no evidence points", "Courbes plein champ (TESS-SPOC/QLP), contrôle aux instants prédits ; aucun point de preuve")].join(" · ")
  };
}
