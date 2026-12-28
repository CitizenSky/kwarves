#!/usr/bin/env python3
"""New TESS sectors and missing light curves from MAST's per-sector bulk lists.

Replaces one MAST catalogue query per star (check_new_tess_sectors.py: 9,836 queries, hours even when MAST is fast)
by one list per sector: SPOC 2-min light curves (sectors 1-109+) and TESS-SPOC FFI light curves (1-86+). Each list
names every light curve of its sector, so a few hundred downloads tell, for all candidates at once, which sectors
exist. Lists of finished sectors never change and are cached; only missing lists and the newest sectors are fetched
again.

Then:
  1. tess_sector_inventory is updated with the same rules as check_new_tess_sectors.save_inventory (sectors are only
     added, never removed; a star with a new sector is marked RECHECK_NEW_SECTOR unless it is protected).
  2. Missing light curves are downloaded directly by their MAST URI into the lightkurve cache layout, habitable-zone
     candidates first, then by evidence. Files already present are skipped, so an interrupted run simply continues.

Light curves come from the copy of the MAST archive on AWS Open Data first and from MAST only if a file is missing
there; if a MAST list or index is unavailable, the AWS bucket listing of the sector is read instead.

A time budget stops the run cleanly; nothing restarts from the beginning. The old per-star query stays available as
a fallback (check_new_tess_sectors.py). Data acquisition only: no score, tier or assessment is changed here.

  python3 main/tess_sector_lists.py [--budget-minutes 50] [--workers 6] [--report FILE.json] [--dry-run]
"""
from __future__ import annotations

import argparse
import gzip
import json
import re
import sqlite3
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_new_tess_sectors as inventory  # noqa: E402  (same database rules as the per-star check)

SPOC, TESS_SPOC = "SPOC", "TESS-SPOC"
INDEX = {
    SPOC: "https://archive.stsci.edu/missions/tess/download_scripts/sector/",
    TESS_SPOC: "https://archive.stsci.edu/hlsps/tess-spoc/download_scripts/",
}
LIST_NAME = {
    SPOC: "tesscurl_sector_{s}_lc.sh",
    TESS_SPOC: "hlsp_tess-spoc_tess_phot_s{s:04d}_tess_v1_dl-lc.sh",
}
LIST_PATTERN = {
    SPOC: re.compile(r"tesscurl_sector_(\d+)_lc\.sh"),
    TESS_SPOC: re.compile(r"hlsp_tess-spoc_tess_phot_s(\d+)_tess_v1_dl-lc\.sh"),
}
DOWNLOAD = "https://mast.stsci.edu/api/v0.1/Download/file/?uri="
MAX_SECTOR = 999            # the SPOC index also lists a stray "sector 1751" script
REFRESH_NEWEST = 2          # newest sectors per product are fetched again (lists can grow while a sector is processed)
REFRESH_AFTER_DAYS = 7
HZ_FIRST = ("KONSERVATIVE_HZ", "OPT_HZ_INNEN", "OPT_HZ_AUSSEN")
URI = re.compile(r"(mast:(?:TESS/product|HLSP/tess-spoc)/[^'\"\s]+?_lc\.fits)")
TIC_SECTOR = (re.compile(r"-s(\d{4})-(\d{16})-"), re.compile(r"(\d{16})-s(\d{4})"))
USER_AGENT = "kwarves-sector-lists/1.0"
# Copy of the MAST archive on AWS Open Data (bucket stpubdata, no sign-in): same files and names, but separate
# servers, so it keeps working when the MAST API times out. SPOC 2-min under tess/public/tid/, TESS-SPOC under
# mast/hlsp/tess-spoc/ (S1-81 at the time of writing; newer sectors come from MAST).
AWS = "https://stpubdata.s3.amazonaws.com/"
AWS_PREFIX = {SPOC: "tess/public/tid/", TESS_SPOC: "mast/hlsp/tess-spoc/"}
AWS_MAX_PAGES = 400         # 1000 keys per page; a TESS-SPOC sector has ~240k keys (light curves and pixel files)


def fetch(url: str, timeout: float = 120.0) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def tic_sector(name: str) -> tuple[int, int] | None:
    """(TIC, sector) from a SPOC or TESS-SPOC light-curve file name."""
    m = TIC_SECTOR[0].search(name)
    if m:
        return int(m.group(2)), int(m.group(1))
    m = TIC_SECTOR[1].search(name)
    if m:
        return int(m.group(1)), int(m.group(2))
    return None


def parse_list(text: str) -> dict[int, str]:
    """TIC -> MAST URI of its light curve, from one bulk download script."""
    out: dict[int, str] = {}
    for uri in URI.findall(text):
        hit = tic_sector(uri.rsplit("/", 1)[-1])
        if hit:
            out[hit[0]] = uri
    return out


def aws_key(uri: str) -> str:
    """S3 key of a MAST URI. SPOC files sit in tess/public/tid/sNNNN/<TIC as 4x4 digits>/."""
    name = uri.rsplit("/", 1)[-1]
    if uri.startswith("mast:HLSP/tess-spoc/"):
        return "mast/hlsp/tess-spoc/" + uri[len("mast:HLSP/tess-spoc/"):]
    tic, sector = tic_sector(name)
    digits = f"{tic:016d}"
    return f"tess/public/tid/s{sector:04d}/{digits[0:4]}/{digits[4:8]}/{digits[8:12]}/{digits[12:16]}/{name}"


def uri_from_key(key: str) -> str | None:
    if not key.endswith("_lc.fits"):
        return None
    if key.startswith("mast/hlsp/tess-spoc/"):
        return "mast:HLSP/tess-spoc/" + key[len("mast/hlsp/tess-spoc/"):]
    if key.startswith("tess/public/tid/"):
        return "mast:TESS/product/" + key.rsplit("/", 1)[-1]
    return None


def s3_list(prefix: str, delimiter: str = "", max_pages: int = AWS_MAX_PAGES) -> tuple[list[str], list[str]]:
    """Keys and common prefixes under a prefix of the AWS bucket (anonymous ListObjectsV2, 1000 per page)."""
    keys, prefixes, token = [], [], None
    for _ in range(max_pages):
        query = {"list-type": "2", "prefix": prefix}
        if delimiter:
            query["delimiter"] = delimiter
        if token:
            query["continuation-token"] = token
        xml = fetch(AWS + "?" + urllib.parse.urlencode(query), timeout=60).decode("utf-8", "replace")
        keys += re.findall(r"<Key>([^<]+)</Key>", xml)
        prefixes += re.findall(r"<Prefix>([^<]+)</Prefix>", xml)[1:] if delimiter else []
        token_hit = re.search(r"<NextContinuationToken>([^<]+)</NextContinuationToken>", xml)
        if "<IsTruncated>true</IsTruncated>" not in xml or not token_hit:
            return keys, prefixes
        token = token_hit.group(1)
    raise TimeoutError(f"more than {max_pages} pages under {prefix}")


def aws_sectors(product: str) -> list[int]:
    _, prefixes = s3_list(AWS_PREFIX[product], delimiter="/", max_pages=5)
    out = {int(m.group(1)) for p in prefixes if (m := re.search(r"/s(\d{4})/$", p))}
    return sorted(s for s in out if 0 < s <= MAX_SECTOR)


def aws_list(product: str, sector: int) -> dict[int, str]:
    """TIC -> URI for one sector from the AWS bucket listing (fallback when MAST's list is unavailable)."""
    keys, _ = s3_list(f"{AWS_PREFIX[product]}s{sector:04d}/")
    out: dict[int, str] = {}
    for key in keys:
        uri = uri_from_key(key)
        hit = tic_sector(key.rsplit("/", 1)[-1]) if uri else None
        if hit and hit[1] == sector:
            out[hit[0]] = uri
    return out


def parse_index(html: str, product: str) -> list[int]:
    return sorted({int(s) for s in LIST_PATTERN[product].findall(html) if 0 < int(s) <= MAX_SECTOR})


def cache_file(cache_dir: Path, product: str, sector: int) -> Path:
    return cache_dir / product / f"s{sector:04d}.json.gz"


def needs_fetch(path: Path, sector: int, newest: list[int], now: float) -> bool:
    if not path.exists():
        return True
    return sector in newest and now - path.stat().st_mtime > REFRESH_AFTER_DAYS * 86400


def load_lists(cache_dir: Path, deadline: float, log=print) -> dict[str, dict[int, dict[int, str]]]:
    """product -> sector -> {TIC: URI}; fetches missing or stale lists until the deadline, then uses the cache."""
    lists: dict[str, dict[int, dict[int, str]]] = {SPOC: {}, TESS_SPOC: {}}
    for product in (SPOC, TESS_SPOC):
        try:
            sectors = parse_index(fetch(INDEX[product], timeout=60).decode("utf-8", "replace"), product)
        except (urllib.error.URLError, TimeoutError, OSError) as error:
            cached = {int(p.name[1:5]) for p in (cache_dir / product).glob("s*.json.gz")}
            try:
                sectors = sorted(cached | set(aws_sectors(product)))
                log(f"{product}: MAST index unavailable ({error}); sectors from the AWS copy")
            except (urllib.error.URLError, TimeoutError, OSError) as aws_error:
                log(f"{product}: index unavailable at MAST ({error}) and AWS ({aws_error}); cached lists only")
                sectors = sorted(cached)
        newest = sectors[-REFRESH_NEWEST:]
        fetched = 0
        for sector in sectors:
            path = cache_file(cache_dir, product, sector)
            if needs_fetch(path, sector, newest, time.time()) and time.time() < deadline:
                try:
                    try:
                        text = fetch(INDEX[product] + LIST_NAME[product].format(s=sector)).decode("utf-8", "replace")
                        entries = parse_list(text)
                    except (urllib.error.URLError, TimeoutError, OSError) as error:
                        log(f"{product} S{sector}: MAST list unavailable ({error}); reading the AWS copy")
                        entries = aws_list(product, sector)
                    if entries:
                        path.parent.mkdir(parents=True, exist_ok=True)
                        tmp = path.with_suffix(".part")
                        tmp.write_bytes(gzip.compress(json.dumps(entries).encode()))
                        tmp.replace(path)
                        fetched += 1
                except (urllib.error.URLError, TimeoutError, OSError) as error:
                    log(f"{product} S{sector}: list unavailable ({error})")
            if path.exists():
                lists[product][sector] = {int(k): v for k, v in json.loads(gzip.decompress(path.read_bytes())).items()}
        log(f"{product}: {len(lists[product])} of {len(sectors)} sector lists available ({fetched} fetched now)")
    return lists


def availability(lists: dict[str, dict[int, dict[int, str]]], tics: set[int]) -> dict[int, dict[int, str]]:
    """TIC -> sector -> URI for the given stars; SPOC 2-min is preferred over TESS-SPOC in the same sector."""
    out: dict[int, dict[int, str]] = {}
    for product in (TESS_SPOC, SPOC):           # SPOC last, so it overwrites TESS-SPOC
        for sector, entries in lists[product].items():
            for tic in tics.intersection(entries):
                out.setdefault(tic, {})[sector] = entries[tic]
    return out


def local_sectors(caches: list[Path]) -> dict[int, set[int]]:
    found: dict[int, set[int]] = {}
    for base in caches:
        if not base.exists():
            continue
        for path in base.rglob("*lc.fits"):
            hit = tic_sector(path.name)
            if hit:
                found.setdefault(hit[0], set()).add(hit[1])
    return found


def target_path(lc_cache: Path, uri: str) -> Path:
    """Lightkurve cache layout: mastDownload/TESS/<stem>/<file> for SPOC, mastDownload/HLSP/<stem>_tp/<file> for HLSPs."""
    name = uri.rsplit("/", 1)[-1]
    stem = name[: -len("_lc.fits")]
    if uri.startswith("mast:HLSP/"):
        return lc_cache / "mastDownload" / "HLSP" / f"{stem}_tp" / name
    return lc_cache / "mastDownload" / "TESS" / stem / name


def download(uri: str, path: Path, timeout: float = 120.0) -> int:
    """AWS copy first (fast, independent of the MAST API), MAST if the file is not there (e.g. newest sectors)."""
    data = b""
    try:
        data = fetch(AWS + aws_key(uri), timeout=timeout)
    except (urllib.error.URLError, TimeoutError, OSError):
        pass
    if not data.startswith(b"SIMPLE"):
        data = fetch(DOWNLOAD + urllib.parse.quote(uri, safe=":/"), timeout=timeout)
    if not data.startswith(b"SIMPLE"):
        raise ValueError("not a FITS file")
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".part")
    tmp.write_bytes(data)
    tmp.replace(path)
    return len(data)


def priority(rows: list[tuple[int, str | None, float | None]]) -> list[int]:
    """HZ candidates first, then by evidence (highest first); each TIC once."""
    best: dict[int, tuple[int, float]] = {}
    for tic, hz, evidence in rows:
        key = (0 if hz in HZ_FIRST else 1, -(evidence or 0.0))
        best[tic] = min(best.get(tic, key), key)
    return sorted(best, key=lambda t: (best[t], t))


def missing_downloads(order: list[int], available: dict[int, dict[int, str]], local: dict[int, set[int]]) -> list[tuple[int, int, str]]:
    return [(tic, sector, available[tic][sector]) for tic in order
            for sector in sorted(set(available.get(tic, {})) - local.get(tic, set()))]


def matrix_rows(db_path: Path) -> list[tuple[int, str | None, float | None]]:
    with sqlite3.connect(f"file:{db_path}?mode=ro", uri=True) as db:
        return db.execute("SELECT tic_id, hz_status, evidence_score FROM candidate_matrix").fetchall()


def update_inventory(lists: dict, dry_run: bool, mark: bool, log=print) -> dict:
    conn = inventory.connect_db()
    try:
        inventory.ensure_table(conn)
        rows = inventory.candidate_rows(conn, None, None)
        available = availability(lists, {int(r["TIC"]) for r in rows})
        changed = []
        for row in rows:
            tic = int(row["TIC"])
            sectors = set(available.get(tic, {}))
            if not sectors:
                continue
            if dry_run:   # same rule as save_inventory, without writing: new = sectors not yet in a known inventory row
                old = conn.execute(f"SELECT sectors_text FROM {inventory.TABLE_SECTORS} WHERE TIC=?", (tic,)).fetchone()
                known = {int(x) for x in old[0].split(",") if x.strip().isdigit()} if old else None
                is_new = known is not None and bool(sectors - known)
                text = inventory.sector_text(sectors - known) if is_new else ""
            else:
                is_new, text = inventory.save_inventory(conn, tic, str(row["status"] or "CANDIDATE"), sectors, mark=mark)
            if is_new:
                changed.append({"tic": tic, "new_sectors": text})
        if not dry_run:
            conn.commit()
        log(f"inventory: {len(rows)} research targets, {len(changed)} with new sectors")
        return {"targets": len(rows), "new_sector_targets": changed, "tics": [int(r["TIC"]) for r in rows]}
    finally:
        conn.close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--budget-minutes", type=float, default=50.0)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--cache-dir", type=Path, default=Path("/Volumes/Astro/tess_sector_lists"))
    parser.add_argument("--lc-cache", type=Path, default=Path.home() / ".lightkurve/cache")
    parser.add_argument("--extra-cache", type=Path, action="append", default=[inventory.PROJECT_ROOT / "tess_fits"])
    parser.add_argument("--report", type=Path)
    parser.add_argument("--dry-run", action="store_true", help="fetch lists, write nothing, download nothing")
    parser.add_argument("--no-download", action="store_true")
    parser.add_argument("--no-mark", action="store_true", help="record sectors but do not mark RECHECK_NEW_SECTOR")
    args = parser.parse_args()
    start = time.time()
    deadline = start + args.budget_minutes * 60
    log = lambda msg: print(f"{datetime.now():%H:%M:%S} {msg}", flush=True)

    lists = load_lists(args.cache_dir, deadline, log)
    rows = matrix_rows(inventory.DB_PATH)
    inv = update_inventory(lists, args.dry_run, not args.no_mark, log)
    research = set(inv["tics"])
    available = availability(lists, research)
    order = [t for t in priority(rows) if t in research]
    local = local_sectors([args.lc_cache, *args.extra_cache])
    todo = missing_downloads(order, available, local)
    log(f"missing SPOC/TESS-SPOC light curves: {len(todo)} sectors for {len({t for t, _, _ in todo})} stars")

    done, failed, size = [], [], 0
    if not (args.dry_run or args.no_download) and todo:
        with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
            pending = {}
            queue = iter(todo)
            def submit():
                for item in queue:
                    if time.time() >= deadline:
                        return
                    pending[pool.submit(download, item[2], target_path(args.lc_cache, item[2]))] = item
                    if len(pending) >= args.workers * 2:
                        return
            submit()
            while pending:
                for future in as_completed(list(pending)):
                    tic, sector, _ = pending.pop(future)
                    try:
                        size += future.result()
                        done.append([tic, sector])
                    except Exception as error:  # one failed file must not stop the others
                        failed.append([tic, sector, str(error)[:120]])
                    if len(done) % 100 == 0 and done:
                        log(f"downloaded {len(done)} / {len(todo)}")
                    break
                submit()
    left = len(todo) - len(done) - len(failed)
    summary = {"lists": {p: len(v) for p, v in lists.items()}, "research_targets": inv["targets"],
               "new_sector_targets": len(inv["new_sector_targets"]), "missing_before": len(todo),
               "downloaded": len(done), "failed": len(failed), "left_for_next_run": left,
               "megabytes": round(size / 1e6, 1), "minutes": round((time.time() - start) / 60, 1),
               "dry_run": args.dry_run}
    log(json.dumps(summary))
    if args.report:
        args.report.write_text(json.dumps({"summary": summary, "new_sector_targets": inv["new_sector_targets"],
                                           "downloaded": done, "failed": failed}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
