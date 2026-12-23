#!/usr/bin/env python3
"""Strukturscan: beschreibt den Aufbau von Dateien, ohne Messwerte auszugeben.

Start:
    python3 strukturscan.py /Pfad/zur/Datei_oder_zum_Ordner

Optionen:
    --kopfzeile auto|ja|nein   Hat die CSV/Excel-Tabelle eine Kopfzeile? (Standard: auto)
    --pseudo                   Pseudostruktur zum Weitergeben: Namen ersetzt, Zahlen gerundet, Einheiten nur
                               als Art. Die echten Namen stehen getrennt in zuordnung_VERTRAULICH_*.json.
    --namen-verbergen          Auch Spalten-, Tabellen- und Einheitennamen durch Nummern ersetzen
    --dateinamen               Echte Dateinamen zeigen (Standard: Datei_001.csv usw.)
    --ausgabe ORDNER           Wohin der Bericht geschrieben wird (Standard: aktueller Ordner)

Im Bericht stehen: Format, Größe, Zeilenzahl, Spaltennamen, Datentypen, Einheiten, Anteil fehlender
Werte und ob Zahlenspalten sortiert sind oder Lücken haben. Nicht im Bericht: Messwerte, Texte aus Zellen, Minimum/Maximum, Werte aus FITS-Headern (Objekt,
Datum, Beobachter), Kommentare, Pfade und Texte von Fehlermeldungen.

Das Script öffnet Dateien nur lesend, sperrt Netzwerkzugriffe in Python und verschickt nichts.
Namen können selbst vertraulich sein: Bericht vor dem Weitergeben immer selbst durchlesen.
"""
import argparse
import csv
import gzip
import json
import os
import re
import sqlite3
import sys
import tarfile
import zipfile
from datetime import datetime
from pathlib import Path

SAMPLE_ROWS = 20000
JSON_LIMIT = 200 * 1024 * 1024
MAX_FILES = 5000
MISSING = {'', 'nan', 'null', 'none', 'na', 'n/a', '-', '--', 'inf', '-inf'}
CSV_EXT = {'.csv', '.tsv', '.txt', '.dat', '.tab'}
FITS_EXT = {'.fits', '.fit', '.fts'}
HDF_EXT = {'.h5', '.hdf5', '.hdf', '.nc'}
SQLITE_EXT = {'.db', '.sqlite', '.sqlite3'}
EXCEL_EXT = {'.xlsx', '.xlsm'}
KNOWN_EXT = (CSV_EXT | FITS_EXT | HDF_EXT | SQLITE_EXT | EXCEL_EXT |
             {'.json', '.jsonl', '.ndjson', '.parquet', '.npy', '.npz', '.zip', '.tar', '.tgz', '.gz', '.pkl',
              '.pickle', '.pt', '.pdf', '.png', '.jpg', '.md', '.xls', '.mat', '.sav', '.root', '.py'})

HIDE_NAMES = False
PSEUDO = False
mapping = {}    # nur lokal: Pseudonym -> echter Name (und Einheit)
pseudonyms = {}
masked = 0


def block_network(event, _args):
    if event in ('socket.connect', 'socket.getaddrinfo', 'socket.sendto', 'socket.bind'):
        raise PermissionError('Netzwerk gesperrt')


# ---------- Schutz: was darf in den Bericht? ----------

SAFE_NAME = re.compile(r'^[^\W\d][\w .\-/()\[\]%^*+°#:]{0,47}$')


def looks_like_value(text):
    return bool(re.search(r'\d{5,}|@|\d{1,4}[-./]\d{1,2}[-./]\d{1,4}|\d+[.,]\d+', text))


def pseudonym(kind, text):
    """Gleicher echter Name ergibt überall dasselbe Pseudonym, so bleibt der Zusammenhang erkennbar."""
    if (kind, text) not in pseudonyms:
        n, letters = sum(1 for k, _ in pseudonyms if k == kind) + 1, ''
        while n:
            n, rest = divmod(n - 1, 26)
            letters = chr(97 + rest) + letters
        pseudonyms[kind, text] = kind + '_' + letters
        mapping[kind + '_' + letters] = {'name': text}
    return pseudonyms[kind, text]


def simple_type(text):
    """Grober Datentyp: genaue Formate (z. B. FITS 10A) können eine Datei wiedererkennbar machen."""
    t = text.lower()
    if t.startswith('fits '):
        code = re.sub(r'[^A-Z]', '', text[5:].split('(')[0])[:1]
        return {'A': 'Text', 'L': 'Ja/Nein', 'X': 'Bits', 'P': 'Liste', 'Q': 'Liste', 'D': 'Kommazahl',
                'E': 'Kommazahl', 'F': 'Kommazahl', 'C': 'komplexe Zahl', 'M': 'komplexe Zahl'}.get(code, 'Ganzzahl')
    if t.startswith('bild/array'):
        return 'Array, ' + ('Kommazahl' if '-' in t else 'Ganzzahl')
    if re.match(r'^[iu]\d+$', t) or 'int' in t:
        return 'Ganzzahl'
    if re.match(r'^f\d+$', t) or re.search('real|float|double|decimal|numeric', t):
        return 'Kommazahl'
    if re.match(r'^[osuv]\d+$', t) or re.search('text|char|string|utf', t):
        return 'Text'
    if re.search('date|time', t):
        return 'Datum'
    if 'bool' in t or t == 'b8':
        return 'Ja/Nein'
    return 'anderer Typ'


UNIT_KINDS = [('Zeit', 's|sec|second|seconds|ms|us|ns|min|h|hr|d|day|days|yr|jd|bjd|mjd|btjd'),
              ('Energie', 'ev|kev|mev|gev|erg|j'), ('Zählrate', r'(ct|cts|count|counts|ph|photon|photons)([/ ].*)?|e-?/s'),
              ('Fluss', r'(erg|w|jy|mjy|ujy).*[/ ].*|jy|mjy|ujy|electron.*'), ('Helligkeit', 'mag|mmag'),
              ('Winkel', 'deg|rad|arcsec|arcmin|mas|uas'), ('Länge', 'm|cm|mm|um|nm|angstrom|km|au|pc|kpc|pixel|pix'),
              ('Frequenz', 'hz|khz|mhz|ghz'), ('Temperatur', 'k|degc')]


def unit_kind(text):
    for kind, pattern in UNIT_KINDS:
        if re.match('^(%s)$' % pattern, text.strip().lower()):
            return kind
    return 'andere'


def rounded(n):
    """Auf eine geltende Ziffer: 22.300.000 wird 20.000.000."""
    return n if n < 10 else round(n, 1 - len(str(int(n))))


def order_of(values):
    """Ist eine Zahlenspalte sortiert, gleichmäßig abgetastet, mit Lücken? Ohne Zahlenangabe."""
    values = [v for v in values if v == v and abs(v) != float('inf')]
    if len(values) < 10:
        return None
    steps = [b - a for a, b in zip(values, values[1:])]
    if min(steps) < 0 or max(steps) == 0:
        return None
    middle = sorted(steps)[len(steps) // 2]
    if middle <= 0:
        return 'aufsteigend'
    if max(steps) > 5 * middle:
        return 'aufsteigend, mit Lücken'
    even = sum(1 for x in steps if abs(x - middle) <= 0.01 * middle) >= 0.95 * len(steps)
    return 'aufsteigend, ' + ('gleichmäßige' if even else 'ungleichmäßige') + ' Abstände'


def name(text, fallback):
    """Namen nur ausgeben, wenn sie wie Namen aussehen und nicht wie Daten."""
    global masked
    text = str(text).strip()
    if PSEUDO:
        if fallback == 'Typ':
            return simple_type(text)
        kind = 'spalte' if fallback.startswith('Spalte') else 'feld' if fallback.startswith('Schlüssel') else 'tabelle'
        return pseudonym(kind, text)
    if HIDE_NAMES:
        return fallback
    if SAFE_NAME.match(text) and not looks_like_value(text):
        return text
    masked += 1
    return fallback + ' (verborgen)'


def unit(text):
    if text is None or HIDE_NAMES:
        return None
    if isinstance(text, bytes):
        text = text.decode('utf-8', 'replace')
    text = str(text).strip()
    if not text:
        return None
    if PSEUDO:
        return text
    ok = len(text) <= 24 and re.match(r"^[A-Za-zµμÅ°%0-9 ./*^()\-+']+$", text) and not re.search(r'\d{3,}', text)
    return text if ok else 'verborgen'


# ---------- Tabellen aus Text ----------

def is_number(cell):
    try:
        float(cell.replace(',', '.'))
        return True
    except ValueError:
        return False


def cell_type(cell):
    c = cell.strip()
    if c.lower() in MISSING:
        return None
    if re.match(r'^[+-]?\d+$', c):
        return 'Ganzzahl'
    if is_number(c):
        return 'Kommazahl'
    if c.lower() in ('true', 'false'):
        return 'Ja/Nein'
    if re.match(r'^\d{4}-\d{2}-\d{2}([T ].*)?$', c) or re.match(r'^\d{1,2}[./]\d{1,2}[./]\d{2,4}$', c):
        return 'Datum'
    return 'Text'


def merge_types(types):
    types = {t for t in types if t}
    if not types:
        return 'leer'
    if types == {'Ganzzahl', 'Kommazahl'}:
        return 'Kommazahl'
    return types.pop() if len(types) == 1 else 'gemischt (' + ', '.join(sorted(types)) + ')'


def table_info(rows, header_mode):
    """rows: Stichprobe als Textzellen. Kopfzeile nur zeigen, wenn sie sicher eine ist."""
    if not rows:
        return {'columns': []}, False
    first, body = rows[0], rows[1:]
    width = max(len(r) for r in rows)
    first_types = [cell_type(c) for c in first]
    body_types = [merge_types(cell_type(r[i]) for r in body if i < len(r)) for i in range(width)]
    note = None
    if header_mode == 'ja':
        header = True
    elif header_mode == 'nein':
        header = False
    else:
        text_only = all(t == 'Text' for t in first_types) and len(set(first)) == len(first)
        # Sicher ist eine Kopfzeile nur, wenn darunter auch andere Typen als Text stehen.
        header = text_only and any(t not in ('Text', 'leer') for t in body_types)
        if not header:
            note = ('Kopfzeile nicht sicher erkannt, Spaltennamen verborgen. '
                    'Falls Zeile 1 nur Namen enthält: --kopfzeile ja')
    data = body if header or (text_only_header(first_types) and header_mode == 'auto') else rows
    columns = []
    for i in range(width):
        cells = [r[i] if i < len(r) else '' for r in data]
        missing = sum(1 for c in cells if c.strip().lower() in MISSING)
        fallback = 'Spalte_%d' % (i + 1)
        kind = merge_types(cell_type(c) for c in cells)
        numbers = [float(c.replace(',', '.')) for c in cells if cell_type(c)] if kind in ('Ganzzahl', 'Kommazahl') else []
        columns.append({'name': name(first[i], fallback) if header and i < len(first) else fallback,
                        'type': kind, 'missing': percent(missing, len(cells)), 'order': order_of(numbers)})
    info = {'columns': columns}
    if note:
        info['note'] = note
    return info, header


def text_only_header(types):
    return all(t == 'Text' for t in types)


def percent(part, total):
    if not total or not part:
        return '0 %'
    value = 100 * part / total
    return '< 1 %' if value < 1 else '%d %%' % round(value)


def open_text(path):
    if path.suffix.lower() == '.gz':
        return gzip.open(path, 'rt', encoding='utf-8', errors='replace', newline='')
    return open(path, 'r', encoding='utf-8-sig', errors='replace', newline='')


def scan_csv(path, args):
    comments, lines, total = 0, [], 0
    with open_text(path) as f:
        for line in f:
            if line.startswith(('#', '\\', '|')):
                comments += 1
                continue
            if not line.strip():
                continue
            total += 1
            if len(lines) <= SAMPLE_ROWS:
                lines.append(line)
    probe = lines[:50]
    delimiter, best = None, 0
    for d in (',', ';', '\t', '|'):
        counts = [len(r) for r in csv.reader(probe, delimiter=d)]
        if counts and min(counts) > 1 and min(counts) == max(counts) and min(counts) > best:
            delimiter, best = d, min(counts)
    if delimiter:
        rows = list(csv.reader(lines, delimiter=delimiter))
    else:
        rows = [line.split() for line in lines]
        widths = {len(r) for r in rows[:50]}
        if len(widths) != 1 or widths == {1}:
            return {'format': 'Text ohne erkennbare Tabelle', 'rows': total, 'comments': comments}
    info, header = table_info(rows, args.kopfzeile)
    label = {',': 'Komma', ';': 'Semikolon', '\t': 'Tabulator', '|': 'Senkrechtstrich', None: 'Leerzeichen'}[delimiter]
    info.update(format='Texttabelle, Trennzeichen ' + label, rows=total - (1 if header else 0), comments=comments)
    return info


def scan_excel(path, args):
    import openpyxl
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    parts = []
    for i, sheet in enumerate(book.worksheets, 1):
        rows, total = [], 0
        for row in sheet.iter_rows(values_only=True):
            if all(c is None for c in row):
                continue
            total += 1
            if len(rows) <= SAMPLE_ROWS:
                rows.append(['' if c is None else str(c) for c in row])
        info, header = table_info(rows, args.kopfzeile)
        info.update(title=name(sheet.title, 'Blatt_%d' % i), rows=total - (1 if header else 0))
        parts.append(info)
    book.close()
    return {'format': 'Excel', 'parts': parts}


# ---------- Wissenschaftliche Formate ----------

def array_order(array):
    import numpy as np
    array = np.asarray(array)
    return order_of(array.astype(float).tolist()) if array.ndim == 1 and array.dtype.kind in 'iuf' else None


def nan_share(array):
    import numpy as np
    array = np.asarray(array)
    if array.dtype.kind != 'f' or not array.size:
        return None
    return percent(int((~np.isfinite(array)).sum()), array.size)


def scan_fits(path, _args):
    from astropy.io import fits
    parts = []
    with fits.open(path, mode='readonly', memmap=path.suffix.lower() != '.gz') as hdus:
        for i, hdu in enumerate(hdus):
            part = {'title': name(hdu.name or 'PRIMARY', 'HDU_%d' % i),
                    'keywords': [] if PSEUDO else sorted({name(k, 'KEY') for k in hdu.header if k and k not in ('COMMENT', 'HISTORY')})}
            if isinstance(hdu, (fits.BinTableHDU, fits.TableHDU)) and not isinstance(hdu, fits.CompImageHDU):
                part['rows'] = int(hdu.header.get('NAXIS2', 0))
                part['columns'] = []
                for j, col in enumerate(hdu.columns, 1):
                    entry = {'name': name(col.name, 'Spalte_%d' % j), 'type': 'FITS ' + str(col.format),
                             'unit': unit(col.unit)}
                    try:
                        sample = hdu.data[col.name][:SAMPLE_ROWS]
                        entry['missing'], entry['order'] = nan_share(sample), array_order(sample)
                    except Exception:
                        pass
                    part['columns'].append(entry)
            else:
                part['shape'] = [int(x) for x in getattr(hdu, 'shape', ()) or ()]
                part['type'] = 'Bild/Array, BITPIX %s' % hdu.header.get('BITPIX')
                part['unit'] = unit(hdu.header.get('BUNIT'))
            parts.append(part)
    return {'format': 'FITS', 'parts': parts}


def scan_hdf(path, _args):
    import h5py
    parts = []

    def walk(group, prefix, depth):
        keys = list(group.keys())
        # Viele Geschwister heißen oft wie die Objekte selbst: dann nur eines beschreiben.
        many = len(keys) > 30
        for i, key in enumerate(keys[:1] if many else keys, 1):
            item = group[key]
            label = 'Eintrag_1 (stellvertretend für %d)' % len(keys) if many else name(key, 'Eintrag_%d' % i)
            full = prefix + '/' + label
            if isinstance(item, h5py.Dataset):
                part = {'title': full, 'shape': [int(x) for x in item.shape or ()], 'type': str(item.dtype.kind) +
                        str(8 * item.dtype.itemsize) if not item.dtype.names else 'Tabelle',
                        'unit': unit(item.attrs.get('units', item.attrs.get('unit'))),
                        'keywords': [] if PSEUDO else sorted(name(a, 'Attribut') for a in item.attrs)}
                if item.dtype.names:
                    part['columns'] = [{'name': name(n, 'Spalte_%d' % j), 'type': str(item.dtype[n].kind) +
                                        str(8 * item.dtype[n].itemsize)} for j, n in enumerate(item.dtype.names, 1)]
                elif item.ndim == 1:
                    sample = item[:SAMPLE_ROWS]
                    part['missing'], part['order'] = nan_share(sample), array_order(sample)
                parts.append(part)
            elif depth < 8:
                walk(item, full, depth + 1)

    with h5py.File(path, 'r') as f:
        walk(f, '', 0)
    return {'format': 'HDF5/NetCDF', 'parts': parts}


def scan_parquet(path, _args):
    import pyarrow.parquet as pq
    f = pq.ParquetFile(path)
    return {'format': 'Parquet', 'rows': f.metadata.num_rows,
            'columns': [{'name': name(c.name, 'Spalte_%d' % i), 'type': str(c.type).split('<')[0].split('[')[0]}
                        for i, c in enumerate(f.schema_arrow, 1)]}


def scan_numpy(path, _args):
    import numpy as np

    def describe(array, title):
        part = {'title': title, 'shape': [int(x) for x in array.shape]}
        if array.dtype.names:
            part['columns'] = [{'name': name(n, 'Spalte_%d' % i), 'type': str(array.dtype[n].kind) +
                                str(8 * array.dtype[n].itemsize)} for i, n in enumerate(array.dtype.names, 1)]
        else:
            part['type'] = str(array.dtype.kind) + str(8 * array.dtype.itemsize)
        return part

    if path.suffix.lower() == '.npy':
        return {'format': 'NumPy', 'parts': [describe(np.load(path, mmap_mode='r', allow_pickle=False), 'Array')]}
    parts = []
    with np.load(path, allow_pickle=False) as z:
        for i, key in enumerate(z.files, 1):
            parts.append(describe(z[key], name(key, 'Array_%d' % i)))
    return {'format': 'NumPy-Archiv', 'parts': parts}


def scan_sqlite(path, _args):
    conn = sqlite3.connect(path.resolve().as_uri() + '?mode=ro&immutable=1', uri=True)
    parts = []
    try:
        tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")]
        for i, table in enumerate(tables, 1):
            q = '"' + table.replace('"', '""') + '"'
            columns = [{'name': name(c[1], 'Spalte_%d' % j), 'type': name(c[2], 'Typ') if c[2] else 'ohne Typ'}
                       for j, c in enumerate(conn.execute('PRAGMA table_info(%s)' % q), 1)]
            parts.append({'title': name(table, 'Tabelle_%d' % i), 'columns': columns,
                          'rows': conn.execute('SELECT COUNT(*) FROM %s' % q).fetchone()[0]})
    finally:
        conn.close()
    return {'format': 'SQLite', 'parts': parts}


# ---------- JSON und Archive ----------

def json_shape(values, depth=0):
    """Gemeinsamer Aufbau mehrerer JSON-Werte, nur Schlüssel und Typen."""
    kinds = set()
    for v in values:
        kinds.add('Objekt' if isinstance(v, dict) else 'Liste' if isinstance(v, list) else
                  'Ja/Nein' if isinstance(v, bool) else 'Ganzzahl' if isinstance(v, int) else
                  'Kommazahl' if isinstance(v, float) else 'leer' if v is None else 'Text')
    out = {'type': '/'.join(sorted(kinds)) or 'leer'}
    dicts = [v for v in values if isinstance(v, dict)]
    if dicts and depth < 6:
        keys = []
        for d in dicts:
            keys += [k for k in d if k not in keys] if len(keys) <= 60 else []
        if len(keys) > 60:
            out['type'] += ' mit vielen Schlüsseln (Namen verborgen)'
            out['children'] = [('je Eintrag', json_shape([v for d in dicts[:20] for v in list(d.values())[:20]], depth + 1))]
        else:
            out['children'] = [(name(k, 'Schlüssel_%d' % i), json_shape([d[k] for d in dicts if k in d], depth + 1))
                               for i, k in enumerate(keys, 1)]
    items = [x for v in values if isinstance(v, list) for x in v[:200]][:2000]
    if items and depth < 6:
        out.setdefault('children', []).append(('Listenelement', json_shape(items, depth + 1)))
    return out


def scan_json(path, _args):
    if path.suffix.lower() in ('.jsonl', '.ndjson'):
        sample, total = [], 0
        with open_text(path) as f:
            for line in f:
                if line.strip():
                    total += 1
                    if len(sample) < 2000:
                        sample.append(json.loads(line))
        return {'format': 'JSON-Zeilen', 'rows': total, 'json': json_shape(sample)}
    if path.stat().st_size > JSON_LIMIT:
        return {'format': 'JSON', 'note': 'Größer als 200 MB, Inhalt nicht gelesen'}
    with open_text(path) as f:
        return {'format': 'JSON', 'json': json_shape([json.load(f)])}


def ext_of(filename):
    suffix = Path(filename).suffix.lower()
    return suffix if suffix in KNOWN_EXT else 'andere' if suffix else 'ohne Endung'


def scan_archive(path, _args):
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            files = [n.filename for n in z.infolist() if not n.is_dir()]
    else:
        with tarfile.open(path, 'r:*') as t:
            files = [m.name for m in t if m.isfile()]
    counts = {}
    for f in files:
        counts[ext_of(f)] = counts.get(ext_of(f), 0) + 1
    listing = ', '.join('%d× %s' % (n, e) for e, n in sorted(counts.items()))
    return {'format': 'Archiv', 'note': 'Inhalt: %s. Für Details selbst entpacken und den Ordner scannen.' % listing}


def scan_file(path, args):
    suffix = path.suffix.lower()
    inner = Path(path.stem).suffix.lower() if suffix == '.gz' else suffix
    try:
        if suffix == '.tgz' or (suffix == '.gz' and inner == '.tar') or suffix in ('.zip', '.tar'):
            return scan_archive(path, args)
        if inner in CSV_EXT:
            return scan_csv(path, args)
        if inner in FITS_EXT:
            return scan_fits(path, args)
        if suffix in HDF_EXT:
            return scan_hdf(path, args)
        if suffix == '.parquet':
            return scan_parquet(path, args)
        if suffix in ('.npy', '.npz'):
            return scan_numpy(path, args)
        if suffix in SQLITE_EXT:
            return scan_sqlite(path, args)
        if suffix in EXCEL_EXT:
            return scan_excel(path, args)
        if suffix in ('.json', '.jsonl', '.ndjson'):
            return scan_json(path, args)
        if suffix in ('.pkl', '.pickle', '.pt'):
            return {'format': 'Pickle', 'note': 'Nicht geöffnet: Solche Dateien können beim Laden Code ausführen.'}
        return {'format': 'Nicht unterstützt (%s)' % ext_of(path.name)}
    except ImportError as exc:
        package = {'astropy.io': 'astropy'}.get(exc.name or '', (exc.name or 'unbekannt').split('.')[0])
        return {'format': ext_of(path.name), 'note': 'Paket fehlt: python3 -m pip install ' + package}
    except Exception as exc:  # nur die Art des Fehlers: Fehlertexte können Datenwerte enthalten
        return {'format': ext_of(path.name), 'note': 'Nicht lesbar (%s)' % type(exc).__name__}


# ---------- Bericht ----------

def size_text(n):
    for u in ('B', 'KB', 'MB', 'GB'):
        if n < 1024 or u == 'GB':
            return ('%d %s' if u == 'B' else '%.1f %s') % (n, u)
        n /= 1024


def number(n):
    return format(n, ',').replace(',', '.')


def signature(info):
    """Gleicher Aufbau trotz anderer Zeilenzahl, Form oder Lücken."""
    def strip(x):
        if isinstance(x, dict):
            return {k: strip(v) for k, v in x.items() if k not in ('rows', 'missing', 'shape', 'comments', 'order')}
        return [strip(v) for v in x] if isinstance(x, (list, tuple)) else x
    return json.dumps(strip(info), sort_keys=True, ensure_ascii=False)


def coarse(info):
    """Pseudostruktur: Zahlen runden, Typen und Einheiten nur grob. Echte Einheiten gehen in die Zuordnung."""
    if info.get('rows') is not None:
        info['rows'] = rounded(info['rows'])
    if info.get('shape'):
        info['shape'] = [rounded(x) for x in info['shape']]
    known = {'Text', 'Ganzzahl', 'Kommazahl', 'Datum', 'Ja/Nein', 'leer', 'Tabelle'}
    for item in [info] + info.get('columns', []):
        if item.get('type') and item['type'] not in known and not item['type'].startswith('gemischt'):
            item['type'] = simple_type(item['type'])
        if item.get('unit'):
            label = item.get('name') or item.get('title', '')
            real = mapping.setdefault(label, {}).setdefault('einheiten', [])
            if item['unit'] not in real:
                real.append(item['unit'])
            item['unit'] = unit_kind(item['unit'])
    for part in info.get('parts', []):
        coarse(part)
    return info


def json_lines(shape, indent):
    out = []
    for label, child in shape.get('children', []):
        out.append('%s- %s: %s' % (indent, label, child['type']))
        out += json_lines(child, indent + '  ')
    return out


def part_lines(info, indent=''):
    out = []
    if info.get('rows') is not None:
        out.append(indent + 'Zeilen: ' + number(info['rows']))
    if info.get('comments'):
        out.append(indent + 'Kommentarzeilen: %s (Inhalt verborgen)' % number(info['comments']))
    if info.get('shape') is not None:
        out.append(indent + 'Form: ' + (' × '.join(number(x) for x in info['shape']) or 'leer'))
    for key, label in (('type', 'Typ'), ('unit', 'Einheit'), ('missing', 'Fehlend'), ('order', 'Reihenfolge'), ('note', 'Hinweis')):
        if info.get(key):
            out.append('%s%s: %s' % (indent, label, info[key]))
    if info.get('columns'):
        out.append(indent + 'Spalten (%d):' % len(info['columns']))
        for c in info['columns']:
            extra = ['Einheit ' + c['unit']] if c.get('unit') else []
            extra += ['fehlend ' + c['missing']] if c.get('missing') else []
            extra += [c['order']] if c.get('order') else []
            out.append('%s  - %s: %s' % (indent, c['name'], ', '.join([c['type']] + extra)))
    if info.get('keywords'):
        out.append(indent + 'Header-Schlüssel (nur Namen): ' + ', '.join(info['keywords']))
    if info.get('json'):
        out.append(indent + 'Aufbau: ' + info['json']['type'])
        out += json_lines(info['json'], indent + '  ')
    for part in info.get('parts', []):
        out.append('%s[%s]' % (indent, part.get('title', 'Teil')))
        out += part_lines(part, indent + '  ')
    return out


def free_name(folder, prefix, ending):
    stem = '%s_%s' % (prefix, datetime.now().strftime('%Y-%m-%d_%H%M%S'))
    target, n = folder / (stem + ending), 1
    while target.exists():
        n += 1
        target = folder / ('%s_%d%s' % (stem, n, ending))
    return target


def write_pseudo(groups, total, folder):
    out = ['PSEUDOSTRUKTUR (Namen ersetzt, Zahlen gerundet, keine Messwerte)',
           'Gleiche Bezeichnung heißt: gleicher Name im Original', '', 'Ziel: BITTE ERGÄNZEN']
    for n, group in enumerate(sorted(groups.values(), key=lambda g: -g['size']), 1):
        count, info = len(group['files']), dict(group['info'])
        if count > 1 and group['rows']:
            info['rows'] = rounded(max(group['rows']))
        out += ['', 'AUFBAU %d: %s' % (n, info['format']),
                'Dateien: ca. %s, zusammen ca. %s' % (number(rounded(count)), size_text(rounded(group['size'])))]
        out += [re.sub(r'^(\s*)(Zeilen|Form): ', r'\1\2: ca. ', line) for line in part_lines(info)]
    out = [line.replace('ca. leer', 'leer') for line in out]
    text = '\n'.join(out) + '\n'
    target = free_name(folder, 'pseudostruktur', '.txt')
    with open(target, 'x', encoding='utf-8') as f:
        f.write(text)
    secret = free_name(folder, 'zuordnung_VERTRAULICH', '.json')
    with os.fdopen(os.open(secret, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), 'w', encoding='utf-8') as f:
        json.dump(mapping, f, ensure_ascii=False, indent=2)
    print(text)
    print('Zum Weitergeben (vorher durchlesen, Ziel ergänzen): %s' % target)
    print('NICHT weitergeben, enthält die echten Namen: %s' % secret)


def main():
    global HIDE_NAMES, PSEUDO
    parser = argparse.ArgumentParser(description='Beschreibt den Aufbau von Dateien ohne Messwerte.')
    parser.add_argument('pfad', type=Path)
    parser.add_argument('--kopfzeile', choices=('auto', 'ja', 'nein'), default='auto')
    parser.add_argument('--pseudo', action='store_true')
    parser.add_argument('--namen-verbergen', action='store_true')
    parser.add_argument('--dateinamen', action='store_true')
    parser.add_argument('--ausgabe', type=Path, default=Path.cwd())
    args = parser.parse_args()
    HIDE_NAMES, PSEUDO = args.namen_verbergen, args.pseudo
    if PSEUDO and (args.dateinamen or args.namen_verbergen):
        sys.exit('--pseudo ersetzt alle Namen, bitte ohne --dateinamen und --namen-verbergen starten.')
    sys.addaudithook(block_network)
    csv.field_size_limit(10 ** 9)

    root = args.pfad.expanduser()
    if not root.exists():
        sys.exit('Pfad nicht gefunden.')
    if root.is_file():
        files = [root]
    else:
        files = []
        for folder, dirs, names in os.walk(root, followlinks=False):
            dirs[:] = sorted(d for d in dirs if not d.startswith('.'))
            files += [Path(folder) / n for n in sorted(names)
                      if not n.startswith('.') and not (Path(folder) / n).is_symlink()]
    skipped = max(0, len(files) - MAX_FILES)
    files = files[:MAX_FILES]

    groups, total = {}, 0
    for i, path in enumerate(files, 1):
        print('\rLese Datei %d von %d ...' % (i, len(files)), end='', file=sys.stderr, flush=True)
        try:
            size = path.stat().st_size
        except OSError:
            continue
        total += size
        info = scan_file(path, args)
        if PSEUDO:
            info = coarse(info)
        ending = ext_of(path.name)
        label = path.name if args.dateinamen else 'Datei_%03d%s' % (i, ending if ending.startswith('.') else '')
        group = groups.setdefault((ending, signature(info)), {'info': info, 'files': [], 'size': 0, 'rows': []})
        group['files'].append(label)
        group['size'] += size
        if info.get('rows') is not None:
            group['rows'].append(info['rows'])
    print(file=sys.stderr)

    if PSEUDO:
        write_pseudo(groups, total, args.ausgabe.expanduser())
        return

    out = ['STRUKTURBERICHT (nur Aufbau, keine Messwerte)',
           'Dateien: %s, zusammen %s' % (number(len(files)), size_text(total)),
           'Datentypen und fehlende Werte aus höchstens %s Zeilen je Tabelle' % number(SAMPLE_ROWS)]
    if skipped:
        out.append('Nicht gelesen, weil zu viele Dateien: ' + number(skipped))
    if masked:
        out.append('Einige Namen sahen wie Daten aus und wurden verborgen')
    for n, group in enumerate(sorted(groups.values(), key=lambda g: -g['size']), 1):
        count = len(group['files'])
        out += ['', '=' * 60, 'AUFBAU %d: %s' % (n, group['info']['format']),
                'Dateien: %s (%s%s), %s' % (number(count), ', '.join(group['files'][:3]),
                                            ' ...' if count > 3 else '', size_text(group['size']))]
        info = dict(group['info'])
        if count > 1 and group['rows']:
            info.pop('rows', None)
            out.append('Zeilen je Datei: %s bis %s' % (number(min(group['rows'])), number(max(group['rows']))))
        if count > 1:
            out.append('Beschrieben ist die erste Datei, die anderen sind gleich aufgebaut')
        out += part_lines(info)

    text = '\n'.join(out) + '\n'
    target = free_name(args.ausgabe.expanduser(), 'strukturbericht', '.txt')
    with open(target, 'x', encoding='utf-8') as f:
        f.write(text)
    print(text)
    print('Gespeichert: %s' % target)
    print('Bitte erst durchlesen, dann weitergeben. Das Script hat nichts verschickt.')


if __name__ == '__main__':
    main()
