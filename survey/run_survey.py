#!/usr/bin/env python3
"""K-dwarf survey runner: all K dwarfs within 500 ly, nearest first, resumable.

Steps (each can be interrupted and restarted at any time):
  init       load survey/data/targets.csv.gz into the state database (new targets are added,
             finished ones are kept). Stars that already carry a candidate in the matrix
             (dashboard/candidates-summary.json) get the state KNOWN and are skipped; --include-known
             searches them too.
  inventory  find the TESS light curves of every pending star (batched MAST queries). A failed
             batch stays pending and is retried on the next run; it is never marked "no data".
  search     download the light curves of each star into a temporary folder, run the transit search
             (survey/search.py), store the result and delete the files again.
  merge      take the stars of one shard (tic % N == i) from the state copy of a parallel job
  status     progress by state and distance
  export     detections -> survey/data/detections.json (input for the dashboard integration)

Typical use on the Mac:
  python3 survey/run_survey.py init
  python3 survey/run_survey.py inventory
  python3 survey/run_survey.py search --workers 6            # runs until done; Ctrl-C is safe
  python3 survey/run_survey.py search --max-distance 150     # e.g. the nearest stars first
  python3 survey/run_survey.py status
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sqlite3
import sys
import time
import traceback
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as C  # noqa: E402

STATES = ('PENDING', 'INVENTORIED', 'NO_DATA', 'DONE', 'ERROR', 'KNOWN')
KNOWN_CANDIDATES_FILE = Path(__file__).resolve().parents[1] / 'dashboard' / 'candidates-summary.json'
MAX_ATTEMPTS = 3
MAX_CONSECUTIVE_NETWORK_ERRORS = 25   # MAST down: stop instead of cycling through every star
DETECTIONS_FILE = C.DATA / 'detections.json'


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def connect(path: Path) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, timeout=60)
    conn.execute('PRAGMA journal_mode=WAL')
    conn.execute('''CREATE TABLE IF NOT EXISTS targets (
        tic INTEGER PRIMARY KEY, priority INTEGER, distance_ly REAL, star TEXT,
        state TEXT NOT NULL DEFAULT 'PENDING', observations TEXT, sectors INTEGER,
        result_status TEXT, result TEXT, attempts INTEGER NOT NULL DEFAULT 0, last_error TEXT,
        version TEXT, updated_at TEXT)''')
    conn.execute('CREATE INDEX IF NOT EXISTS targets_state ON targets(state, priority)')
    conn.execute('CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT)')
    return conn


# ------------------------------------------------------------------------------------------- init

def known_candidate_tics(path: Path = KNOWN_CANDIDATES_FILE) -> set[int]:
    """TIC ids that already have a candidate in the matrix (all colours, false positives included)."""
    if not path.is_file():
        return set()
    return {int(c['tic']) for c in json.loads(path.read_text(encoding='utf-8')).get('candidates', [])}


def mark_known(conn: sqlite3.Connection, include_known: bool = False, path: Path = KNOWN_CANDIDATES_FILE) -> int:
    """Stars with an existing candidate are skipped (state KNOWN). Finished stars keep their result.
    With include_known, KNOWN stars go back into the queue."""
    if include_known:
        n = conn.execute("UPDATE targets SET state='PENDING', updated_at=? WHERE state='KNOWN'", (now(),)).rowcount
        conn.commit()
        return -n
    known = known_candidate_tics(path)
    conn.execute('CREATE TEMP TABLE IF NOT EXISTS known_tics (tic INTEGER PRIMARY KEY)')
    conn.execute('DELETE FROM known_tics')
    conn.executemany('INSERT INTO known_tics VALUES (?)', [(tic,) for tic in known])
    n = conn.execute("""UPDATE targets SET state='KNOWN', updated_at=? WHERE tic IN (SELECT tic FROM known_tics)
                        AND state IN ('PENDING','INVENTORIED','NO_DATA','ERROR')""", (now(),)).rowcount
    conn.commit()
    return n


def cmd_init(conn: sqlite3.Connection, args) -> None:
    import targets as T
    rows = T.read(args.targets)
    before = conn.execute('SELECT COUNT(*) FROM targets').fetchone()[0]
    conn.executemany('''INSERT INTO targets (tic, priority, distance_ly, star, updated_at) VALUES (?,?,?,?,?)
                        ON CONFLICT(tic) DO UPDATE SET priority=excluded.priority, distance_ly=excluded.distance_ly,
                        star=excluded.star''',
                     [(r['tic'], r['priority'], r['distanceLy'], json.dumps(r), now()) for r in rows])
    conn.execute("INSERT OR REPLACE INTO meta VALUES ('targets_loaded', ?)", (now(),))
    conn.commit()
    after = conn.execute('SELECT COUNT(*) FROM targets').fetchone()[0]
    print(f'{len(rows)} targets in the catalogue, {after - before} new, {after} in the state database')
    conn.execute("INSERT OR REPLACE INTO meta VALUES ('include_known', ?)", ('1' if args.include_known else '0',))
    changed = mark_known(conn, args.include_known)
    skipped = conn.execute("SELECT COUNT(*) FROM targets WHERE state='KNOWN'").fetchone()[0]
    print(f'{skipped} stars with an existing matrix candidate are skipped (state KNOWN)'
          + (f'; {-changed} put back into the queue' if changed < 0 else ''))


# -------------------------------------------------------------------------------------- inventory

def cmd_inventory(conn: sqlite3.Connection, args) -> None:
    import inventory as I
    where = 'state = ?' + (' AND distance_ly <= ?' if args.max_distance else '')
    params: list[Any] = ['PENDING'] + ([args.max_distance] if args.max_distance else [])
    if args.refresh:  # new TESS sectors: re-inventory every star that is not waiting for its search
        where = "state IN ('PENDING','NO_DATA','DONE')" + (' AND distance_ly <= ?' if args.max_distance else '')
        params = params[1:]
    previous = {tic: (state, json.loads(obs) if obs else []) for tic, state, obs in
                conn.execute(f'SELECT tic, state, observations FROM targets WHERE {where}', params)}
    tics = [r[0] for r in conn.execute(f'SELECT tic FROM targets WHERE {where} ORDER BY priority', params)]
    if args.limit:
        tics = tics[:args.limit]
    print(f'inventory of {len(tics)} stars')
    # time budget: a MAST batch takes ~30 s, so a large --limit can outlast the job; the rest stays
    # PENDING for the next run instead of the job being cancelled with all its progress
    budget = args.minutes if isinstance(getattr(args, 'minutes', None), (int, float)) else None
    begin = time.monotonic()
    failed = 0
    for start in range(0, len(tics), C.INVENTORY_BATCH):
        if budget is not None and time.monotonic() - begin > budget * 60:
            print(f'  time budget of {budget:g} min reached: {len(tics) - start} stars stay pending', flush=True)
            break
        batch = tics[start:start + C.INVENTORY_BATCH]
        try:
            found = I.inventory_batch(batch)
        except Exception as exc:  # stays PENDING, retried next run
            failed += len(batch)
            print(f'  batch {start}: {exc} -> stays pending', flush=True)
            continue
        def new_state(tic: int, obs: list[dict]) -> str:
            state, before = previous.get(tic, ('PENDING', []))
            if state == 'DONE' and {o['sector'] for o in obs} <= {o['sector'] for o in before}:
                return 'DONE'                      # nothing new: keep the result
            return 'INVENTORIED' if obs else 'NO_DATA'
        conn.executemany('UPDATE targets SET state=?, observations=?, sectors=?, updated_at=? WHERE tic=?',
                         [(new_state(tic, obs), json.dumps(obs), len(obs), now(), tic) for tic, obs in found.items()])
        conn.commit()
        print(f'  {min(start + len(batch), len(tics))}/{len(tics)}', flush=True)
    print(f'inventory done, {failed} stars stay pending after MAST errors')


# ----------------------------------------------------------------------------------------- search

def process_star(tic: int, star: dict, observations: list[dict], cache: str) -> dict:
    """Worker: download, search, clean up. Runs in a separate process."""
    import inventory as I
    import search as S
    folder = Path(cache) / f'TIC_{tic}'
    try:
        files = I.product_files(observations)
        products, errors = [], []
        for item in files:
            try:
                products.append(S.load_product(I.download(item, folder), tic, star.get('contratio')))
            except I.NetworkError:
                raise                 # retry the whole star later instead of silently losing a sector
            except Exception as exc:  # one unreadable sector does not stop the star
                errors.append({'sector': item['sector'], 'error': str(exc)[:200]})
        record = S.search_products(products, star)
        record['productErrors'] = errors
        record['missingSectors'] = sorted({o['sector'] for o in observations} - {p['sector'] for p in products})
        return record
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def _clean(value: Any) -> Any:
    if isinstance(value, dict):
        return {k: _clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_clean(v) for v in value]
    if hasattr(value, 'item'):
        value = value.item()
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def cmd_search(conn: sqlite3.Connection, args) -> None:
    include = conn.execute("SELECT value FROM meta WHERE key='include_known'").fetchone()
    if not (include and include[0] == '1'):
        mark_known(conn)  # the matrix may have grown since init
    where = "(state = 'INVENTORIED' OR (state = 'ERROR' AND attempts < ?)"
    params: list[Any] = [MAX_ATTEMPTS]
    if args.redo:
        where += " OR (state = 'DONE' AND (version IS NULL OR version != ?))"
        params.append(C.VERSION)
    where += ')'
    if args.max_distance:
        where += ' AND distance_ly <= ?'
        params.append(args.max_distance)
    if getattr(args, 'shard', None):
        index, count = (int(x) for x in args.shard.split('/'))
        where += ' AND tic % ? = ?'
        params += [count, index]
    import priority as Q
    found = conn.execute(f'SELECT tic, star, observations, state FROM targets WHERE {where}', params).fetchall()
    # new stars before re-runs of older versions; within each, an Earth in the HZ most measurable first
    found.sort(key=lambda r: (r[3] == 'DONE', -Q.earth_hz_snr(json.loads(r[1]), len(json.loads(r[2] or '[]'))), r[0]))
    rows = [r[:3] for r in found][:int(args.limit) if args.limit else None]
    print(f'search of {len(rows)} stars with {args.workers} workers', flush=True)
    import inventory as I
    started, done, network_errors, consecutive = time.time(), 0, 0, 0
    deadline = started + args.minutes * 60 if getattr(args, 'minutes', None) else None
    out_of_time, give_up = False, None
    pool = ProcessPoolExecutor(max_workers=max(1, args.workers))
    futures = {pool.submit(process_star, tic, json.loads(star), json.loads(obs), str(args.cache)): tic
               for tic, star, obs in rows}
    pending = set(futures)
    try:
        while pending:
            finished, pending = wait(pending, timeout=30, return_when=FIRST_COMPLETED)
            for future in finished:
                if future.cancelled():  # left queued by the time budget
                    continue
                tic = futures[future]
                done += 1
                try:
                    record = _clean(future.result())
                    conn.execute('''UPDATE targets SET state='DONE', result_status=?, result=?, version=?,
                                    last_error=NULL, updated_at=? WHERE tic=?''',
                                 (record['status'], json.dumps(record, separators=(',', ':')), C.VERSION, now(), tic))
                    label = record['status']
                    consecutive = 0
                except I.NetworkError as exc:  # MAST unreachable: stays queued, no attempt used
                    network_errors += 1
                    consecutive += 1
                    conn.execute("UPDATE targets SET state='INVENTORIED', last_error=?, updated_at=? WHERE tic=?",
                                 (str(exc)[-500:], now(), tic))
                    label = f'NETWORK {exc}'[:120]
                except Exception as exc:
                    conn.execute('''UPDATE targets SET state='ERROR', attempts=attempts+1, last_error=?, updated_at=?
                                    WHERE tic=?''', (''.join(traceback.format_exception_only(exc))[-500:], now(), tic))
                    label = f'ERROR {exc}'[:120]
                conn.commit()
                rate = done / max(time.time() - started, 1) * 3600
                print(f'{done}/{len(rows)} TIC {tic}: {label}  ({rate:.0f} stars/h)', flush=True)
            if deadline and not out_of_time and time.time() >= deadline:
                # time budget used: queued stars stay queued, running ones get STRAGGLER_MINUTES to finish
                out_of_time = True
                give_up = time.time() + C.STRAGGLER_MINUTES * 60
                cancelled = sum(future.cancel() for future in pending)
                pending = {future for future in pending if not future.cancelled()}
                print(f'time budget of {args.minutes} min used - {cancelled} stars stay queued for the next run',
                      flush=True)
            if give_up and pending and time.time() >= give_up:
                print(f'{len(pending)} running stars did not finish within {C.STRAGGLER_MINUTES} min after the budget - '
                      'they stay queued for the next run', flush=True)
                break
            if consecutive >= MAX_CONSECUTIVE_NETWORK_ERRORS:
                print(f'MAST unreachable ({consecutive} network errors in a row) - stopping; run search again later',
                      flush=True)
                break
        if network_errors:
            print(f'{network_errors} stars hit MAST network errors and stay queued - run search again', flush=True)
    except KeyboardInterrupt:
        print('interrupted - finished stars are saved, restart to continue', flush=True)
        raise
    finally:
        # never wait for a stuck worker: unfinished stars were never written and stay INVENTORIED
        workers = list((getattr(pool, '_processes', None) or {}).values())
        stuck = bool(pending)
        pool.shutdown(wait=False, cancel_futures=True)
        if stuck:
            for process in workers:
                process.terminate()


# ---------------------------------------------------------------------------------------- shards

SHARD_COLUMNS = ('state', 'observations', 'sectors', 'result_status', 'result', 'attempts', 'last_error',
                 'version', 'updated_at')


def cmd_merge(conn: sqlite3.Connection, args) -> None:
    """Take the stars of one shard from a parallel job's copy of the state (tic % N == i)."""
    index, count = (int(x) for x in args.shard.split('/'))
    conn.execute('ATTACH DATABASE ? AS shard', (str(args.source),))
    columns = ', '.join(f'{c} = (SELECT s.{c} FROM shard.targets s WHERE s.tic = targets.tic)' for c in SHARD_COLUMNS)
    changed = conn.execute(f'''UPDATE targets SET {columns} WHERE tic % ? = ? AND EXISTS (
                                 SELECT 1 FROM shard.targets s WHERE s.tic = targets.tic AND
                                 (s.state IS NOT targets.state OR s.updated_at IS NOT targets.updated_at))''',
                           (count, index)).rowcount
    conn.commit()
    conn.execute('DETACH DATABASE shard')
    print(f'shard {index}/{count}: {changed} stars taken from {args.source}')


# ------------------------------------------------------------------------------- status / export

def cmd_queue(conn: sqlite3.Connection, args) -> None:
    """Stars still to search: never searched, retryable errors, and older search versions (second pass)."""
    left = conn.execute('''SELECT COUNT(*) FROM targets WHERE state IN ('PENDING', 'INVENTORIED')
                           OR (state = 'ERROR' AND attempts < ?)
                           OR (state = 'DONE' AND (version IS NULL OR version != ?))''', (MAX_ATTEMPTS, C.VERSION)).fetchone()[0]
    print(left)


def cmd_status(conn: sqlite3.Connection, args) -> None:
    total = conn.execute('SELECT COUNT(*) FROM targets').fetchone()[0]
    print(f'{total} targets')
    for state, n in conn.execute('SELECT state, COUNT(*) FROM targets GROUP BY state ORDER BY 2 DESC'):
        print(f'  {state:12s} {n}')
    print('results:')
    for status, n in conn.execute("SELECT result_status, COUNT(*) FROM targets WHERE state='DONE' GROUP BY 1 ORDER BY 2 DESC"):
        print(f'  {status:26s} {n}')
    print('done by distance:')
    for low in (0, 100, 200, 300, 400):
        row = conn.execute("SELECT COUNT(*), SUM(state IN ('DONE','NO_DATA')), SUM(state = 'KNOWN') FROM targets "
                           "WHERE distance_ly > ? AND distance_ly <= ?", (low, low + 100)).fetchone()
        print(f'  {low:3d}-{low + 100:3d} ly: {row[1] or 0} done, {row[2] or 0} skipped (known) of {row[0]}')


DETECTION_STATUSES = ('CANDIDATE', 'SINGLE_TRANSIT_CANDIDATE', 'REVIEW')


def cmd_export(conn: sqlite3.Connection, args) -> None:
    rows = conn.execute(f"SELECT tic, star, result FROM targets WHERE state='DONE' AND result_status IN "
                        f"({','.join('?' * len(DETECTION_STATUSES))}) ORDER BY priority", DETECTION_STATUSES).fetchall()
    progress = dict(conn.execute('SELECT state, COUNT(*) FROM targets GROUP BY state').fetchall())
    payload = {'schema': 1, 'version': C.VERSION, 'generated': now(), 'progress': progress,
               'detections': [{'star': json.loads(star), **json.loads(result)} for _, star, result in rows]}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, ensure_ascii=False, indent=1) + '\n')
    print(f'{len(rows)} detections -> {args.output}')


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--state', type=Path, default=C.DEFAULT_STATE, help='SQLite state database')
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('init'); p.add_argument('--targets', type=Path, default=C.TARGETS_FILE)
    p.add_argument('--include-known', action='store_true', help='also search stars that already have a matrix candidate')
    p = sub.add_parser('inventory'); p.add_argument('--max-distance', type=float); p.add_argument('--limit', type=int)
    p.add_argument('--minutes', type=float, help='time budget: stop starting new MAST batches after this many minutes')
    p.add_argument('--refresh', action='store_true', help='new TESS sectors: re-check all stars, re-queue those with new data')
    p = sub.add_parser('search'); p.add_argument('--workers', type=int, default=4); p.add_argument('--max-distance', type=float)
    p.add_argument('--limit', type=int); p.add_argument('--cache', type=Path, default=C.DEFAULT_CACHE)
    p.add_argument('--minutes', type=float, help='time budget: stop starting new stars after this many minutes')
    p.add_argument('--redo', action='store_true', help='also re-run stars searched with an older version (after the new ones)')
    p.add_argument('--shard', help='i/N: only stars with tic %% N == i (parallel jobs on separate copies of the state)')
    p = sub.add_parser('merge'); p.add_argument('source', type=Path); p.add_argument('--shard', required=True)
    sub.add_parser('status')
    sub.add_parser('queue')
    p = sub.add_parser('export'); p.add_argument('--output', type=Path, default=DETECTIONS_FILE)
    args = parser.parse_args(argv)
    conn = connect(args.state)
    {'init': cmd_init, 'inventory': cmd_inventory, 'search': cmd_search, 'status': cmd_status,
     'export': cmd_export, 'merge': cmd_merge, 'queue': cmd_queue}[args.command](conn, args)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
