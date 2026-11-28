"""Catalogue identity is separate from the quality of a local signal analysis."""
import csv
from datetime import datetime
import math
from pathlib import Path
import re

PERIOD_TOLERANCE = .001  # TIC must match exactly; period agreement within 0.1%.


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
    return {tic: {"data": {"entries": entries.get(tic, []), "sources": sources},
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
    confirmed = any(entry["kind"] == "CONFIRMED" or entry["disposition"] in {"CP", "KP"} for entry in matching)
    rejected = any(entry["disposition"] in {"FP", "FA"} for entry in matching)
    if confirmed and rejected:
        status, label = "CATALOGUE_CONFLICT", "Widersprüchliche Katalogeinträge"
    elif confirmed:
        status, label = "CONFIRMED_PLANET", "Bestätigter Planet"
    elif any(entry["disposition"] in {"PC", "APC"} for entry in matching):
        status, label = "TOI_CANDIDATE", "TOI-Planetenkandidat"
    elif rejected:
        status, label = "CATALOGUE_FALSE_POSITIVE", "Katalog: False Positive / Fehlalarm"
    elif matching:
        status, label = "TOI_UNCLASSIFIED", "TOI ohne eindeutigen Katalogstatus"
    elif entries:
        status, label = "HOST_ONLY", "Bekanntes System; lokales Signal nicht zugeordnet"
    elif data.get("sources"):
        status, label = "NO_MATCH", "Kein passender Katalogeintrag"
    else:
        status, label = "NOT_CHECKED", "Katalogabgleich nicht verfügbar"
    return {"status": status, "label": label, "planetNames": sorted({entry["name"] for entry in matching if entry["name"]}),
            "toiIds": sorted({entry["toi"] for entry in matching if entry["toi"]}), "dispositions": dispositions,
            "cataloguePeriodsDays": sorted({entry["period"] for entry in matching}), "periodToleranceFraction": PERIOD_TOLERANCE,
            "matchBasis": "Exact TIC and compatible period; not a new confirmation", "sources": data.get("sources") or [],
            "sourceUrl": f"https://exofop.ipac.caltech.edu/tess/target.php?id={int(candidate['TIC'])}"}
