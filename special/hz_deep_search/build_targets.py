#!/usr/bin/env python3
"""HZ Deep Search: research objects with a read-only production snapshot and physical expectations.

For every research object: copy of the production assessment (read-only, for comparison), the individual
Kopparapu 2014 HZ record, and what a planet of the measured radius would produce: transit duration for a
central transit and the implied impact parameter, transit probability, RV semi-amplitude and astrometric
signal for plausible masses. Undetectable signals are reported as NOT_MEASURABLE, never as evidence against
a planet. Writes only dashboard/data/hz-deep-search/targets.json.

  python3 special/hz_deep_search/build_targets.py [--out DIR]
"""

# ---- Überblick (deutsch) ------------------------------------------------------------
# Baut die Datei der Forschungsobjekte für die HZ-Deep-Search-Seite (dashboard/data/hz-deep-
# search/targets.json). Je Objekt: eine Kopie der produktiven Bewertung (nur zum Vergleich), die HZ-Bewertung
# und die physikalische Erwartung (Transittiefe und -dauer, Transitwahrscheinlichkeit, RV- und Astrometrie-
# Signal für plausible Planetenmassen). Schreibt nur in diesen Ordner.
# --------------------------------------------------------------------------------------
from __future__ import annotations

import argparse
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SCRIPTS / "main"))
sys.path.insert(0, str(SCRIPTS / "special"))
from habitable_zone import hz_assessment  # noqa: E402
from hz_deep_search import MODE  # noqa: E402

DASHBOARD = SCRIPTS / "dashboard"
OUT = DASHBOARD / "data" / "hz-deep-search"
RESEARCH_OBJECTS = (243277719,)  # first research object (2026-12-06)
# research findings (de, en, fr); experimental, never written back to production
RESEARCH_FINDINGS = {243277719: [
    "Bei 224,03 d liegen nur 3 vorhergesagte Transits in Daten, die übrigen in Lücken (es fehlt keiner). Aliase 112 d und 75 d ausgeschlossen. Gegen die eigenen Kontroll-Lichtkurven aber nicht signifikant: KPCD S 6,2 bei Kontrollmaximum 11,4, BLS SDE 4,3 bei 6,8. Kein Gegenbeweis, die produktive Einstufung ist eher optimistisch.",
    "At 224.03 d only 3 predicted transits fall in data, the others in gaps (none missing). Aliases 112 d and 75 d excluded. Not significant against the star's own control light curves: KPCD S 6.2 vs control maximum 11.4, BLS SDE 4.3 vs 6.8. Not evidence against a planet, but the production assessment is rather optimistic.",
    "À 224,03 j seuls 3 transits prédits tombent dans les données, les autres dans des lacunes (aucun ne manque). Alias 112 j et 75 j exclus. Non significatif face aux courbes de contrôle de l’étoile : KPCD S 6,2 contre un maximum de contrôle de 11,4, BLS SDE 4,3 contre 6,8. Pas une preuve contre une planète, mais l’évaluation de production est plutôt optimiste."]}
R_EARTH_RSUN = 0.0091577
AU_RSUN = 215.032
M_EARTH_MSUN = 3.0035e-6
M_EARTH_MJUP = 1 / 317.83
PC_LY = 3.26156
MASSES_EARTH = (2.0, 5.0, 8.0)  # plausible range for about 2 Earth radii (rocky to volatile-rich)
GAIA_EPOCH_PRECISION_UAS = 50.0  # order of magnitude per-epoch along-scan precision for G ~ 11-12
RV_ARCHIVE_PRECISION_MS = 1.0  # best public archive precision (HARPS-class), optimistic

PRODUCTION_FIELDS = ("hz", "distance", "teff", "starRadius", "period", "radius", "snr", "transits", "visibleTransits",
                     "observedSectorCount", "evidenceScore", "localSignalScore", "matrixStatus", "matrixColor",
                     "depthPpt", "durationHours", "transitShape", "depthStability", "oddEvenResult", "secondaryEclipse",
                     "singleTransitSearchStatus", "gaiaAstrometryStatus", "rvFeasibilityStatus", "realVettingDataSource",
                     "candidateFlags", "lightcurveImg", "individualTransitPlotPath", "gaiaSourceId", "raDeg", "decDeg")


# [de] Physikalische Erwartung: erwartete Tiefe aus Planeten- und Sternradius, Dauer eines zentralen Transits,
# daraus der Stoßparameter b bei Kreisbahn, Transitwahrscheinlichkeit, RV-Halbamplitude und astrometrisches
# Signal für 2, 5 und 8 Erdmassen. Unter der Messgrenze heißt NOT_MEASURABLE, nie Gegenbeweis.
def physics(detail: dict, hz: dict) -> dict:
    period, rstar, mstar = detail["period"], detail["starRadius"], hz["massSun"]
    a_au = hz["semiMajorAxisAu"]
    a_rstar = a_au * AU_RSUN / rstar
    k = detail["radius"] * R_EARTH_RSUN / rstar
    central_h = period / math.pi * math.asin(min(1.0, (1 + k) / a_rstar)) * 24
    measured_h = detail.get("durationHours")
    ratio = measured_h / central_h if measured_h else None
    impact = math.sqrt(max(0.0, (1 + k) ** 2 - ((1 + k) * ratio) ** 2)) if ratio is not None and ratio <= 1 else None
    distance_pc = detail["distance"] / PC_LY
    masses = []
    for m in MASSES_EARTH:
        k_rv = 28.4329 * (m * M_EARTH_MJUP) * (period / 365.25) ** (-1 / 3) * mstar ** (-2 / 3)
        alpha_uas = (m * M_EARTH_MSUN / mstar) * a_au / distance_pc * 1e6
        masses.append({"massEarth": m, "rvSemiAmplitudeMs": round(k_rv, 3), "astrometricSignalUas": round(alpha_uas, 3),
                       "rv": "MEASURABLE" if k_rv >= 3 * RV_ARCHIVE_PRECISION_MS else "NOT_MEASURABLE",
                       "astrometry": "MEASURABLE" if alpha_uas >= 3 * GAIA_EPOCH_PRECISION_UAS else "NOT_MEASURABLE"})
    return {"semiMajorAxisAu": a_au, "aOverRstar": round(a_rstar, 1), "radiusRatio": round(k, 5),
            "expectedDepthPpm": round(k ** 2 * 1e6), "measuredDepthPpm": round(detail["depthPpt"] * 1000) if detail.get("depthPpt") else None,
            "centralDurationHours": round(central_h, 2), "measuredDurationHours": round(measured_h, 2) if measured_h else None,
            "impactParameterIfCircular": round(impact, 2) if impact is not None else None,
            "transitProbability": round((1 + k) / a_rstar, 5), "masses": masses,
            "assumptions": {"rvPrecisionMs": RV_ARCHIVE_PRECISION_MS, "gaiaEpochPrecisionUas": GAIA_EPOCH_PRECISION_UAS,
                            "measurableAt": "3 sigma", "orbit": "circular, edge-on for RV"},
            "note": "NOT_MEASURABLE means below the instrument limit, not evidence against a planet."}


# [de] Stellt ein Forschungsobjekt zusammen: produktive Werte, HZ, Physik, Befund und Stand der Verfahren.
def target(tic: int) -> dict:
    summary = {c["tic"]: c for c in json.loads((DASHBOARD / "candidates-summary.json").read_text())["candidates"]}
    detail = json.loads((DASHBOARD / summary[tic]["detailsPath"]).read_text())
    hz = detail.get("hzAssessment") or hz_assessment(detail["teff"], detail["starRadius"], detail["period"], tic=tic,
                                                     sectors=detail.get("observedSectorCount"))
    return {"tic": tic, "status": "RESEARCH_OBJECT", "addedAt": "2026-12-06",
            "question": ["In 42 Sektoren wären etwa 5 Transits zu erwarten, 3 sind gesehen: Datenlücken oder falsche Periode (Aliase)?",
                         "About 5 transits expected in 42 sectors, 3 seen: data gaps or wrong period (aliases)?",
                         "Environ 5 transits attendus en 42 secteurs, 3 observés : lacunes de données ou mauvaise période (alias) ?"],
            "finding": RESEARCH_FINDINGS.get(tic),
            "production": {field: detail.get(field) for field in PRODUCTION_FIELDS},
            "hz": hz, "physics": physics(detail, hz),
            "methods": {"BLS_NATIVE_V3": "PRODUCTION_RESULT", "SINGLE_TRANSIT_SEARCH": detail.get("singleTransitSearchStatus"),
                        "TLS": "PLANNED", "KPCD": "PLANNED"}}


METHODS = [
    {"id": "BLS_NATIVE_V3", "status": "PRODUCTION", "family": "periodic search"},
    {"id": "SINGLE_TRANSIT_SEARCH", "status": "PRODUCTION", "family": "single events"},
    {"id": "INJECTION_RECOVERY", "status": "AVAILABLE", "family": "validation"},
    {"id": "BLS_HZ", "status": "AVAILABLE", "family": "periodic search"},
    {"id": "TLS", "status": "TOO_SLOW", "family": "periodic search"},
    {"id": "GP_NOISE_MODEL", "status": "PLANNED", "family": "correlated noise"},
    {"id": "KPCD", "status": "CONCEPT", "family": "physical coherence of single events"},
]


# [de] Schreibt targets.json mit allen Forschungsobjekten und der Verfahrensliste.
def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    payload = {"mode": MODE, "experimental": True, "schema": 1,
               "generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
               "notice": "Experimental research area. Results do not change production scores, ranks or status.",
               "methods": METHODS, "targets": [target(tic) for tic in RESEARCH_OBJECTS]}
    (args.out / "targets.json").write_text(json.dumps(payload, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{MODE}: {len(payload['targets'])} research objects -> {args.out / 'targets.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
