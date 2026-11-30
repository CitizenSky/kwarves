#!/usr/bin/env python3
"""Review published Gaia NSS masses and cross-check existing TESS and HARPS data.

Catalogue-model masses, timing flags and RV scatter never confirm planets here.
Raw queries, exact identities and frozen input fingerprints are retained.
"""
import argparse
import csv
import hashlib
import json
import math
import shutil
import sqlite3
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from gaia_dr3_astrometry import number
from hz_catalogue_followup import check_harps, save, tap

SCRIPTS = Path(__file__).resolve().parents[1]
ROOT = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS / 'main'))
from merge_candidate_analyses import analysis_sources_fingerprint

JUPITER_SOLAR = 0.000954588
BAD_DR3_ORBITS = {'4698424845771339520', '5765846127180770432'}
MASS_URL = 'https://gaia.aip.de/metadata/gaiadr3/binary_masses/'
NSS_URL = 'https://gea.esac.esa.int/archive/documentation/GDR3/Data_analysis/chap_cu4nss/sec_cu4nss_combined/sec_cu4nss_combined_caveat.html'
LIMITATIONS = ('Gaia-Massen und Grenzen hängen vom veröffentlichten Katalogmodell ab; '
               'kleine Untergrenzen ohne kleine Obergrenze belegen keine Planetenmasse. '
               'SB2 zeigt zwei stellare Spektren; SB1 allein legt die Begleitermasse nicht fest. '
               'TTV-Flags stammen aus vorhandenen TESS-Auswertungen und sind keine unabhängige '
               'Planetenbestätigung. HARPS wird auf Identität, Umfang und Streuung geprüft; '
               'kein neuer Ein- oder Mehrplaneten-Bahnfit, keine kalibrierte Nachweisgrenze. '
               'Keine Daten in diesem HARPS-Katalog schließen Messungen in anderen Archiven nicht aus.')


import sys as _lifecycle_sys
from pathlib import Path as _LifecyclePath
_lifecycle_sys.path.insert(0, str(_LifecyclePath(__file__).resolve().parents[1] / 'main'))
from candidate_lifecycle import active_targets

def mass_assessment(rows, solution_types, source_id):
    if source_id in BAD_DR3_ORBITS:
        return 'KNOWN_DR3_ORBIT_FALSE_POSITIVE', 'Veröffentlichte DR3-NSS-Lösung laut Gaia-Korrekturhinweis ungültig.'
    if any(t in {'SB2', 'SB2C', 'EclipsingSpectroSB2'} or 'SB2' in t for t in solution_types):
        return 'DOUBLE_LINED_STELLAR_BINARY', 'SB2: Spektrallinien beider Sterne; kein Beleg für einen planetaren Gaia-Begleiter.'
    if len(rows) > 1:
        return 'MULTIPLE_MASS_MODELS_REVIEW', 'Mehrere Massenmodelle; Zuordnung und Annahmen manuell prüfen.'
    if rows:
        row = rows[0]
        lo, hi, value = (number(row, key) for key in ['m2_lower', 'm2_upper', 'm2'])
        flux_upper = number(row, 'fluxratio_upper')
        if (row.get('flag') or any(v is not None and v <= 0 for v in [lo, hi, value])
                or (lo is not None and hi is not None and lo > hi)
                or (value is not None and ((lo is not None and value < lo) or (hi is not None and value > hi)))
                or (flux_upper is not None and flux_upper < 0)):
            return 'MASS_MODEL_QUALITY_REVIEW', 'Massenmodell markiert oder Werte nicht plausibel; keine automatische Masseneinordnung.'
        if lo is not None and lo >= .08:
            return 'STELLAR_MASS_SCALE_IN_CATALOGUE_MODEL', 'Die veröffentlichte Massenuntergrenze liegt im stellaren Bereich (≥ 0,08 Sonnenmassen); modellabhängig.'
        if lo is not None and hi is not None and hi < 13 * JUPITER_SOLAR:
            return 'BELOW_13_MJUP_IN_CATALOGUE_MODEL', 'Veröffentlichter Bereich unter 13 Jupitermassen im Katalogmodell; keine Planetenbestätigung.'
        if lo is not None and hi is not None and hi < .08:
            return 'SUBSTELLAR_RANGE_IN_CATALOGUE_MODEL', 'Veröffentlichter Bereich unter 0,08 Sonnenmassen; Art des Begleiters bleibt zu prüfen.'
        return 'MASS_RANGE_DOES_NOT_ISOLATE_PLANET', 'Die Massengrenzen grenzen den Begleiter nicht auf Planetenmasse ein; stellare Begleiter bleiben möglich.'
    if any(t.startswith('Acceleration') for t in solution_types):
        return 'ACCELERATION_WITHOUT_COMPANION_MASS', 'Beschleunigungslösung ohne veröffentlichte Begleitermasse; Art und Bahn bleiben ungeklärt.'
    return 'COMPANION_MASS_NOT_PUBLISHED', 'Kein Eintrag in der geprüften Gaia-Massentabelle; Lösungstyp allein bestimmt die Begleitermasse nicht.'


def normalized_name(value):
    return ''.join(str(value or '').upper().split())


def rv_assessment(source_id, review, measurements, identities):
    count = len(measurements)
    result = {'archive_status': review['status'], 'measurement_count': count,
              'identity_status': 'NO_ARCHIVE_MATCH', 'orbit_fit_performed': False}
    if not count:
        if review['status'] == 'QUERY_UNAVAILABLE':
            result['identity_status'] = 'QUERY_UNAVAILABLE'
        return result
    hits = [row for row in identities.get('rows', []) if row.get('gaia_identifier') == f'Gaia DR3 {source_id}']
    aliases = {normalized_name(alias) for row in hits for alias in [row.get('main_id'), *row.get('ids', '').split('|')]}
    names = {normalized_name(row.get('main_id_simbad')) for row in measurements}
    matched_stars = review.get('matched_stars') or []
    catalogue_names = {normalized_name(row.get('main_id_simbad')) for row in matched_stars}
    valid = (identities.get('status') == 'SUCCESS' and len(hits) == 1 and len(names) == 1
             and names <= aliases and catalogue_names == names and len(matched_stars) == 1)
    result['identity_status'] = 'EXACT_GAIA_SIMBAD_ALIAS_VERIFIED' if valid else 'IDENTITY_REQUIRES_REVIEW'
    result['simbad_main_id'] = hits[0].get('main_id') if len(hits) == 1 else None
    if not valid:
        return result
    # Duplicate reductions of one exposure do not add independent information.
    exposures = {}
    for row in measurements:
        key = row.get('raw_dpid') or row.get('adp_dpid')
        if not key:
            continue
        if key in exposures and exposures[key] != row:
            result['identity_status'] = 'DUPLICATE_REDUCTION_REVIEW'
            return result
        exposures[key] = row
    usable = [row for row in exposures.values() if number(row, 'drs_bjd') is not None and number(row, 'drs_ccf_rvc') is not None]
    times = [number(row, 'drs_bjd') for row in usable]
    velocities = [number(row, 'drs_ccf_rvc') for row in usable]
    result.update(valid_rv_count=len(usable), unique_nights=len({int(t + .5) for t in times}),
                  baseline_days=max(times) - min(times) if times else None,
                  rv_peak_to_peak_kms=max(velocities) - min(velocities) if len(velocities) > 1 else None,
                  masks=sorted({row.get('drs_mask') for row in usable}),
                  pipeline_versions=sorted({row.get('drs_version_number') for row in usable}),
                  instrument_eras=sorted({'pre_2015_fibre_upgrade' if t < 2457160 else 'post_2015_fibre_upgrade' for t in times}),
                  ccf_width_above_30_kms=sum((number(row, 'drs_ccf_fwhm') or 0) > 30 for row in usable))
    return result


def period_comparison(period, solutions):
    result = []
    for solution in solutions:
        other = number(solution, 'period_days')
        if period and period > 0 and other and other > 0:
            ratio = other / period
            alternatives = [(.5, 'HALF'), (1., 'SAME'), (2., 'DOUBLE')]
            factor, label = min(alternatives, key=lambda item: abs(ratio / item[0] - 1))
            result.append({'solution_type': solution['solution_type'], 'gaia_period_days': other,
                           'gaia_to_tess_ratio': ratio,
                           'coarse_period_relation': label if abs(ratio / factor - 1) <= .01 else 'DIFFERENT',
                           'association_established': False})
    return result


def acquire(run, source_run, refresh=False):
    (run / 'catalogues').mkdir(parents=True, exist_ok=True)
    manifest = run / 'targets.json'
    if manifest.exists():
        targets = json.loads(manifest.read_text())
    else:
        all_rows = json.loads((source_run / 'gaia_astrometry_summary.json').read_text())['candidates']
        targets = []
        for row in all_rows:
            if row['gaia_status'] != 'NSS_SOLUTION_REPORTED':
                continue
            path = SCRIPTS / f"dashboard/candidate-details/TIC_{row['tic']}.json"
            detail = json.loads(path.read_text())
            targets.append({'tic': row['tic'], 'source_id': row['dr3_source_id'], 'dashboard': detail,
                            'detail_sha256': hashlib.sha256(path.read_bytes()).hexdigest()})
        save(manifest, targets)
    targets = active_targets(targets)
    if not targets or len({t['tic'] for t in targets}) != len(targets):
        raise ValueError('Empty or duplicate manifest')
    for target in targets:
        folder = run / f"TIC_{target['tic']}"
        folder.mkdir(exist_ok=True)
        source = source_run / folder.name / 'gaia_astrometry_review.json'
        review = json.loads(source.read_text())
        if review['source_id'] != target['source_id']:
            raise ValueError('Frozen Gaia identity changed')
        if not (folder / source.name).exists():
            shutil.copy2(source, folder / source.name)
    rows = []
    for start in range(0, len(targets), 75):
        ids = ','.join(t['source_id'] for t in targets[start:start+75])
        if any(not t['source_id'].isdigit() for t in targets[start:start+75]):
            raise ValueError('Invalid Gaia source identifier')
        rows += tap('https://gaia.aip.de/tap/sync', f'SELECT * FROM gaiadr3.binary_masses WHERE source_id IN ({ids})',
                    run / 'catalogues' / f'binary_masses_{start:03d}.vot', refresh)
    save(run / 'binary_masses_rows.json', rows)
    if refresh or not all((run / f"TIC_{t['tic']}/spectra_review.json").exists() for t in targets):
        check_harps(targets, run, refresh)
    selected = [t for t in targets if json.loads((run / f"TIC_{t['tic']}/spectra_review.json").read_text()).get('measurement_count')]
    identity_file = run / 'simbad_harps_identities.json'
    if refresh or not identity_file.exists() or json.loads(identity_file.read_text())['status'] != 'SUCCESS':
        ids = ','.join("'Gaia DR3 " + t['source_id'] + "'" for t in selected)
        query = ('SELECT ident.id AS gaia_identifier,basic.main_id,ids.ids FROM ident JOIN basic ON ident.oidref=basic.oid '
                 'JOIN ids ON basic.oid=ids.oidref WHERE ident.id IN (' + ids + ')')
        errors = []
        for endpoint in ['https://simbad.cds.unistra.fr/simbad/sim-tap/sync', 'https://simbad.cfa.harvard.edu/simbad/sim-tap/sync', 'https://simbad.idia.ac.za/simbad/sim-tap/sync']:
            try:
                data = tap(endpoint, query, run / 'catalogues/simbad_harps_identities.vot', refresh) if selected else []
                save(identity_file, {'status': 'SUCCESS', 'endpoint': endpoint, 'rows': data, 'prior_errors': errors})
                break
            except Exception as error:
                errors.append({'endpoint': endpoint, 'error': str(error)})
        else:
            save(identity_file, {'status': 'QUERY_UNAVAILABLE', 'rows': [], 'errors': errors})
    return targets, rows


def finalize(run, targets, mass_rows):
    stamp = hashlib.sha256((run / 'targets.json').read_bytes()).hexdigest()
    fingerprint_file = run / 'manifest_fingerprint.json'
    if fingerprint_file.exists() and json.loads(fingerprint_file.read_text())['sha256'] != stamp:
        raise ValueError('Frozen manifest changed')
    save(fingerprint_file, {'sha256': stamp, 'targets': len(targets)})
    (run / 'complete.json').unlink(missing_ok=True)
    inputs = run / 'candidate_inputs.json'
    if not inputs.exists():
        with sqlite3.connect(f'file:{ROOT}/database/planet_hunter.db?mode=ro', uri=True) as db:
            db.row_factory = sqlite3.Row
            selected = {t['tic'] for t in targets}
            values = [dict(row) for row in db.execute('SELECT id,TIC,gaia_id,best_period,transit_time,duration,depth FROM candidates_v2') if row['TIC'] in selected]
        if len(values) != len(targets):
            raise ValueError('Database identity mismatch')
        save(inputs, values)
    db_rows = {row['TIC']: row for row in json.loads(inputs.read_text())}
    identities = json.loads((run / 'simbad_harps_identities.json').read_text())
    comparisons = []
    for target in targets:
        tic, sid, detail = target['tic'], target['source_id'], target['dashboard']
        candidate = db_rows[tic]
        if not math.isclose(candidate['best_period'], detail['period'], rel_tol=1e-5, abs_tol=.000051):
            raise ValueError('TESS period changed between frozen inputs')
        source = detail['analysisIntegration']['sources']['gaia_dr3']
        if source['status'] != 'CURRENT' or source['metrics']['source_id'] != sid:
            raise ValueError('Gaia identity not current')
        folder = run / f'TIC_{tic}'
        rows = [r for r in mass_rows if r['source_id'] == sid]
        solutions = source['metrics']['nss_solutions']
        category, interpretation = mass_assessment(rows, [s['solution_type'] for s in solutions], sid)
        archive = json.loads((folder / 'spectra_review.json').read_text())
        raw = json.loads((folder / 'harps_measurements.json').read_text()) if (folder / 'harps_measurements.json').exists() else []
        rv = rv_assessment(sid, archive, raw, identities)
        ttv = detail['ttvStatus']
        has_ttv = ttv in {'POSSIBLE_TTV', 'STRONG_TTV', 'IRREGULAR_TTV'}
        priority = ('LOW_MASS_MODEL_REVIEW' if category in {'BELOW_13_MJUP_IN_CATALOGUE_MODEL', 'SUBSTELLAR_RANGE_IN_CATALOGUE_MODEL'}
                    else 'MODEL_QUALITY_REVIEW' if category in {'MASS_MODEL_QUALITY_REVIEW', 'MULTIPLE_MASS_MODELS_REVIEW'}
                    else 'BINARY_CONTEXT' if category in {'DOUBLE_LINED_STELLAR_BINARY', 'STELLAR_MASS_SCALE_IN_CATALOGUE_MODEL', 'KNOWN_DR3_ORBIT_FALSE_POSITIVE'}
                    else 'TESS_TIMING_REVIEW' if has_ttv and detail['matrixStatus'] not in {'FP', 'IGNORE'}
                    else 'RV_QUALITY_REVIEW' if rv.get('valid_rv_count', 0) > 1
                    else 'ADDITIONAL_DATA_REQUIRED')
        metrics = {'status': category, 'interpretation_de': interpretation, 'mass_models': rows,
                   'mass_table_query_status': 'SUCCESS', 'mass_values_unit': 'solar_mass',
                   'tess_period_days': candidate['best_period'], 'ttv_status': ttv,
                   'ttv_oc_metrics': detail.get('ttvOcMetrics'), 'transit_evidence_status': detail['transitEvidenceStatus'],
                   'matrix_status_at_review': detail['matrixStatus'], 'period_comparisons': period_comparison(candidate['best_period'], solutions),
                   'rv': rv, 'priority': priority, 'new_planet_confirmed': False,
                   'multiple_planets_established': False, 'limitations_de': LIMITATIONS,
                   'sources': [MASS_URL, NSS_URL, 'https://www.eso.org/qi/catalog/show/416'],
                   'next_step_de': ('Doppelstern-/Massenmodell und mögliche Signalmischung prüfen; weitere Planeten sind dadurch nicht ausgeschlossen.'
                                    if priority == 'BINARY_CONTEXT' else 'Quellenzuordnung, einzelne TESS-Transitzeiten und zusätzliche RV-Messungen vor einem gemeinsamen Bahnmodell prüfen.')}
        report = {'TIC': tic, 'candidate_id': candidate['id'], 'source_id': sid, 'input_gaia_id': candidate['gaia_id'],
                  'period': candidate['best_period'], 'epoch': candidate['transit_time'],
                  'duration': candidate['duration'], 'depth': candidate['depth'],
                  'parent_sources_fingerprint': analysis_sources_fingerprint(detail['analysisIntegration']['sources']),
                  'summary': metrics}
        save(folder / 'companion_review.json', report)
        row = {'tic': tic, 'source_id': sid, 'category': category, 'priority': priority,
               'mass_model_count': len(rows), 'combination_method': rows[0]['combination_method'] if len(rows) == 1 else None,
               'm2_solar': number(rows[0], 'm2') if len(rows) == 1 else None,
               'm2_lower_solar': number(rows[0], 'm2_lower') if len(rows) == 1 else None,
               'm2_upper_solar': number(rows[0], 'm2_upper') if len(rows) == 1 else None,
               'tess_period_days': candidate['best_period'], 'ttv_status': ttv, 'matrix_status': detail['matrixStatus'],
               'transit_evidence_status': detail['transitEvidenceStatus'], 'harps_measurements': rv['measurement_count'],
               'harps_identity_status': rv['identity_status'], 'harps_baseline_days': rv.get('baseline_days'),
               'harps_peak_to_peak_kms': rv.get('rv_peak_to_peak_kms'), 'multiple_planets_established': False,
               'interpretation_de': interpretation}
        comparisons.append(row)
    with (run / 'companion_summary.csv').open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(comparisons[0]), lineterminator='\n')
        writer.writeheader(); writer.writerows(comparisons)
    summary = {'targets': len(comparisons), 'completed_at_utc': datetime.now(timezone.utc).isoformat(),
               'manifest_sha256': stamp, 'categories': dict(Counter(row['category'] for row in comparisons)),
               'priorities': dict(Counter(row['priority'] for row in comparisons)),
               'mass_models_available': sum(bool(row['mass_model_count']) for row in comparisons),
               'ttv_flagged': sum(row['ttv_status'] in {'POSSIBLE_TTV', 'STRONG_TTV', 'IRREGULAR_TTV'} for row in comparisons),
               'harps_matched_targets': sum(bool(row['harps_measurements']) for row in comparisons),
               'harps_measurements': sum(row['harps_measurements'] for row in comparisons),
               'multiple_planets_established': 0, 'limitations_de': LIMITATIONS,
               'catalogue_files_sha256': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((run / 'catalogues').glob('*.vot'))},
               'candidates': comparisons}
    save(run / 'companion_summary.json', summary)
    save(run / 'complete.json', {'targets': len(targets), 'manifest_sha256': stamp})
    return summary


def make_rv_plot(run, summary):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import numpy as np
    selected = [row for row in summary['candidates'] if row['harps_identity_status'] == 'EXACT_GAIA_SIMBAD_ALIAS_VERIFIED']
    rows = max(1, math.ceil((len(selected) + 1) / 2))
    fig, axes = plt.subplots(rows, 2, figsize=(12, 3.6 * rows), squeeze=False)
    for ax, row in zip(axes.flat, selected):
        raw = json.loads((run / f"TIC_{row['tic']}/harps_measurements.json").read_text())
        raw = [r for r in raw if number(r, 'drs_bjd') is not None and number(r, 'drs_ccf_rvc') is not None]
        center = np.median([number(r, 'drs_ccf_rvc') for r in raw])
        for quality, marker, color, label in [(False, 'o', '#007c91', 'Katalog-RV'), (True, 'x', '#b63e35', 'Breites CCF-Profil (>30 km/s)')]:
            subset = [r for r in raw if ((number(r, 'drs_ccf_fwhm') or 0) > 30) == quality]
            if not subset:
                continue
            ax.errorbar([number(r, 'drs_bjd') - 2450000 for r in subset],
                        [number(r, 'drs_ccf_rvc') - center for r in subset],
                        yerr=[max(0, number(r, 'drs_ccf_noise') or 0) for r in subset],
                        fmt=marker, color=color, capsize=2, markersize=5, label=label)
        ax.set_title(f"TIC {row['tic']} · {len(raw)} Aufnahmen", fontsize=11)
        ax.set_xlabel('BJD − 2 450 000 [Tage]')
        ax.set_ylabel('RV − Median [km/s]')
        ax.grid(alpha=.2)
        if any((number(r, 'drs_ccf_fwhm') or 0) > 30 for r in raw):
            ax.legend(fontsize=8)
    for ax in list(axes.flat)[len(selected):]:
        ax.axis('off')
    list(axes.flat)[-1].text(.02, .92, 'HARPS-Katalog 2003–2023 (ESO)\n\nGaia/SIMBAD-Identitäten abgeglichen.\nDriftkorrigierte Katalog-RV; Fehlerbalken: CCF noise.\nNur zur Daten- und Qualitätsprüfung.\n\nKein Bahnfit, keine Planetenbestätigung.\nEine einzelne Aufnahme misst keine RV-Streuung.\nBreite CCF-Profile erfordern Spektrenprüfung.', va='top', fontsize=11, linespacing=1.5)
    fig.suptitle('Gaia-Begleiter: verfügbare HARPS-Messreihen', fontsize=16)
    fig.tight_layout(rect=(0, 0, 1, .96))
    path = run / 'gaia_companion_harps_review.png'
    fig.savefig(path, dpi=160)
    plt.close(fig)
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-run', type=Path, required=True)
    parser.add_argument('--run-dir', type=Path, required=True)
    parser.add_argument('--refresh', action='store_true')
    parser.add_argument('--publish-summary', action='store_true')
    args = parser.parse_args()
    targets, rows = acquire(args.run_dir, args.source_run, args.refresh)
    summary = finalize(args.run_dir, targets, rows)
    if args.publish_summary:
        plot = make_rv_plot(args.run_dir, summary)
        shutil.copy2(plot, SCRIPTS / 'dashboard/lightcurves' / plot.name)
        for source, dest in [('companion_summary.csv', 'gaia-companion-summary.csv'), ('companion_summary.json', 'gaia-companion-run.json')]:
            shutil.copy2(args.run_dir / source, SCRIPTS / 'dashboard' / dest)
    print(json.dumps({k: v for k, v in summary.items() if k not in {'candidates', 'catalogue_files_sha256'}}, indent=2))


if __name__ == '__main__':
    main()
