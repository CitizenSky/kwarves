"""Catalogue identity is separate from the quality of a local signal analysis."""
import csv
import json
from datetime import datetime
import math
from pathlib import Path
import re

PUBLISHED_VALIDATIONS = Path(__file__).resolve().parents[1] / 'special/catalogue/published_validations.json'

# TIC must match exactly. Local signal vs catalogue: periods within 1 %. A BLS period from one or two
# sectors is often off by a few 0.1 % at long periods, so 0.1 % turned real matches into HOST_ONLY.
# Two planets of one star never orbit within 1 % of each other (unstable), so 1 % cannot mix them up.
PERIOD_TOLERANCE = .01
# Catalogue vs catalogue (a paper's validated planet linked to its TOI entry): both periods are
# precise, so this link stays strict.
CATALOGUE_LINK_TOLERANCE = .001
# Alias hints (2x, 3x, 1/2, 1/3): near-resonant real planets often lie 1-2 % from an exact ratio,
# so the hint stays tighter than the direct match.
ALIAS_TOLERANCE = .005
ALIAS_RATIOS = (2.0, 3.0, 0.5, 1 / 3)  # local period / catalogue period; BLS often locks onto these


def _alias_hints(period: float, entries: list[dict]) -> list[dict]:
    """Catalogue planets whose period is an integer alias of the local one. Information only: a true
    2:1 or 3:1 resonant planet is possible, so the catalogue status is not changed."""
    hints = []
    for entry in entries:
        known = entry.get("period")
        if period <= 0 or not known:
            continue
        for ratio in ALIAS_RATIOS:
            if abs(period / known - ratio) / ratio <= ALIAS_TOLERANCE:
                hints.append({"name": entry.get("name") or entry.get("toi") or "", "toi": entry.get("toi") or "",
                              "cataloguePeriodDays": known, "periodRatio": round(ratio, 4)})
    return hints


def load_catalogue_sources(root: Path, tics: list[int]) -> dict:
    directory = root / "level3_externe_katalogpruefung/level3_00_externe_catalog_cache"
    entries = {}
    sources = []
    targets = set(tics)
    for filename, kind in (("nasa_exoplanet_archive_confirmed_planets.csv", "CONFIRMED"), ("nasa_exoplanet_archive_toi.csv", "TOI")):
        path = directory / filename
        if not path.exists():
            continue
        sources.append({"path": str(path.relative_to(root)), "updatedAt": datetime.fromtimestamp(path.stat().st_mtime).isoformat()})
        with path.open(newline="", encoding="utf-8") as handle:
            for row in csv.DictReader(handle):
                match = re.fullmatch(r"(?:TIC\s*)?(\d+)(?:\.0)?", (row.get("tic_id") or row.get("tid") or "").strip())
                if not match or int(match[1]) not in targets:
                    continue
                tic = int(match[1])
                try:
                    period = float(row.get("pl_orbper") or "nan")
                except ValueError:
                    period = float("nan")
                entries.setdefault(tic, []).append({"kind": kind, "name": row.get("pl_name") or "", "host": row.get("hostname") or "",
                    "toi": row.get("toi") or "", "disposition": "CP" if kind == "CONFIRMED" else row.get("tfopwg_disp", ""),
                    "period": period if math.isfinite(period) and period > 0 else None})
    supplemental = {}
    if PUBLISHED_VALIDATIONS.exists():
        for row in json.loads(PUBLISHED_VALIDATIONS.read_text()).get('entries', []):
            tic = int(row['tic'])
            period = float(row['period_days'])
            if tic not in targets or row.get('status') != 'VALIDATED_PLANET' or not math.isfinite(period) or period <= 0:
                continue
            # A paper's TOI name must be linked to this exact TIC and signal.
            identities = [e for e in entries.get(tic, []) if e.get('toi') == row['toi'] and e.get('period') and abs(e['period']-period)/period <= CATALOGUE_LINK_TOLERANCE]
            if not identities:
                continue
            reference = {**row['reference'], 'method':row['method'], 'verifiedAt':row['verified_at_utc']}
            entries[tic].append({'kind':'PUBLISHED_VALIDATED','name':row['name'],'toi':row['toi'],
                                 'disposition':'VP','period':period,'validationReference':reference})
            supplemental.setdefault(tic, []).append({'path':'special/catalogue/published_validations.json',
                'url':reference['url'],'updatedAt':row['verified_at_utc'],'kind':'PUBLISHED_VALIDATION'})
    return {tic: {"data": {"entries": entries.get(tic, []), "sources": sources + supplemental.get(tic, [])},
                  "path": "NASA Exoplanet Archive catalogue caches", "timestamp": max((x["updatedAt"] for x in sources), default="")}
            for tic in tics}


def identify_catalogue(candidate: dict, record: dict | None) -> dict:
    data = (record or {}).get("data") or {}
    entries = data.get("entries") or []
    try:
        period = float(candidate.get("best_period") or 0)
    except (TypeError, ValueError):
        period = 0
    matching = [entry for entry in entries if period > 0 and entry.get("period") and abs(entry["period"] - period) / period <= PERIOD_TOLERANCE]
    dispositions = sorted({entry["disposition"] for entry in matching if entry.get("disposition")})
    confirmed = any(entry["kind"] in {"CONFIRMED", "PUBLISHED_VALIDATED"} or entry["disposition"] in {"CP", "KP"} for entry in matching)
    rejected = any(entry["disposition"] in {"FP", "FA"} for entry in matching)
    if confirmed and rejected:
        status, label = "CATALOGUE_CONFLICT", "Widersprüchliche Katalogeinträge"
    elif confirmed:
        status, label = "CONFIRMED_PLANET", "Statistisch validierter Planet" if any(e["kind"] == "PUBLISHED_VALIDATED" for e in matching) else "Bestätigter Planet"
    elif any(entry["disposition"] in {"PC", "APC"} for entry in matching):
        status, label = "TOI_CANDIDATE", "TOI-Planetenkandidat"
    elif rejected:
        status, label = "CATALOGUE_FALSE_POSITIVE", "Katalog: False Positive / Fehlalarm"
    elif matching:
        status, label = "TOI_UNCLASSIFIED", "TOI ohne eindeutigen Katalogstatus"
    elif entries:
        status, label = "HOST_ONLY", "Bekanntes System; lokales Signal nicht zugeordnet"
        if _alias_hints(period, entries):
            label += "; Periode ist ein Vielfaches/Bruchteil eines bekannten Planeten (möglicher Alias)"
    elif data.get("sources"):
        status, label = "NO_MATCH", "Kein passender Katalogeintrag"
    else:
        status, label = "NOT_CHECKED", "Katalogabgleich nicht verfügbar"
    return {"status": status, "label": label, "planetNames": sorted({entry["name"] for entry in matching if entry["name"]}),
            "toiIds": sorted({entry["toi"] for entry in matching if entry["toi"]}), "dispositions": dispositions,
            "cataloguePeriodsDays": sorted({entry["period"] for entry in matching}), "periodToleranceFraction": PERIOD_TOLERANCE,
            "validationReferences": [e["validationReference"] for e in matching if e.get("validationReference")],
            "periodAliasOf": _alias_hints(period, entries) if not matching else [],
            "matchBasis": "Exact TIC and compatible period; not a new confirmation", "sources": data.get("sources") or [],
            "sourceUrl": f"https://exofop.ipac.caltech.edu/tess/target.php?id={int(candidate['TIC'])}"}
