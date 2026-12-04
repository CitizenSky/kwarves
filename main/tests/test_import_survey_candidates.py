"""Survey signals into the candidate matrix: selection, dry run, schema check, idempotent import."""
from pathlib import Path
import csv, io, json, sqlite3, sys, tempfile, unittest
from contextlib import redirect_stdout
from unittest import mock

MAIN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MAIN))
import import_survey_candidates as M  # noqa: E402
import manual_verdicts  # noqa: E402
import run_project_reassessment as R  # noqa: E402

STAR = {'teff': 4500, 'rstar': 0.7, 'mstar': 0.72, 'logg': 4.6, 'distanceLy': 80.0, 'ra': 10.0, 'dec': -5.0,
        'tmag': 9.1, 'parallaxMas': 40.8}


def detection(tic, period=5.0, status='CANDIDATE', single=False):
    signals = [] if single else [{'status': status, 'period': period, 'epoch': 1500.2, 'duration': 0.09, 'depth': 4e-4,
                                  'snr': 12.5, 'coveredEvents': 6, 'detectedEvents': 5, 'planetRadiusEarth': 1.5, 'flags': []}]
    return {'tic': tic, 'version': '1.2.0', 'sectors': [1, 2], 'flags': [], 'signals': signals,
            'singleTransit': {'status': 'SINGLE_TRANSIT'} if single else None,
            'star': {**STAR, 'tic': tic, 'gaiaDr3': 1000 + tic}}


def checked(planets=()):
    return {'knownPlanets': list(planets), 'tois': [], 'eclipsingBinaries': []}


class ImportSurveyCandidates(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.db, self.manifest, self.gaia = root / 'planet_hunter.db', root / 'manifest.csv', root / 'gaia.csv'
        with sqlite3.connect(self.db) as conn:
            conn.execute('''CREATE TABLE candidates_v2 (id INTEGER PRIMARY KEY, TIC INTEGER NOT NULL, gaia_id TEXT,
                best_period REAL, transit_time REAL, duration REAL, depth REAL, transit_snr REAL, teff REAL,
                stellar_radius REAL, distance_ly REAL, hz_class TEXT, hz_status TEXT, status TEXT NOT NULL,
                spc_class TEXT, notes TEXT, is_fp INTEGER DEFAULT 0, revisit_priority REAL)''')
            conn.execute("INSERT INTO candidates_v2 (TIC, best_period, status) VALUES (9, 3.0, 'RECHECK')")
        with self.manifest.open('w', newline='') as h:
            csv.writer(h).writerows([['TIC', 'gaia_id', 'distance_ly', 'markierung'], ['9', '1009', '50', 'YELLOW']])
        self.gaia.write_text('source_id,ra_deg,dec_deg,parallax_mas,pmra_masyr,pmdec_masyr\n')
        detections = [detection(1), detection(2), detection(3), detection(4, single=True), detection(9), detection(5),
                      detection(6)]
        context = {'catalogs': {'stars': {'1': checked(), '2': checked([{'name': 'X b', 'periodDays': 13.0}]),
                                          '3': checked([{'name': 'Y b', 'periodDays': 5.0}]), '6': checked()}}}
        (root / 'det.json').write_text(json.dumps({'detections': detections}))
        (root / 'ctx.json').write_text(json.dumps(context))
        self.args = ['--db', str(self.db), '--manifest', str(self.manifest), '--gaia-cache', str(self.gaia),
                     '--detections', str(root / 'det.json'), '--context', str(root / 'ctx.json'),
                     '--backups', str(root / 'backups'), '--skip-download']
        self.verdict = mock.patch.object(manual_verdicts, 'find', lambda tic, period: {'verdict': 'FALSE_POSITIVE'} if tic == 6 else None)
        self.verdict.start()

    def tearDown(self):
        self.verdict.stop()
        self.tmp.cleanup()

    def run_import(self, *extra):
        with redirect_stdout(io.StringIO()) as out:
            code = M.main([*self.args, *extra])
        return code, out.getvalue()

    def tics(self):
        with sqlite3.connect(self.db) as conn:
            return sorted(r[0] for r in conn.execute('SELECT TIC FROM candidates_v2'))

    def test_dry_run_writes_nothing(self):
        code, out = self.run_import()
        self.assertEqual(code, 0)
        self.assertIn('2 survey signals to take over', out)        # 1 new, 2 new period at a known system
        self.assertIn('dry run', out)
        self.assertEqual(self.tics(), [9])

    def test_only_new_signals_are_taken_over_once(self):
        self.run_import('--apply')
        self.assertEqual(self.tics(), [1, 2, 9])
        with sqlite3.connect(self.db) as conn:
            conn.row_factory = sqlite3.Row
            row = dict(conn.execute('SELECT * FROM candidates_v2 WHERE TIC=1').fetchone())
        self.assertEqual((row['status'], row['spc_class'], row['best_period'], row['gaia_id']), ('RECHECK', 'SURVEY_IMPORT', 5.0, '1001'))
        self.assertIn('SURVEY_IMPORT', row['notes'])
        self.assertEqual(row['hz_class'], row['hz_status'])
        manifest = list(csv.DictReader(self.manifest.open()))
        self.assertEqual([r['TIC'] for r in manifest], ['9', '1', '2'])
        self.assertEqual(manifest[1]['distance_ly'], '80.0')
        self.assertEqual(manifest[1]['markierung'], '')
        gaia = list(csv.DictReader(self.gaia.open()))
        self.assertEqual([r['source_id'] for r in gaia], ['1001', '1002'])
        self.assertTrue(list((Path(self.tmp.name) / 'backups').glob('before-survey-import-*/planet_hunter.db')))
        code, out = self.run_import('--apply')                      # second run: nothing new
        self.assertIn('0 survey signals to take over', out)
        self.assertEqual(self.tics(), [1, 2, 9])
        self.assertEqual(len(list(csv.DictReader(self.manifest.open()))), 3)

    def test_skip_reasons(self):
        detections = json.loads(Path(self.args[self.args.index('--detections') + 1]).read_text())['detections']
        context = json.loads(Path(self.args[self.args.index('--context') + 1]).read_text())
        chosen, skipped = M.select(detections, context, {9})
        reasons = {s['tic']: s['reason'] for s in skipped}
        self.assertEqual([c['tic'] for c in chosen], [1, 2])
        self.assertEqual(reasons, {3: 'CATALOGUE_KNOWN_PLANET', 4: 'SINGLE_TRANSIT_ONLY', 9: 'ALREADY_IN_MATRIX',
                                   5: 'CATALOGUE_NOT_CHECKED', 6: 'MANUAL_VERDICT'})

    def test_a_required_column_the_survey_cannot_fill_stops_before_writing(self):
        with sqlite3.connect(self.db) as conn:
            conn.execute('ALTER TABLE candidates_v2 RENAME TO old')
            conn.execute('CREATE TABLE candidates_v2 (id INTEGER PRIMARY KEY, TIC INTEGER NOT NULL, status TEXT, level0_folder TEXT NOT NULL)')
        with self.assertRaises(RuntimeError) as error:
            self.run_import('--apply')
        self.assertIn('level0_folder', str(error.exception))
        self.assertFalse((Path(self.tmp.name) / 'backups').exists())
        self.assertEqual(len(list(csv.DictReader(self.manifest.open()))), 1)


class ReassessmentInventory(unittest.TestCase):
    def test_spoc_and_tess_spoc_names(self):
        self.assertEqual(R.product_tic('tess2018319095959-s0006-0000000029629659-0126-s_lc.fits'), 29629659)
        self.assertEqual(R.product_tic('hlsp_tess-spoc_tess_phot_0000000029629659-s0033_tess_v1_lc.fits'), 29629659)
        self.assertIsNone(R.product_tic('notes.fits'))

    def test_targets_come_from_the_matrix(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / 'p.db'
            with sqlite3.connect(db) as conn:
                conn.execute('CREATE TABLE candidates_v2 (TIC INTEGER, best_period REAL)')
                conn.executemany('INSERT INTO candidates_v2 VALUES (?, ?)', [(1, 5.0), (2, 7.0)])
            self.assertEqual(R.matrix_targets(db), {1, 2})


if __name__ == '__main__':
    unittest.main()
