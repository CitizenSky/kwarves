"""Habitable zone (Kopparapu et al. 2014, ApJL 787, L29), one definition and one stellar mass project-wide.

- Edges from the insolation polynomials for a 1 Earth-mass planet (Table 1 of Kopparapu 2014):
  optimistic HZ Recent Venus .. Early Mars, conservative HZ Runaway Greenhouse .. Maximum Greenhouse.
  Valid for 2600 K <= Teff <= 7200 K; outside that range the class is flagged as extrapolated.
- Luminosity L = R*^2 (Teff/5772 K)^4 from the individual TIC Teff and radius.
- Orbital distance a = (M* P^2)^(1/3) AU from Kepler III with the TIC stellar mass (stellar_mass.hz_mass);
  the rough mass estimate is used only when the TIC has no mass. Insolation S = L / a^2 [S_earth].
  No flat period limits anywhere: every class follows from Teff, R*, M* and the period of the star.
- HZ_FILTER_CLASSES (dashboard HZ filter, tile, violet marking): KONSERVATIVE_HZ and OPT_HZ_INNEN only.
  HZ_CLASSES additionally keeps OPT_HZ_AUSSEN for follow-up and re-checks; the outer optimistic edge is
  harder to establish and is reviewed separately. ZU_HEISS and ZU_KALT are never HZ.
- Uncertainties: TIC 1-sigma errors of Teff, R* and M* give the range of classes (hz_assessment); missing
  or uncertain stellar parameters are flagged explicitly.
"""

# ---- Überblick (deutsch) ------------------------------------------------------------
# Diese Datei entscheidet, ob ein Planet in der habitablen Zone (HZ) liegt.
# Idee: Ein Stern strahlt mit der Leuchtkraft L. Ein Planet im Abstand a bekommt die Einstrahlung S = L / a²
# (Erde = 1). Kopparapu et al. 2014 geben für jede Sterntemperatur an, ab welcher Einstrahlung es zu heiß oder
# zu kalt für flüssiges Wasser wird (vier Ränder). Den Abstand a liefert das dritte Keplersche Gesetz aus
# Umlaufperiode und Sternmasse.
# Ergebnis ist eine Klasse: ZU_HEISS, OPT_HZ_INNEN, KONSERVATIVE_HZ, OPT_HZ_AUSSEN oder ZU_KALT. Im Dashboard-
# Filter zählen nur KONSERVATIVE_HZ und OPT_HZ_INNEN.
# --------------------------------------------------------------------------------------
from __future__ import annotations

import itertools
import math

from stellar_mass import L_SUN_TEFF, hz_mass, tic_uncertainties

HZ_CLASSES = ("KONSERVATIVE_HZ", "OPT_HZ_INNEN", "OPT_HZ_AUSSEN")
HZ_FILTER_CLASSES = ("KONSERVATIVE_HZ", "OPT_HZ_INNEN")
ZONE_ORDER = ("ZU_HEISS", "OPT_HZ_INNEN", "KONSERVATIVE_HZ", "OPT_HZ_AUSSEN", "ZU_KALT")
KOPPARAPU_TEFF_RANGE = (2600.0, 7200.0)
# Fallback when no individual stellar errors are known (+-15 % insolation, e.g. Teff +-100 K, R +-5 %).
HZ_BORDER_TOLERANCE = 0.15
# Assumed 1-sigma errors where the TIC gives none; such stars are flagged (…_FEHLER_FEHLT).
DEFAULT_ERRORS = {"teff_err": 150.0, "rad_err_rel": 0.10, "mass_err_rel": 0.15}
# A parameter counts as uncertain above these relative 1-sigma errors.
UNCERTAIN_LIMITS = {"teff_err": 200.0, "rad_err_rel": 0.15, "mass_err_rel": 0.20}
# Late K dwarfs (K5V..K9V after Pecaut & Mamajek 2013): prioritised HZ targets.
LATE_K_TEFF = (3880.0, 4520.0)
FULL_COVERAGE_SECTORS = 26  # two years in the TESS continuous viewing zone; fewer sectors scale linearly

KOPPARAPU = {  # S_eff(T) = S0 + a T + b T^2 + c T^3 + d T^4, T = Teff - 5780 K; Kopparapu 2014, 1 M_earth
    "RECENT_VENUS": (1.776, 2.136e-4, 2.533e-8, -1.332e-11, -3.097e-15),
    "RUNAWAY_GREENHOUSE": (1.107, 1.332e-4, 1.580e-8, -8.308e-12, -1.931e-15),
    "MAXIMUM_GREENHOUSE": (0.356, 6.171e-5, 1.698e-9, -3.198e-12, -5.575e-16),
    "EARLY_MARS": (0.320, 5.547e-5, 1.526e-9, -2.874e-12, -5.011e-16),
}
EDGE_KEYS = {"RECENT_VENUS": "optInner", "RUNAWAY_GREENHOUSE": "consInner",
             "MAXIMUM_GREENHOUSE": "consOuter", "EARLY_MARS": "optOuter"}


# [de] Hilfsfunktion: wandelt Werte in Zahlen um und gibt nur dann etwas zurück, wenn alle endlich und größer
# als null sind (sonst None). So führen fehlende Sterndaten nie zu falschen Rechnungen.
def _positive(*values: object) -> tuple[float, ...] | None:
    try:
        numbers = tuple(float(v) for v in values)
    except (TypeError, ValueError):
        return None
    return numbers if all(math.isfinite(v) and v > 0 for v in numbers) else None


# [de] Einstrahlung (in Erd-Einheiten) an einem der vier HZ-Ränder für einen Stern mit Temperatur teff. Das
# ist das Polynom aus Kopparapu 2014, Tabelle 1.
def hz_edge(teff: float, edge: str) -> float:
    s0, a, b, c, d = KOPPARAPU[edge]
    t = teff - 5780.0
    return s0 + a * t + b * t ** 2 + c * t ** 3 + d * t ** 4


# [de] Leuchtkraft des Sterns in Sonnen-Einheiten aus Radius und Temperatur (Stefan-Boltzmann): L = R² · (T /
# 5772 K)⁴.
def luminosity(teff: float, radius: float) -> float:
    return radius ** 2 * (teff / L_SUN_TEFF) ** 4


# [de] Bahnabstand in AU aus der Umlaufperiode (Tage) und der Sternmasse (Sonnenmassen) nach Kepler III: a³ =
# M · P² (P in Jahren).
def semi_major_axis_au(period_days: float, mass: float) -> float:
    return (mass * (period_days / 365.25) ** 2) ** (1 / 3)


# [de] Abstand in AU, in dem ein HZ-Rand liegt: dort ist L / a² genau gleich der Rand-Einstrahlung.
def edge_distance_au(teff: float, radius: float, edge: str) -> float:
    return math.sqrt(luminosity(teff, radius) / hz_edge(teff, edge))


# [de] Die vier HZ-Ränder als Umlaufperioden in Tagen (für die Matrix). Gibt auch zurück, welche Sternmasse
# benutzt wurde und ob sie aus dem TIC-Katalog stammt oder geschätzt ist.
def hz_periods(teff: object, radius: object, tic: object = None, mass: object = None) -> dict | None:
    """HZ edges in days, with the stellar mass used and its source (TIC or ESTIMATE)."""
    values = _positive(teff, radius)
    if values is None:
        return None
    teff, radius = values
    m, source = hz_mass(teff, radius, tic=tic, mass=mass)

    def period(edge: str) -> float:
        return math.sqrt(edge_distance_au(teff, radius, edge) ** 3 / m) * 365.25

    return {"opt_inner_d": period("RECENT_VENUS"), "cons_inner_d": period("RUNAWAY_GREENHOUSE"),
            "cons_outer_d": period("MAXIMUM_GREENHOUSE"), "opt_outer_d": period("EARLY_MARS"),
            "mass": m, "mass_source": source}


# [de] Ordnet eine Einstrahlung S einer Zone zu: mehr als am inneren optimistischen Rand = ZU_HEISS, dann
# OPT_HZ_INNEN, KONSERVATIVE_HZ, OPT_HZ_AUSSEN, und unter dem äußersten Rand ZU_KALT.
def zone_for_insolation(teff: float, s: float) -> str:
    if s > hz_edge(teff, "RECENT_VENUS"):
        return "ZU_HEISS"
    if s > hz_edge(teff, "RUNAWAY_GREENHOUSE"):
        return "OPT_HZ_INNEN"
    if s >= hz_edge(teff, "MAXIMUM_GREENHOUSE"):
        return "KONSERVATIVE_HZ"
    if s >= hz_edge(teff, "EARLY_MARS"):
        return "OPT_HZ_AUSSEN"
    return "ZU_KALT"


# [de] Grenzfall-Hinweis: prüft, welche Zonen erreichbar wären, wenn die Einstrahlung um ±tolerance (Standard
# 15 %) falsch ist. Das ist nur ein Hinweis, der HZ-Filter nutzt immer die nominelle Klasse.
def hz_borderline(teff: float | None, s: float | None, tolerance: float = HZ_BORDER_TOLERANCE) -> dict:
    """Zones reachable within +-tolerance of the insolation S (S_earth).

    ``borderline``: the range touches more than one zone; ``hzPossible``: at least one of them is an
    HZ class. A note only: the HZ filter uses the nominal class (HZ_FILTER_CLASSES)."""
    if not teff or not s or s <= 0:
        return {"hzBorderline": False, "hzZoneRange": None, "hzPossible": False, "hzBorderlineTolerance": tolerance}
    warm, cold = zone_for_insolation(teff, s * (1 + tolerance)), zone_for_insolation(teff, s * (1 - tolerance))
    zones = ZONE_ORDER[ZONE_ORDER.index(warm):ZONE_ORDER.index(cold) + 1]
    return {"hzBorderline": len(zones) > 1, "hzZoneRange": [warm, cold],
            "hzPossible": any(zone in HZ_CLASSES for zone in zones), "hzBorderlineTolerance": tolerance}


# [de] Einstrahlung eines Planeten mit dieser Umlaufperiode: erst Abstand über Kepler III, dann S = L / a².
def insolation_for_period(teff: object, radius: object, period_days: object, tic: object = None, mass: object = None) -> float | None:
    values = _positive(teff, radius, period_days)
    if values is None:
        return None
    teff, radius, period = values
    m, _source = hz_mass(teff, radius, tic=tic, mass=mass)
    return luminosity(teff, radius) / semi_major_axis_au(period, m) ** 2


# [de] Ordnet eine Periode einer Zone zu, indem sie mit den Rand-Perioden aus hz_periods verglichen wird
# (kürzere Periode = näher am Stern = heißer).
def classify_period(edges: dict, period_days: float) -> str:
    if not math.isfinite(period_days):
        return "UNKNOWN"
    if period_days < edges["opt_inner_d"]:
        return "ZU_HEISS"
    if period_days < edges["cons_inner_d"]:
        return "OPT_HZ_INNEN"
    if period_days <= edges["cons_outer_d"]:
        return "KONSERVATIVE_HZ"
    if period_days <= edges["opt_outer_d"]:
        return "OPT_HZ_AUSSEN"
    return "ZU_KALT"


# [de] Kurzform für die Pipeline: HZ-Klasse aus Teff, Sternradius und Periode, oder UNKNOWN, wenn Daten
# fehlen.
def hz_class(teff: object, radius: object, period_days: object, tic: object = None, mass: object = None) -> str:
    edges = hz_periods(teff, radius, tic=tic, mass=mass)
    try:
        period = float(period_days)
    except (TypeError, ValueError):
        return "UNKNOWN"
    if edges is None or not period > 0:
        return "UNKNOWN"
    return classify_period(edges, period)


# [de] Ist der Stern ein später K-Zwerg (K5V bis K9V, etwa 3880 bis 4520 K)? Solche Sterne werden in der HZ
# bevorzugt, weil ihre HZ-Planeten öfter transitieren und tiefere Transits machen.
def is_late_k(teff: object) -> bool:
    values = _positive(teff)
    return bool(values) and LATE_K_TEFF[0] <= values[0] < LATE_K_TEFF[1]


# [de] Vollständige HZ-Bewertung eines Kandidaten für das Dashboard:
# 1. prüft, ob Teff, Radius und Periode vorhanden sind (sonst Kennzeichen ..._FEHLT),
# 2. holt Sternmasse und die 1σ-Fehler aus dem TIC-Katalog und kennzeichnet fehlende oder große Fehler,
# 3. rechnet Leuchtkraft, Bahnabstand, Einstrahlung und Klasse,
# 4. rechnet die Klasse an allen 8 Ecken der Fehlerbox (Teff, Radius, Masse jeweils ±1σ): unterscheiden sich
# die Klassen, ist der Fall unsicher (HZ_KLASSE_UNSICHER),
# 5. gibt die HZ-Ränder in AU, Tagen und Einstrahlung aus,
# 6. vergibt für Sterne im HZ-Filter eine Priorität: 50 Punkte für späte K-Zwerge plus bis zu 50 Punkte für
# viele TESS-Sektoren (voll ab 26).
def hz_assessment(teff: object, radius: object, period_days: object, tic: object = None, mass: object = None,
                  errors: dict | None = None, sectors: object = None) -> dict:
    """Full HZ record of one candidate: L, a, S, edges in AU and days, class with its 1-sigma range,
    parameter flags and, for HZ filter classes, the priority (late K dwarf, TESS coverage).

    ``errors``: teff_err [K], rad_err, mass_err [solar units], lumclass; default: TIC catalogue file."""
    flags: list[str] = []
    for name, value in (("TEFF_FEHLT", teff), ("RADIUS_FEHLT", radius), ("PERIODE_FEHLT", period_days)):
        if _positive(value) is None:
            flags.append(name)
    if flags:
        return {"class": "UNKNOWN", "parameterStatus": "FEHLEND", "parameterFlags": flags,
                "classRange": None, "classCertain": False, "priority": None}
    teff, radius, period = _positive(teff, radius, period_days)
    m, mass_source = hz_mass(teff, radius, tic=tic, mass=mass)
    if mass_source != "TIC":
        flags.append("MASSE_GESCHAETZT")
    if not KOPPARAPU_TEFF_RANGE[0] <= teff <= KOPPARAPU_TEFF_RANGE[1]:
        flags.append("TEFF_AUSSERHALB_KOPPARAPU")

    errors = errors if errors is not None else (tic_uncertainties(tic) or {})
    if errors.get("lumclass") not in (None, "", "DWARF"):
        flags.append("KEIN_HAUPTREIHENSTERN")
    sigma_t = _positive(errors.get("teff_err"))
    sigma_r = _positive(errors.get("rad_err"))
    sigma_m = _positive(errors.get("mass_err")) if mass_source == "TIC" else None
    if not errors:
        flags.append("STERNFEHLER_UNBEKANNT")
    else:
        flags += [name for name, value in (("TEFF_FEHLER_FEHLT", sigma_t), ("RADIUS_FEHLER_FEHLT", sigma_r),
                                           ("MASSE_FEHLER_FEHLT", sigma_m)) if value is None]
    st = sigma_t[0] if sigma_t else DEFAULT_ERRORS["teff_err"]
    sr = sigma_r[0] / radius if sigma_r else DEFAULT_ERRORS["rad_err_rel"]
    sm = sigma_m[0] / m if sigma_m else DEFAULT_ERRORS["mass_err_rel"]
    if st > UNCERTAIN_LIMITS["teff_err"]:
        flags.append("TEFF_UNSICHER")
    if sr > UNCERTAIN_LIMITS["rad_err_rel"]:
        flags.append("RADIUS_UNSICHER")
    if sm > UNCERTAIN_LIMITS["mass_err_rel"]:
        flags.append("MASSE_UNSICHER")

    lum = luminosity(teff, radius)
    a = semi_major_axis_au(period, m)
    s = lum / a ** 2
    nominal = zone_for_insolation(teff, s)
    # class at every corner of the 1-sigma box in Teff, R*, M* (edges move with Teff as well)
    corners = []
    for dt, dr, dm in itertools.product((-1, 1), repeat=3):
        t, r, mm = teff + dt * st, radius * (1 + dr * sr), m * (1 + dm * sm)
        corners.append(zone_for_insolation(t, luminosity(t, r) / semi_major_axis_au(period, mm) ** 2))
    indices = [ZONE_ORDER.index(z) for z in corners + [nominal]]
    class_range = [ZONE_ORDER[min(indices)], ZONE_ORDER[max(indices)]]
    certain = class_range[0] == class_range[1]
    if not certain:
        flags.append("HZ_KLASSE_UNSICHER")
    sigma_ln_s = math.sqrt((4 * st / teff) ** 2 + (2 * sr) ** 2 + (2 / 3 * sm) ** 2)

    status = "FEHLEND" if any(f.endswith("_FEHLT") or f in ("MASSE_GESCHAETZT", "STERNFEHLER_UNBEKANNT") for f in flags) \
        else "UNSICHER" if any(f.endswith("_UNSICHER") or f in ("TEFF_AUSSERHALB_KOPPARAPU", "KEIN_HAUPTREIHENSTERN")
                               for f in flags) else "SICHER"
    edges_au = {f"{key}Au": round(edge_distance_au(teff, radius, edge), 4) for edge, key in EDGE_KEYS.items()}
    edges_d = {f"{key}Days": round(math.sqrt(edge_distance_au(teff, radius, edge) ** 3 / m) * 365.25, 2)
               for edge, key in EDGE_KEYS.items()}
    edges_s = {f"{key}Seff": round(hz_edge(teff, edge), 4) for edge, key in EDGE_KEYS.items()}

    priority = None
    if nominal in HZ_FILTER_CLASSES:
        n_sectors = int(_positive(sectors)[0]) if _positive(sectors) else 0
        late_k = is_late_k(teff)
        coverage = min(1.0, n_sectors / FULL_COVERAGE_SECTORS)
        priority = {"score": round(50 * late_k + 50 * coverage, 1), "lateK": late_k, "sectors": n_sectors,
                    "expectedTransits": round(n_sectors * 27.4 / period, 1)}
    return {"class": nominal, "classRange": class_range, "classCertain": certain,
            "luminositySun": round(lum, 5), "massSun": round(m, 4), "massSource": mass_source,
            "semiMajorAxisAu": round(a, 5), "insolationEarth": round(s, 4), "insolationSigmaRel": round(sigma_ln_s, 3),
            "sigmaUsed": {"teffK": round(st, 1), "radiusRel": round(sr, 3), "massRel": round(sm, 3)},
            **edges_au, **edges_d, **edges_s,
            "kopparapuModel": "Kopparapu 2014, 1 M_earth",
            "parameterStatus": status, "parameterFlags": flags, "priority": priority}
