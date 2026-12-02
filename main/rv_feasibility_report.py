#!/usr/bin/env python3
"""Compact candidate report with a radial-velocity (RV) feasibility table.

Reads the published vetting results (dashboard/candidates-summary.json and
candidate-details/*.json), adds stellar mass and V magnitude from the TIC
catalogue (MAST) or an optional read-only planet_hunter.db, and writes one
Markdown report:

* methodology once at the top,
* one RV table (one row per star),
* per star at most three sentences: verdict -> main reason -> next step.

Nothing is refitted or rescored; vetting functions and database columns are
only read. Missing stellar values are shown as "–" and never estimated.

Examples:
    python main/rv_feasibility_report.py --tic 13096842 --output vetting_reports/rv_report.md
    python main/rv_feasibility_report.py --verdict A --output vetting_reports/rv_report_A.md

Requires pandas and tabulate (for DataFrame.to_markdown).
"""

from __future__ import annotations

import argparse
import json
import math
import sqlite3
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DASHBOARD = ROOT / "dashboard"
MAST_URL = "https://mast.stsci.edu/api/v0/invoke"
MISSING = "–"

# Weiss & Marcy (2014): M = 2.69 R^0.93 is calibrated for 1.5 <= R < 4 Earth radii.
WM14_RANGE = (1.5, 4.0)
# Earth around the Sun: K = 0.0895 m/s (e = 0, sin i = 1).
K_EARTH_MS = 0.0895

DB_MASS_COLUMNS = ("mstar", "m_star", "star_mass", "stellar_mass", "st_mass", "mass")
DB_VMAG_COLUMNS = ("vmag", "v_mag", "vmag_tic")

# Review flags of the native analysis, translated to short reasons (most important first).
FLAG_REASONS = [
    ("CATALOGUE_FALSE_POSITIVE", "im Katalog als False Positive geführt"),
    ("SIGNAL_NOT_ESTABLISHED", "Transitsignal in den Originaldaten nicht belastbar nachgewiesen"),
    ("SECONDARY_DIP_REQUIRES_REVIEW", "mögliche sekundäre Verdunkelung"),
    ("ODD_EVEN_MISMATCH", "gerade und ungerade Transits unterschiedlich tief"),
    ("SAP_PDCSAP_DISAGREEMENT", "SAP- und PDCSAP-Tiefe widersprechen sich"),
    ("PERIOD_SEARCH_BOUNDARY", "Periodensuche endet am Rand des Suchbereichs"),
    ("SECTOR_REPEATABILITY_PENDING", "Wiederholung über mehrere Sektoren nicht belegt"),
    ("GAIA_EXCESS_NOISE_REQUIRES_CONTEXT", "Gaia zeigt erhöhte astrometrische Streuung"),
    ("SOURCE_LOCALIZATION_PENDING", "Quellenzuordnung offen"),
    ("ACTIVITY_SYSTEMATICS_PENDING", "Sternaktivität und Systematik nicht ausgeschlossen"),
    ("PARTIAL_ARCHIVE_COVERAGE", "nicht alle bekannten Sektoren ausgewertet"),
    ("SAP_PDCSAP_NOT_AVAILABLE", "kein SAP/PDCSAP-Vergleich möglich"),
]

METHODOLOGY = """## Methodik

- **BLS (Box Least Squares):** sucht periodische, kastenförmige Helligkeitseinbrüche in der TESS-Lichtkurve und liefert Periode, Epoche und Dauer des Transitkandidaten.
- **Odd-Even-Test:** vergleicht die Tiefe gerader und ungerader Transits. Deutlich verschiedene Tiefen sprechen für einen Bedeckungsveränderlichen mit doppelter Periode.
- **Lomb-Scargle-Periodogramm:** sucht sinusförmige Variabilität und damit Rotation oder Aktivität des Sterns, die einen Transit vortäuschen oder überdecken kann.
- **RV-Abschätzung:** Mp_est = 2,69 · Rp^0,93 (Weiss & Marcy 2014); K = 0,0895 m/s · Mp_est · M★^(−2/3) · (P / 365,25 d)^(−1/3) mit e = 0 und sin i = 1. „RV machbar“: ja bei K ≥ 3 m/s, grenzwertig bei 1 ≤ K < 3 m/s, sonst nein. M★ und Vmag stammen aus der Datenbank oder dem TIC-Katalog; fehlende Werte werden nicht geschätzt (–). Bei FP-Kandidaten wird kein K angegeben, weil kein Planet das Signal verursacht.
- **Urteil:** A = bestätigter Planet, oder Transit durch die Evidenz gestützt ohne Hinweis auf sekundäre Verdunkelung oder Odd-Even-Abweichung; B = Signal noch nicht ausreichend belegt oder Hinweis auf einen Bedeckungsveränderlichen; FP = False Positive laut Prüfung oder Katalog. Bestandene Standardprüfungen werden nicht aufgeführt, nur Auffälligkeiten.
"""


@dataclass
class Star:
    tic: int
    period: float | None
    rp: float | None
    mstar: float | None
    vmag: float | None
    status: str
    verdict: str
    reason: str
    next_step: str


def number(value: Any) -> float | None:
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def positive(value: float | None) -> float | None:
    """The published data store unknown radii as 0; treat non-positive values as missing."""
    return value if value is not None and value > 0 else None


def outside_mass_relation(rp: float | None) -> bool:
    return rp is not None and not (WM14_RANGE[0] <= rp < WM14_RANGE[1])


def planet_mass(rp: float | None, strict: bool = False) -> float | None:
    """Mp_est [Earth masses] = 2.69 * Rp**0.93 (Weiss & Marcy 2014)."""
    if rp is None or rp <= 0:
        return None
    if strict and not (WM14_RANGE[0] <= rp < WM14_RANGE[1]):
        return None
    return 2.69 * rp ** 0.93


def semi_amplitude(mp: float | None, mstar: float | None, period: float | None) -> float | None:
    """K [m/s] for e = 0 and sin i = 1."""
    if mp is None or mstar is None or period is None or mstar <= 0 or period <= 0:
        return None
    return K_EARTH_MS * mp * mstar ** (-2 / 3) * (period / 365.25) ** (-1 / 3)


def rv_feasible(k: float | None) -> str:
    if k is None:
        return MISSING
    if k >= 3:
        return "ja"
    if k >= 1:
        return "grenzwertig"
    return "nein"


def fmt(value: float | None) -> str:
    return MISSING if value is None else f"{value:.2f}"


# The pipeline's next step aims at validating a planet; for a false positive there is none.
FP_NEXT_STEP = "Keine RV-Beobachtung; Katalogeinstufung als False Positive übernehmen"

# Eclipsing-binary indicators that keep a supported signal out of class A.
EB_FLAGS = {"SECONDARY_DIP_REQUIRES_REVIEW", "ODD_EVEN_MISMATCH"}


def verdict(candidate: dict[str, Any], flags: Iterable[str] = ()) -> str:
    """A = confirmed, or supported transit without eclipsing-binary indicators; FP = false positive; else B."""
    if (candidate.get("matrixStatus") == "FP" or candidate.get("matrixColor") == "RED"
            or candidate.get("catalogueStatus") == "CATALOGUE_FALSE_POSITIVE"):
        return "FP"
    if candidate.get("investigationStatus") == "COMPLETED_CONFIRMED":
        return "A"
    if candidate.get("transitEvidenceStatus") == "SUPPORTS" and not EB_FLAGS.intersection(flags):
        return "A"
    return "B"


def review_flags(candidate: dict[str, Any], detail: dict[str, Any]) -> list[str]:
    native = (detail.get("analysisIntegration") or {}).get("sources", {}).get("native_v3", {}).get("metrics", {})
    flags = set(native.get("review_flags") or [])
    flags.update(candidate.get("candidateFlags") or [])
    reason = str(candidate.get("decisionReason") or "")
    flags.update(code for code, _ in FLAG_REASONS if code in reason)
    if candidate.get("catalogueStatus") == "CATALOGUE_FALSE_POSITIVE":
        flags.add("CATALOGUE_FALSE_POSITIVE")
    if native.get("odd_even_status") == "MISMATCH":
        flags.add("ODD_EVEN_MISMATCH")
    return [code for code, _ in FLAG_REASONS if code in flags]


def summary_text(star: Star) -> str:
    labels = {"A": "A", "B": "B", "FP": "FP"}
    text = f"**TIC {star.tic} – Urteil {labels[star.verdict]}.** {star.reason}."
    if star.next_step:
        first = star.next_step.split(". ")[0].rstrip(".")
        text += f" Nächster Schritt: {first[0].upper() + first[1:]}."
    return text


def main_reason(verdict_code: str, flags: list[str]) -> str:
    reasons = dict(FLAG_REASONS)
    if not flags:
        return {"A": "Keine Auffälligkeiten in den ausgewerteten Prüfungen",
                "B": "Keine einzelne Auffälligkeit, aber die Validierung ist noch unvollständig",
                "FP": "Als False Positive eingestuft"}[verdict_code]
    main = reasons[flags[0]]
    extra = [reasons[code] for code in flags[1:3]]
    sentence = main[0].upper() + main[1:]
    return sentence + (f"; außerdem {', '.join(extra)}" if extra else "")


def load_dashboard(dashboard: Path) -> dict[int, dict[str, Any]]:
    summary = json.loads((dashboard / "candidates-summary.json").read_text(encoding="utf-8"))
    return {int(c["tic"]): c for c in summary["candidates"]}


def load_detail(dashboard: Path, candidate: dict[str, Any]) -> dict[str, Any]:
    path = dashboard / str(candidate.get("detailsPath") or f"candidate-details/TIC_{candidate['tic']}.json")
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def db_stellar_values(db_path: Path | None, tics: Iterable[int]) -> dict[int, dict[str, float | None]]:
    """Read stellar mass and V magnitude read-only from candidates_v2, if such columns exist."""
    if not db_path or not db_path.is_file():
        return {}
    with sqlite3.connect(f"file:{db_path}?mode=ro", uri=True) as db:
        columns = {row[1].lower(): row[1] for row in db.execute("PRAGMA table_info(candidates_v2)")}
        mass_col = next((columns[c] for c in DB_MASS_COLUMNS if c in columns), None)
        vmag_col = next((columns[c] for c in DB_VMAG_COLUMNS if c in columns), None)
        tic_col = columns.get("tic")
        if not tic_col or not (mass_col or vmag_col):
            return {}
        result: dict[int, dict[str, float | None]] = {}
        for tic in tics:
            row = db.execute(
                f'SELECT {mass_col or "NULL"}, {vmag_col or "NULL"} FROM candidates_v2 WHERE "{tic_col}"=? LIMIT 1', (tic,)
            ).fetchone()
            if row:
                result[tic] = {"mstar": number(row[0]), "vmag": number(row[1])}
        return result


def tic_stellar_values(tics: list[int], cache_path: Path | None) -> dict[int, dict[str, float | None]]:
    """Query stellar mass and V magnitude from the TIC catalogue at MAST (cached per TIC)."""
    cache: dict[str, Any] = {}
    if cache_path and cache_path.is_file():
        cache = json.loads(cache_path.read_text(encoding="utf-8"))
    missing = [tic for tic in tics if str(tic) not in cache]
    for start in range(0, len(missing), 500):
        chunk = missing[start:start + 500]
        request = {"service": "Mast.Catalogs.Filtered.Tic", "format": "json",
                   "params": {"columns": "ID,mass,Vmag", "filters": [{"paramName": "ID", "values": [str(t) for t in chunk]}]}}
        body = urllib.parse.urlencode({"request": json.dumps(request)}).encode()
        with urllib.request.urlopen(urllib.request.Request(MAST_URL, data=body), timeout=120) as response:
            rows = json.load(response).get("data", [])
        found = {int(row["ID"]): row for row in rows}
        for tic in chunk:
            row = found.get(tic, {})
            cache[str(tic)] = {"mstar": number(row.get("mass")), "vmag": number(row.get("Vmag"))}
    if cache_path:
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cache_path.write_text(json.dumps(cache, indent=2) + "\n", encoding="utf-8")
    return {tic: cache[str(tic)] for tic in tics if str(tic) in cache}


def build_stars(tics: list[int], dashboard: Path, stellar: dict[int, dict[str, float | None]]) -> list[Star]:
    candidates = load_dashboard(dashboard)
    stars = []
    for tic in tics:
        candidate = candidates.get(tic)
        if candidate is None:
            raise SystemExit(f"TIC {tic} ist nicht in {dashboard / 'candidates-summary.json'} enthalten.")
        detail = load_detail(dashboard, candidate)
        flags = review_flags(candidate, detail)
        code = verdict(candidate, flags)
        values = stellar.get(tic, {})
        stars.append(Star(
            tic=tic,
            period=number(candidate.get("period")),
            rp=positive(number(detail.get("radius", candidate.get("radius")))),
            mstar=values.get("mstar"),
            vmag=values.get("vmag"),
            status=str(candidate.get("matrixStatus") or candidate.get("status") or MISSING),
            verdict=code,
            reason=main_reason(code, flags),
            next_step=FP_NEXT_STEP if code == "FP" else str(candidate.get("nextStep") or "").strip(),
        ))
    return stars


def rv_table(stars: list[Star], strict_mass_relation: bool = False) -> pd.DataFrame:
    rows = []
    for star in stars:
        mp = planet_mass(star.rp, strict_mass_relation)
        # A false positive has no planet, so a planetary RV amplitude would be meaningless.
        k = None if star.verdict == "FP" else semi_amplitude(mp, star.mstar, star.period)
        rows.append({
            "TIC": str(star.tic),
            "P [d]": fmt(star.period),
            "Rp [R⊕]": fmt(star.rp),
            "Mp_est [M⊕]": fmt(mp) + ("*" if mp is not None and outside_mass_relation(star.rp) else ""),
            "M★ [M☉]": fmt(star.mstar),
            "K [m/s]": fmt(k),
            "Vmag": fmt(star.vmag),
            "RV machbar": rv_feasible(k),
            "Status": star.status,
        })
    return pd.DataFrame(rows, columns=["TIC", "P [d]", "Rp [R⊕]", "Mp_est [M⊕]", "M★ [M☉]", "K [m/s]", "Vmag", "RV machbar", "Status"])


def render_report(stars: list[Star], strict_mass_relation: bool = False) -> str:
    table = rv_table(stars, strict_mass_relation)
    outside = [s for s in stars if outside_mass_relation(s.rp)]
    note = ""
    if outside:
        handling = ("Mp_est und K sind dort nicht angegeben (–)." if strict_mass_relation
                    else "Mp_est ist dort extrapoliert und mit * markiert.")
        note = (f"\nHinweis: Weiss & Marcy (2014) ist für 1,5–4 R⊕ kalibriert; {len(outside)} von {len(stars)} "
                f"Sternen liegen außerhalb. {handling}\n")
    parts = [
        "# Kandidatenbericht mit RV-Machbarkeit",
        "",
        METHODOLOGY,
        "## Sternwackeln (RV-Machbarkeit)",
        "",
        table.to_markdown(index=False, disable_numparse=True),
        note,
        "## Bewertung je Stern",
        "",
        *[summary_text(star) + "\n" for star in stars],
    ]
    return "\n".join(parts).rstrip() + "\n"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("--tic", type=int, action="append", help="TIC ID; mehrfach angeben für mehrere Sterne.")
    selection.add_argument("--verdict", choices=["A", "B", "FP"], help="Alle Kandidaten mit diesem Urteil.")
    parser.add_argument("--dashboard", type=Path, default=DASHBOARD, help="Ordner mit candidates-summary.json.")
    parser.add_argument("--db", type=Path, default=ROOT.parent / "database" / "planet_hunter.db",
                        help="planet_hunter.db (nur lesend). Wird übersprungen, wenn nicht vorhanden.")
    parser.add_argument("--no-tic-query", action="store_true", help="Keine TIC-Abfrage bei MAST.")
    parser.add_argument("--cache", type=Path, default=ROOT / "vetting_reports" / "tic_stellar_cache.json",
                        help="Zwischenspeicher für TIC-Werte.")
    parser.add_argument("--strict-mass-relation", action="store_true",
                        help="Mp_est nur innerhalb 1,5–4 R⊕ angeben (sonst –).")
    parser.add_argument("--output", type=Path, default=None, help="Markdown-Datei; ohne Angabe Ausgabe auf stdout.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.verdict:
        candidates = load_dashboard(args.dashboard)
        tics = sorted(tic for tic, candidate in candidates.items()
                      if verdict(candidate, review_flags(candidate, load_detail(args.dashboard, candidate))) == args.verdict)
        if not tics:
            raise SystemExit(f"Keine Kandidaten mit Urteil {args.verdict}.")
    else:
        tics = list(dict.fromkeys(args.tic))
    stellar: dict[int, dict[str, float | None]] = {}
    if not args.no_tic_query:
        stellar.update(tic_stellar_values(tics, args.cache))
    for tic, values in db_stellar_values(args.db, tics).items():
        merged = dict(stellar.get(tic, {}))
        merged.update({key: value for key, value in values.items() if value is not None})
        stellar[tic] = merged
    report = render_report(build_stars(tics, args.dashboard, stellar), args.strict_mass_relation)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(report, encoding="utf-8")
        print(f"Report geschrieben: {args.output}")
    else:
        print(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
