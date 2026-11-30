#!/usr/bin/env python3
"""Frozen, label-aware diagnostic audit; never boosts scores from catalogue labels.

Catalogue ephemerides are positive-control references, not a blind recovery test.
The production matrix and candidate database are read-only throughout this audit.
"""
import argparse
import csv
import hashlib
import json
import math
import sqlite3
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from astropy.io import fits

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS / 'main'))
sys.path.insert(0, str(SCRIPTS / 'special'))
import build_candidate_matrix as matrix
import run_level5_green_purple_batch as level5
from focus_transit_candidate import phase_distance, flatten

COMPONENTS = ['transit_stability_score', 'sap_pdcsap_score', 'odd_even_score', 'data_window_score', 'shape_score', 'activity_score', 'followup_score']


def reference_ephemeris(rows, tic, endpoints):
    choices = []
    for r in rows:
        if r.get('tic_id') != f'TIC {tic}' or not r.get('pl_orbper') or r.get('pl_tranmid') is None:
            continue
        p, epoch = float(r['pl_orbper']), float(r['pl_tranmid']) - 2457000
        pe = max(abs(r.get('pl_orbpererr1') or 0), abs(r.get('pl_orbpererr2') or 0))
        te = max(abs(r.get('pl_tranmiderr1') or 0), abs(r.get('pl_tranmiderr2') or 0))
        if pe <= 0 or te <= 0:
            continue
        # Conservative linear error envelope for reference selection; not a fit.
        envelope = max(te + abs((t - epoch) / p) * pe for t in endpoints)
        choices.append((envelope, r, p, epoch))
    if not choices:
        return None
    envelope, r, p, epoch = min(choices, key=lambda x: x[0])
    return {'period': p, 'epoch_btjd': epoch, 'duration_days': (r['pl_trandur'] / 24) if r.get('pl_trandur') else None,
            'timing_error_envelope_days': envelope, 'reference': r['pl_refname'],
            'selection': 'Smallest linear period+epoch error envelope over local observation endpoints, before flux inspection.'}


def native_comparison(path, row, reference):
    with fits.open(path) as hdul:
        if int(hdul[0].header.get('TICID', -1)) != row['TIC']:
            raise ValueError('Native FITS identity mismatch')
        d = hdul[1].data
        t, pdc, sap = [np.asarray(d[k], dtype=float) for k in ['TIME', 'PDCSAP_FLUX', 'SAP_FLUX']]
        good = np.isfinite(t) & np.isfinite(pdc) & (d['QUALITY'] == 0)
        sector = int(hdul[0].header['SECTOR'])
    t, pdc, sap = t[good], pdc[good], sap[good]
    if len(t) < 30:
        return {'status': 'INSUFFICIENT_NATIVE_DATA'}
    order = np.argsort(t);t,pdc,sap=t[order],pdc[order],sap[order]
    pdc = pdc / np.median(pdc)
    duration = reference.get('duration_days') or row['duration']
    result = {'status': 'NATIVE_DIAGNOSTIC', 'sector': sector, 'points': len(t), 'fits_sha256': hashlib.sha256(Path(path).read_bytes()).hexdigest()}
    for label, period, epoch in [('local', row['best_period'], row['transit_time']), ('published', reference['period'], reference['epoch_btjd'])]:
        f = flatten(t, pdc, duration, period, epoch, max(2., 12 * duration))
        phase = phase_distance(t, period, epoch)
        inside = np.abs(phase) < duration / 2
        outside = (np.abs(phase) > duration) & (np.abs(phase) < min(period / 3, 4 * duration))
        depth = (np.median(f[outside]) - np.median(f[inside])) * 1000 if inside.sum() and outside.sum() else None
        noise = level5.robust_sigma(f[outside]) * 1000 if outside.sum() else None
        result[label] = {'signed_folded_depth_ppt': float(depth) if depth is not None else None,
                         'in_transit_points': int(inside.sum()),
                         'white_noise_diagnostic_snr': float(depth / noise * np.sqrt(inside.sum())) if noise and depth is not None else None}
    # The original preparation is reproduced only for this input as a diagnostic.
    import lightkurve as lk
    original = lk.LightCurve(time=t, flux=pdc).remove_outliers(sigma=5).flatten(window_length=401)
    phase = phase_distance(np.asarray(original.time.value), reference['period'], reference['epoch_btjd'])
    f = np.asarray(original.flux.value)
    inside = np.abs(phase) < duration / 2;outside = (np.abs(phase) > duration) & (np.abs(phase) < min(reference['period'] / 3, 4 * duration))
    result['original_401_point_preparation'] = {'signed_folded_depth_ppt': float((np.median(f[outside])-np.median(f[inside]))*1000) if inside.sum() and outside.sum() else None,
                                              'remaining_in_transit_points': int(inside.sum())}
    return result


def run(native_dir, references):
    summary = json.loads((SCRIPTS / 'dashboard/candidates-summary.json').read_text())
    selected = [c for c in summary['candidates'] if c.get('catalogueStatus') == 'CONFIRMED_PLANET']
    csv.field_size_limit(100_000_000)
    with matrix.MATRIX_CSV.open() as handle:
        current = {int(r['tic_id']): r for r in csv.DictReader(handle)}
    l5 = matrix.load_level5_rows()
    rows = []
    with sqlite3.connect(f'file:{matrix.DB_PATH}?mode=ro', uri=True) as db:
        db.row_factory = sqlite3.Row
        for c in selected:
            raw = dict(db.execute('SELECT * FROM candidates_v2 WHERE TIC=?', (c['tic'],)).fetchone())
            candidate = SimpleNamespace(period=raw['best_period'], t0=raw['transit_time'], duration=raw['duration'], depth=raw['depth'])
            t, f = level5.load_lightcurve(Path(raw['lightcurve_dir']))
            stats, events = level5.analyze_single_transits(candidate, t, f)
            oe = level5.analyze_odd_even(candidate, t, f, events)
            segments = []
            for index in level5.infer_segments(t):
                st = t[index];cadence = float(np.median(np.diff(st)[np.diff(st) > 0]))
                ev = [e for e in events if st[0] <= e['expected_time'] <= st[-1]]
                ratio = []
                for parity in [1, 0]:
                    depths = [e['depth_ppt'] for e in ev if e['epoch'] % 2 == parity and e['visible']]
                    ratio.append(float(np.median(depths)) if depths else None)
                segments.append({'start': float(st[0]), 'end': float(st[-1]), 'points': len(st), 'cadence_seconds': cadence * 86400,
                                 'rms_ppt': float(level5.robust_sigma(f[index]) * 1000),
                                 'odd_even_visible_depth_ratio': ratio[0] / ratio[1] if all(v is not None and v > 0 for v in ratio) else None,
                                 'note': 'Visible-event comparison is selection-biased; diagnostic only, not a replacement significance test.'})
            ref = reference_ephemeris(references, c['tic'], [t.min(), t.max()])
            shifts = [abs(float(phase_distance(np.array([e['expected_time']]), ref['period'], ref['epoch_btjd'])[0])) for e in events] if ref else []
            components = {key: int(current[c['tic']][key]) for key in COMPONENTS}
            record = {'tic': c['tic'], 'name': c['cataloguePlanetNames'][0], 'score': c['evidenceScore'],
                      'local_status': c['matrixStatus'], 'components': components,
                      'lightcurve_sha256': hashlib.sha256(Path(raw['lightcurve_dir']).read_bytes()).hexdigest(),
                      'local_period_days': raw['best_period'], 'local_epoch_btjd': raw['transit_time'], 'local_duration_days': raw['duration'],
                      'local_columns': Path(raw['lightcurve_dir']).open().readline().strip(),
                      'level5': l5.get(c['tic']), 'recomputed_odd_even': level5.clean_json(oe),
                      'segments': segments, 'published_reference': ref,
                      'max_ephemeris_offset_days': max(shifts) if shifts else None,
                      'max_offset_in_local_durations': max(shifts) / raw['duration'] if shifts else None,
                      'legacy_scatter_flag': raw['fp_scatter_flag'], 'old_spc_class': raw['spc_class'],
                      'old_notes': raw['notes'], 'matrix_inputs': {key: current[c['tic']][key] for key in ['sap_pdcsap_match','depth_stability','odd_even_result','secondary_eclipse','rotation_risk']}}
            manifest = native_dir / f"TIC_{c['tic']}.json"
            product = json.loads(manifest.read_text()) if manifest.exists() else {'status': 'NOT_AVAILABLE'}
            record['native_product'] = {k: v for k, v in product.items() if k != 'path'}
            if product['status'] == 'SUCCESS' and ref:
                record['native_comparison'] = native_comparison(product['path'], raw, ref)
            rows.append(record)
    return {'targets': len(rows), 'score_at_least_90': sum(r['score'] >= 90 for r in rows),
            'production_scores_changed': False, 'controls': rows,
            'limitations': 'Known-planet, catalogue-informed diagnostic audit; not a blind detection benchmark. Native comparisons use one SPOC product per target. White-noise SNR is not a calibrated significance. No scoring weights or scores are changed by this audit.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--native-dir', type=Path, default=Path('/private/tmp/astro-confirmed-native'))
    parser.add_argument('--references', type=Path, default=SCRIPTS / 'special/audits/confirmed_controls/published_ephemerides.json')
    parser.add_argument('--download-native', action='store_true', help='Download the seven frozen MAST products, not a fresh latest-product search')
    parser.add_argument('--output', type=Path, default=SCRIPTS / 'dashboard/matrix-calibration-audit.json')
    args = parser.parse_args()
    products = json.loads((SCRIPTS / 'special/audits/confirmed_controls/products.json').read_text())
    args.native_dir.mkdir(parents=True, exist_ok=True)
    for product in products:
        manifest = args.native_dir / f"TIC_{product['tic']}.json"
        existing = json.loads(manifest.read_text()) if manifest.exists() else {}
        if existing.get('path') and Path(existing['path']).is_file():
            if existing.get('data_uri') != product['data_uri']:
                raise ValueError('Product manifest differs from the frozen audit')
            continue
        if not args.download_native:
            raise FileNotFoundError('Frozen native product missing; run with --download-native')
        destination = args.native_dir / product['product']
        url = 'https://mast.stsci.edu/api/v0.1/Download/file?' + urllib.parse.urlencode({'uri': product['data_uri']})
        with urllib.request.urlopen(url, timeout=120) as response:
            destination.write_bytes(response.read())
        manifest.write_text(json.dumps({**product, 'path': str(destination)}))
    result = run(args.native_dir, json.loads(args.references.read_text()))
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    csv_path = args.output.with_suffix('.csv')
    with csv_path.open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=['tic', 'name', 'score', 'local_status', *COMPONENTS, 'max_ephemeris_offset_days', 'local_native_depth_ppt', 'published_native_depth_ppt', 'old_preparation_depth_ppt'], lineterminator='\n')
        writer.writeheader()
        for row in result['controls']:
            native = row.get('native_comparison') or {}
            writer.writerow({'tic': row['tic'], 'name': row['name'], 'score': row['score'], 'local_status': row['local_status'],
                             **row['components'], 'max_ephemeris_offset_days': row['max_ephemeris_offset_days'],
                             'local_native_depth_ppt': native.get('local', {}).get('signed_folded_depth_ppt'),
                             'published_native_depth_ppt': native.get('published', {}).get('signed_folded_depth_ppt'),
                             'old_preparation_depth_ppt': native.get('original_401_point_preparation', {}).get('signed_folded_depth_ppt')})
    import matplotlib.pyplot as plt
    fig, (scores, depths) = plt.subplots(1, 2, figsize=(15, 7), gridspec_kw={'width_ratios': [1.1, 1]})
    y = np.arange(len(result['controls']))
    labels = [r['name'] for r in result['controls']]
    scores.barh(y, [r['score'] for r in result['controls']], color='#267f8c')
    scores.axvline(90, ls='--', color='#9a3941', label='Bisherige Schwelle 90')
    scores.set_yticks(y, labels); scores.invert_yaxis(); scores.set_xlim(0, 103)
    scores.set_xlabel('Unveränderter lokaler Matrixwert (keine Wahrscheinlichkeit)')
    scores.set_title('Sieben bestätigte Kontrollplaneten');scores.legend(loc='lower right', fontsize=8)
    for i, row in enumerate(result['controls']):scores.text(row['score'] + 1, i, str(int(row['score'])), va='center')
    for offset, key, label, color in [(-.23, 'local', 'Lokale Ephemeride, transitgeschützt', '#bb7a27'), (0, 'published', 'Katalogephemeride, transitgeschützt', '#267f8c'), (.23, 'original_401_point_preparation', 'Katalogephemeride, 5σ + 401 Punkte', '#9971a7')]:
        values = [(r.get('native_comparison') or {}).get(key, {}).get('signed_folded_depth_ppt', np.nan) for r in result['controls']]
        depths.barh(y + offset, values, height=.22, label=label, color=color)
    depths.set_yticks(y, labels);depths.invert_yaxis();depths.set_xlabel('Diagnostische Transittiefe [ppt]')
    depths.set_title('Je ein originales SPOC-Produkt pro Ziel')
    handles, legend_labels = depths.get_legend_handles_labels()
    fig.legend(handles, legend_labels, fontsize=8, loc='lower center', bbox_to_anchor=(.74, .065))
    fig.text(.5, .015, 'Bekannte Ephemeriden als Referenz · kein blinder Nachweistest · keine neuen Scores und keine Planetenbestätigung', ha='center', fontsize=10)
    fig.tight_layout(rect=(0, .21, 1, 1))
    fig.savefig(args.output.parent / 'lightcurves/matrix_confirmed_controls.png', dpi=150)
    plt.close(fig)
    print(json.dumps([{k: r[k] for k in ['tic', 'name', 'score', 'max_offset_in_local_durations']} for r in result['controls']], indent=2))


if __name__ == '__main__':
    main()
