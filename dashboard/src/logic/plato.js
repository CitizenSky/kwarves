import { tr } from '../i18n.js';

// PLATO Input Catalogue context (LOPS2 field): catalogue data and a noise forecast, not an observation.
// PLATO launches in 2027; no evidence points.

const STATUS = {
  OBSERVED_IN_LOPS2: ["im PLATO-Feld LOPS2", "in PLATO field LOPS2", "dans le champ PLATO LOPS2"],
  IN_PIC_CAMERA_GAP: ["im PIC, aber in Kameralücke", "in PIC, but in a camera gap", "dans le PIC, mais dans une lacune des caméras"],
  NOT_IN_PIC: ["nicht im PLATO-Feld", "not in a PLATO field", "hors champ PLATO"]
};

const pick = (entry, fallback) => (entry ? tr(entry[0], entry[1], entry[2]) : fallback);

export function platoStatus(candidate) {
  return candidate?.platoStatus || candidate?.platoPic?.status || null;
}

export function isPlatoTarget(candidate) {
  return platoStatus(candidate) === "OBSERVED_IN_LOPS2";
}

export function platoView(candidate) {
  const pic = candidate?.platoPic;
  const status = platoStatus(candidate);
  if (!pic || !status) return null;
  const observed = status === "OBSERVED_IN_LOPS2";
  const label = pick(STATUS[status], status);
  const details = [];
  if (observed && pic.cameras) details.push(tr(`${pic.cameras} Kameras`, `${pic.cameras} cameras`, `${pic.cameras} caméras`));
  if (observed && Number.isFinite(Number(pic.platoMag))) details.push(`P = ${Number(pic.platoMag).toFixed(1)} mag`);
  if (observed && Number.isFinite(Number(pic.nsrPpmSqrtHour))) details.push(`${Math.round(pic.nsrPpmSqrtHour)} ppm/√h`);
  const snr = Number.isFinite(Number(pic.earthTransitSnr)) && pic.earthTransitSnr !== null ? Number(pic.earthTransitSnr) : null;
  const earthText = snr !== null
    ? tr(`Erde (3 Transits): SNR ≈ ${snr.toFixed(0)}${pic.earthDetectable ? " · nachweisbar" : ""}`, `Earth (3 transits): SNR ≈ ${snr.toFixed(0)}${pic.earthDetectable ? " · detectable" : ""}`, `Terre (3 transits) : SNR ≈ ${snr.toFixed(0)}${pic.earthDetectable ? " · détectable" : ""}`)
    : "";
  const flags = [];
  if ((pic.samples || []).includes("PRIME_SAMPLE")) flags.push(tr("PLATO-Hauptstichprobe", "PLATO prime sample", "échantillon principal PLATO"));
  if (pic.binaryFlag) flags.push(tr(`PIC-Doppelsternhinweis (${pic.nss.join(", ")})`, `PIC binary flag (${pic.nss.join(", ")})`, `indicateur binaire PIC (${pic.nss.join(", ")})`));
  if ((pic.knownPlanets || []).length) flags.push(tr(`bekannte Planeten: ${pic.knownPlanets.join(", ")}`, `known planets: ${pic.knownPlanets.join(", ")}`, `planètes connues : ${pic.knownPlanets.join(", ")}`));
  const caveat = tr("PIC-Katalog und Rauschprognose (LOPS2PIC2.2.0.1), keine PLATO-Messung; Start 2027", "PIC catalogue and noise forecast (LOPS2PIC2.2.0.1), not a PLATO measurement; launch 2027", "catalogue PIC et prévision de bruit (LOPS2PIC2.2.0.1), pas une mesure PLATO ; lancement 2027");
  return {
    status,
    observed,
    label,
    summary: [label, ...details].join(" · "),
    earthText,
    flags,
    className: observed ? (pic.earthDetectable ? "plato-good" : "plato-info") : "plato-none",
    title: [label, ...details, earthText, ...flags, caveat].filter(Boolean).join(" · ")
  };
}
