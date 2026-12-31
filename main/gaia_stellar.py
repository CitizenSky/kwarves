#!/usr/bin/env python3
"""Stellar radius and mass from Gaia DR3 (astrophysical_parameters) for a list of Gaia DR3 source ids.

  python3 main/gaia_stellar.py --ids FILE_WITH_IDS [--cache DIR]

Columns: radius_flame, mass_flame, radius_gspphot, teff_gspphot, flags_flame. Gaia DR3 does not change, so every
answered id is kept in a local cache (one JSON file per 1000 ids) and asked only once; ids Gaia has no row for are
cached as empty. Endpoints in order: ESA TAP, AIP TAP. A batch no endpoint answers stays open for the next run.
Read only; nothing in the database or the published data is changed here.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import urllib.parse
import urllib.request
from pathlib import Path

TAP = ("https://gea.esac.esa.int/tap-server/tap/sync", "https://gaia.aip.de/tap/sync")
COLUMNS = ("radius_flame", "mass_flame", "radius_gspphot", "teff_gspphot", "flags_flame")
BATCH = 400
CACHE = Path.home() / "astro_projects" / "cache" / "gaia_stellar"


def _query(ids: list[int]) -> dict[int, dict] | None:
    adql = (f"SELECT source_id, {', '.join(COLUMNS)} FROM gaiadr3.astrophysical_parameters "
            f"WHERE source_id IN ({', '.join(str(i) for i in ids)})")
    data = urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql}).encode()
    for url in TAP:
        try:
            req = urllib.request.Request(url, data=data, headers={"User-Agent": "kwarves-gaia-stellar/1.0"})
            with urllib.request.urlopen(req, timeout=120) as r:
                text = r.read().decode("utf-8", "replace")
            if not text.startswith("source_id"):
                continue
            out = {}
            for row in csv.DictReader(io.StringIO(text)):
                out[int(row["source_id"])] = {k: (float(row[k]) if row[k] not in ("", None) else None) for k in COLUMNS}
            return out
        except (OSError, ValueError):
            continue
    return None


def _shard(cache: Path, sid: int) -> Path:
    return cache / f"{sid % 1000:03d}.json"


def lookup(ids, cache: Path = CACHE) -> dict[int, dict]:
    """id -> parameters (empty dict when Gaia has no row); unanswered ids are missing from the result."""
    cache.mkdir(parents=True, exist_ok=True)
    ids = sorted({int(i) for i in ids if i})
    shards: dict[Path, dict] = {}
    def shard(sid):
        p = _shard(cache, sid)
        if p not in shards:
            shards[p] = json.loads(p.read_text()) if p.exists() else {}
        return shards[p]
    todo = [i for i in ids if str(i) not in shard(i)]
    for k in range(0, len(todo), BATCH):
        batch = todo[k:k + BATCH]
        got = _query(batch)
        if got is None:
            continue
        for sid in batch:
            shard(sid)[str(sid)] = got.get(sid, {})
    for p, content in shards.items():
        tmp = p.with_suffix(".tmp"); tmp.write_text(json.dumps(content)); tmp.replace(p)
    return {i: shard(i)[str(i)] for i in ids if str(i) in shard(i)}


def radius_mass(params: dict | None, tic_radius: float | None, tic_mass: float | None) -> dict:
    """Radius: FLAME, else GSP-Phot, else TIC; mass: FLAME, else TIC. With the source of each value."""
    p = params or {}
    if p.get("radius_flame"):
        r, rs = p["radius_flame"], "GAIA_FLAME"
    elif p.get("radius_gspphot"):
        r, rs = p["radius_gspphot"], "GAIA_GSPPHOT"
    else:
        r, rs = tic_radius, "TIC"
    m, ms = (p["mass_flame"], "GAIA_FLAME") if p.get("mass_flame") else (tic_mass, "TIC")
    return {"rstar": r, "mstar": m, "radiusSource": rs, "massSource": ms}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--ids", type=Path, required=True); ap.add_argument("--cache", type=Path, default=CACHE)
    a = ap.parse_args()
    ids = [int(x) for x in a.ids.read_text().split() if x.strip().isdigit()]
    got = lookup(ids, a.cache)
    print(f"{len(got)} of {len(set(ids))} ids answered; with radius: {sum(1 for v in got.values() if v.get('radius_flame') or v.get('radius_gspphot'))}")


if __name__ == "__main__":
    main()
