"""K-dwarf survey: target selection, light-curve inventory, periodic search and resumable state."""
from pathlib import Path
import io, json, sys, tempfile, unittest
from contextlib import redirect_stdout
from unittest import mock

import numpy as np

SURVEY = Path(__file__).resolve().parents[2] / 'survey'
sys.path.insert(0, str(SURVEY))
import config as C  # noqa: E402
import inventory as I  # noqa: E402
import run_survey as R  # noqa: E402
import search as S  # noqa: E402
import targets as T  # noqa: E402

RNG = np.random.default_rng(11)


def sector(start, sector_no, noise=4e-4, transits=()):
    time = np.arange(start, start + 26.0, 120 / 86400)
    time = time[(time < start + 12.5) | (time > start + 13.5)]          # orbit gap
    flux = 1 + RNG.normal(0, noise, len(time))
    for period, epoch, duration, depth in transits:
        phase = (time - epoch + period / 2) % period - period / 2
        flux[np.abs(phase) < duration / 2] -= depth
    return {'time': time, 'flux': flux, 'sap': flux.copy(), 'sector': sector_no, 'product': f's{sector_no}',
            'provider': 'SPOC', 'cadence_seconds': 120.0, 'crowdsap': 0.99, 'tessmag': 10.0}


class TargetSelection(unittest.TestCase):
    ROW = {'ID': '123', 'ra': 10.0, 'dec': -20.0, 'plx': 10.0, 'Tmag': 10.0, 'Teff': 4500, 'logg': 4.6,
           'rad': 0.7, 'mass': 0.75, 'rho': 2.1, 'contratio': 0.01, 'GAIA': '42', 'disposition': None}

    def test_k_dwarf_within_500_ly_is_kept(self):
        target = T.to_target(self.ROW)
        self.assertEqual(target['tic'], 123)
        self.assertAlmostEqual(target['distanceLy'], 326.16, places=1)

    def test_out_of_selection_rows_are_rejected(self):
        for change in ({'Teff': 5400}, {'Teff': 3800}, {'logg': 3.9}, {'plx': 6.0}, {'Tmag': 13.8},
                       {'disposition': 'DUPLICATE'}, {'plx': None}):
            self.assertIsNone(T.to_target({**self.ROW, **change}), change)

    def test_parallax_limit_is_500_ly(self):
        self.assertAlmostEqual(1000 / C.MIN_PARALLAX_MAS * C.LY_PER_PC, 500.0, places=6)


class Inventory(unittest.TestCase):
    def test_best_product_per_sector(self):
        rows = [{'provenance_name': 'QLP', 'sequence_number': 5, 'obsid': 1, 't_exptime': 1800, 'obs_id': 'a'},
                {'provenance_name': 'SPOC', 'sequence_number': 5, 'obsid': 2, 't_exptime': 20, 'obs_id': 'b'},
                {'provenance_name': 'SPOC', 'sequence_number': 5, 'obsid': 3, 't_exptime': 120, 'obs_id': 'c'},
                {'provenance_name': 'TESS-SPOC', 'sequence_number': 6, 'obsid': 4, 't_exptime': 600, 'obs_id': 'd'},
                {'provenance_name': 'QLP', 'sequence_number': 6, 'obsid': 5, 't_exptime': 600, 'obs_id': 'e'}]
        best = I.best_per_sector(rows)
        self.assertEqual([(b['sector'], b['obsid']) for b in best], [(5, '3'), (6, '4')])

    def test_multi_sector_reports_are_not_light_curves(self):
        rows = [{'provenance_name': 'SPOC', 'sequence_number': 16, 'obsid': 9, 't_exptime': 120,
                 'obs_id': 'tess2019199201929-s0014-s0016-0000000028230919'}]
        self.assertEqual(I.best_per_sector(rows), [])

    def test_failed_batch_stays_pending(self):
        with tempfile.TemporaryDirectory() as folder:
            conn = R.connect(Path(folder) / 'state.db')
            conn.executemany('INSERT INTO targets (tic, priority, distance_ly, star) VALUES (?,?,?,?)',
                             [(1, 1, 10.0, '{}'), (2, 2, 20.0, '{}')])
            args = mock.Mock(max_distance=None, limit=None, refresh=False)
            with mock.patch.object(I, 'inventory_batch', side_effect=RuntimeError('MAST down')):
                R.cmd_inventory(conn, args)
            self.assertEqual({r[0] for r in conn.execute('SELECT state FROM targets')}, {'PENDING'})
            with mock.patch.object(I, 'inventory_batch', return_value={1: [{'sector': 3}], 2: []}):
                R.cmd_inventory(conn, args)
            states = dict(conn.execute('SELECT tic, state FROM targets'))
            self.assertEqual(states, {1: 'INVENTORIED', 2: 'NO_DATA'})


    def test_inventory_stops_at_the_time_budget(self):
        with tempfile.TemporaryDirectory() as folder:
            conn = R.connect(Path(folder) / 'state.db')
            conn.executemany('INSERT INTO targets (tic, priority, distance_ly, star) VALUES (?,?,?,?)',
                             [(t, t, 10.0, '{}') for t in range(1, 2 * R.C.INVENTORY_BATCH + 1)])
            args = mock.Mock(max_distance=None, limit=None, refresh=False, minutes=0.0)
            clock = iter([0.0, 0.0, 1.0, 1.0])   # start, first batch in budget, second one after it
            with mock.patch.object(R.time, 'monotonic', side_effect=lambda: next(clock)), \
                    mock.patch.object(I, 'inventory_batch', side_effect=lambda b: {t: [] for t in b}) as batch, \
                    redirect_stdout(io.StringIO()):
                R.cmd_inventory(conn, args)
            self.assertEqual(batch.call_count, 1)
            states = [r[0] for r in conn.execute('SELECT state FROM targets ORDER BY tic')]
            self.assertEqual(states.count('NO_DATA'), R.C.INVENTORY_BATCH)
            self.assertEqual(states.count('PENDING'), R.C.INVENTORY_BATCH)


class RefreshAndNetwork(unittest.TestCase):
    def test_refresh_requeues_only_stars_with_new_sectors(self):
        with tempfile.TemporaryDirectory() as folder:
            conn = R.connect(Path(folder) / 'state.db')
            old = json.dumps([{'sector': 1}])
            conn.executemany("INSERT INTO targets (tic, priority, distance_ly, star, state, observations) VALUES (?,?,?,?,?,?)",
                             [(1, 1, 10.0, '{}', 'DONE', old), (2, 2, 20.0, '{}', 'DONE', old), (3, 3, 30.0, '{}', 'NO_DATA', '[]')])
            args = mock.Mock(max_distance=None, limit=None, refresh=True)
            found = {1: [{'sector': 1}], 2: [{'sector': 1}, {'sector': 70}], 3: [{'sector': 70}]}
            with mock.patch.object(I, 'inventory_batch', return_value=found):
                R.cmd_inventory(conn, args)
            states = dict(conn.execute('SELECT tic, state FROM targets'))
            self.assertEqual(states, {1: 'DONE', 2: 'INVENTORIED', 3: 'INVENTORIED'})

    def test_stars_with_existing_matrix_candidates_are_skipped(self):
        with tempfile.TemporaryDirectory() as folder:
            conn = R.connect(Path(folder) / 'state.db')
            known = Path(folder) / 'summary.json'
            known.write_text(json.dumps({'candidates': [{'tic': 1}, {'tic': 2}, {'tic': 4}]}))
            conn.executemany("INSERT INTO targets (tic, priority, distance_ly, star, state) VALUES (?,?,?,?,?)",
                             [(1, 1, 10.0, '{}', 'PENDING'), (2, 2, 20.0, '{}', 'DONE'), (3, 3, 30.0, '{}', 'INVENTORIED'),
                              (4, 4, 40.0, '{}', 'INVENTORIED')])
            self.assertEqual(R.mark_known(conn, path=known), 2)
            self.assertEqual(dict(conn.execute('SELECT tic, state FROM targets')),
                             {1: 'KNOWN', 2: 'DONE', 3: 'INVENTORIED', 4: 'KNOWN'})  # finished results are kept
            self.assertEqual(R.mark_known(conn, include_known=True, path=known), -2)
            self.assertEqual(dict(conn.execute("SELECT tic, state FROM targets WHERE tic IN (1, 4)")), {1: 'PENDING', 4: 'PENDING'})

    def test_time_budget_leaves_queued_stars_for_the_next_run(self):
        from concurrent.futures import ThreadPoolExecutor
        from types import SimpleNamespace
        import time as clock
        def star(tic, *_):
            clock.sleep(0.05)
            return {'status': 'NO_SIGNAL'}
        with tempfile.TemporaryDirectory() as folder:
            conn = R.connect(Path(folder) / 'state.db')
            conn.executemany("INSERT INTO targets (tic, priority, distance_ly, star, observations, state) VALUES (?,?,?,?,?,?)",
                             [(tic, tic, float(tic), '{}', '[]', 'INVENTORIED') for tic in range(1, 9)])
            args = SimpleNamespace(redo=False, max_distance=None, limit=None, workers=1, cache=Path(folder), minutes=1e-6)
            with mock.patch.object(R, 'ProcessPoolExecutor', ThreadPoolExecutor), \
                    mock.patch.object(R, 'process_star', star), mock.patch.object(R, 'mark_known', lambda conn: 0):
                R.cmd_search(conn, args)
            states = dict(conn.execute('SELECT state, COUNT(*) FROM targets GROUP BY state').fetchall())
            self.assertGreaterEqual(states.get('DONE', 0), 1)
            self.assertGreaterEqual(states.get('INVENTORIED', 0), 5)       # queued stars stay queued
            self.assertNotIn('ERROR', states)                              # a cancelled star is no failure

    def test_a_stuck_star_does_not_hold_the_run_after_the_budget(self):
        from concurrent.futures import ThreadPoolExecutor
        from types import SimpleNamespace
        import time as clock
        def star(tic, *_):
            clock.sleep(3 if tic == 1 else 0.01)
            return {'status': 'NO_SIGNAL'}
        with tempfile.TemporaryDirectory() as folder:
            conn = R.connect(Path(folder) / 'state.db')
            conn.executemany("INSERT INTO targets (tic, priority, distance_ly, star, observations, state) VALUES (?,?,?,?,?,?)",
                             [(tic, tic, float(tic), '{}', '[]', 'INVENTORIED') for tic in range(1, 4)])
            args = SimpleNamespace(redo=False, max_distance=None, limit=None, workers=2, cache=Path(folder), minutes=1e-6)
            begin = clock.time()
            with mock.patch.object(R, 'ProcessPoolExecutor', ThreadPoolExecutor), mock.patch.object(R.C, 'STRAGGLER_MINUTES', 0), \
                    mock.patch.object(R, 'process_star', star), mock.patch.object(R, 'mark_known', lambda conn: 0):
                R.cmd_search(conn, args)
            self.assertLess(clock.time() - begin, 2.5)                     # did not wait for the stuck star
            state = conn.execute('SELECT state FROM targets WHERE tic=1').fetchone()[0]
            self.assertEqual(state, 'INVENTORIED')                         # stays queued, not an error

    def test_network_errors_are_recognised(self):
        import urllib.error
        self.assertTrue(I._network(urllib.error.URLError('down')))
        self.assertTrue(I._network(urllib.error.HTTPError('u', 503, 'busy', {}, None)))
        self.assertTrue(I._network(TimeoutError()))
        self.assertFalse(I._network(urllib.error.HTTPError('u', 404, 'missing', {}, None)))
        self.assertFalse(I._network(ValueError('bad file')))

    def test_download_failure_from_network_raises_network_error(self):
        import urllib.error
        with tempfile.TemporaryDirectory() as folder, \
                mock.patch('urllib.request.urlopen', side_effect=urllib.error.URLError('down')):
            with self.assertRaises(I.NetworkError):
                I.download({'filename': 'x_lc.fits', 'uri': 'mast:x'}, folder)
            self.assertFalse(list(Path(folder).iterdir()))   # no partial file left
        with tempfile.TemporaryDirectory() as folder, mock.patch('urllib.request.urlopen', side_effect=TimeoutError('stalled')):
            with self.assertRaises(I.NetworkError):          # a stalled download times out as a network error
                I.download({'filename': 'x_lc.fits', 'uri': 'mast:x'}, folder)


class LightCurves(unittest.TestCase):
    def _fits(self, folder, name, flux):
        from astropy.io import fits
        time = np.arange(1000.0, 1027.0, 600 / 86400)
        cols = [fits.Column(name='TIME', format='D', array=time),
                fits.Column(name='SYS_RM_FLUX', format='D', array=np.full(len(time), flux)),
                fits.Column(name='SAP_FLUX', format='D', array=np.full(len(time), flux)),
                fits.Column(name='QUALITY', format='J', array=np.zeros(len(time), int))]
        flux_arr = flux * (1 + np.random.default_rng(2).normal(0, 1e-4, len(time)))
        flux_arr[100:110] = flux * 0.99          # 1 % dip as observed (diluted)
        cols[1] = fits.Column(name='SYS_RM_FLUX', format='D', array=flux_arr)
        hdu0 = fits.PrimaryHDU(); hdu0.header['TICID'] = 7; hdu0.header['SECTOR'] = 40
        path = Path(folder) / name
        fits.HDUList([hdu0, fits.BinTableHDU.from_columns(cols)]).writeto(path)
        return path

    def test_qlp_depth_is_corrected_for_neighbour_light(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self._fits(folder, 'hlsp_qlp_tess_ffi_s0040-0000000000000007_tess_v01_llc.fits', 1000.0)
            plain = S.load_product(path, 7)
            corrected = S.load_product(path, 7, contratio=0.5)
            self.assertFalse(plain['dilutionCorrected'])
            self.assertTrue(corrected['dilutionCorrected'])
            dip = lambda p: 1 - float(np.median(p['flux'][100:110]))
            self.assertAlmostEqual(dip(plain), 0.01, places=3)
            self.assertAlmostEqual(dip(corrected), 0.015, places=3)   # 1 % * (1 + 0.5)

    def test_long_transit_keeps_its_depth_in_the_long_trend_window(self):
        product = sector(1000.0, 1, noise=3e-4)
        center, duration, depth = 1006.0, 0.42, 4e-4
        product['flux'][np.abs(product['time'] - center) < duration / 2] -= depth
        short = S.flatten([product])[0]
        long = S.flatten([product], C.LONG_TREND_DAYS)[0]
        measure = lambda p: S.P.event(p['time'], p['flux'], center, duration)['depth'] / depth
        self.assertLess(measure(short), 0.8)
        self.assertGreater(measure(long), 0.85)


class PeriodicSearch(unittest.TestCase):
    STAR = {'tic': 1, 'teff': 4600, 'rstar': 0.72, 'mstar': 0.75}

    def test_period_grid_keeps_phase_resolution(self):
        t = np.array([0.0, 730.0])
        grid = S.period_grid(t, np.array(C.DURATIONS))
        step = np.diff(grid) / grid[:-1]
        width = np.maximum(0.5 * S.expected_duration(grid[:-1]), C.DURATIONS[0] * 0.75)
        # accumulated phase error over the baseline stays below duration / oversample
        self.assertTrue(np.all(step * 730.0 <= width / C.OVERSAMPLE * 1.0001))
        self.assertLess(len(grid), C.MAX_FREQUENCIES)

    def test_injected_planet_is_found(self):
        planet = (3.4567, 1003.2, 0.09, 1.5e-3)
        products = [sector(1000.0, 1, transits=[planet]), sector(1027.0, 2, transits=[planet])]
        signals, _ = S.bls_signals(S.flatten(products))
        self.assertTrue(signals)
        self.assertAlmostEqual(signals[0]['period'], planet[0], delta=0.005)

    def test_single_deep_event_does_not_mask_a_periodic_planet(self):
        planet = (5.1, 1002.0, 0.1, 1.2e-3)
        eclipse = (1e6, 1019.0, 0.2, 1.2e-2)          # one deep isolated event
        products = [sector(1000.0, 1, transits=[planet, eclipse]), sector(1027.0, 2, transits=[planet])]
        signals, info = S.bls_signals(S.flatten(products))
        self.assertTrue(info['maskedSingleEvents'])
        self.assertAlmostEqual(info['maskedSingleEvents'][0]['time'], 1019.0, delta=0.2)
        self.assertTrue(signals)
        self.assertAlmostEqual(signals[0]['period'], planet[0], delta=0.01)

    def test_pure_noise_gives_no_candidate(self):
        products = [sector(1000.0, 1), sector(1027.0, 2)]
        record = S.search_products(products, self.STAR)
        self.assertNotIn(record['status'], ('CANDIDATE',))
        self.assertEqual(record['signals'], [])

    def test_two_isolated_dips_are_not_a_periodic_candidate(self):
        dips = [(1e6, 1010.0, 0.2, 2.5e-3), (1e6, 1110.0, 0.2, 2.5e-3)]
        products = [sector(1000.0, 1, transits=dips[:1]), sector(1100.0, 2, transits=dips[1:])]
        record = S.search_products(products, self.STAR)
        self.assertFalse([s for s in record['signals'] if s['status'] == 'CANDIDATE'])

    def test_vetting_needs_three_transits(self):
        dips = [(100.0, 1010.0, 0.2, 2.5e-3)]
        flat = S.flatten([sector(1000.0, 1, transits=dips), sector(1100.0, 2, transits=dips)])
        signal = {'period': 100.0, 'epoch': 1010.0, 'duration': 0.2, 'snr': 30.0, 'sde': 10.0}
        vetted = S.vet(flat, signal, self.STAR)
        self.assertEqual(vetted['detectedEvents'], 2)
        self.assertIn('ONLY_TWO_TRANSITS', vetted['flags'])
        self.assertEqual(vetted['status'], 'WEAK')

    def test_saturated_star_is_never_a_candidate(self):
        planet = (3.4567, 1003.2, 0.09, 1.5e-3)
        products = [{**sector(1000.0, 1, transits=[planet]), 'tessmag': 4.0},
                    {**sector(1027.0, 2, transits=[planet]), 'tessmag': 4.0}]
        record = S.search_products(products, self.STAR)
        self.assertTrue(record['signals'])
        self.assertEqual(record['signals'][0]['status'], 'REVIEW')
        self.assertNotEqual(record['status'], 'CANDIDATE')

    def test_active_star_gets_a_shorter_window_and_keeps_a_shallow_planet(self):
        planet = (2.7313, 1001.3, 0.06, 5e-4)
        products = []
        for start, number in ((1000.0, 1), (1027.0, 2)):
            product = sector(start, number, noise=3e-4, transits=[planet])
            # 2 % spots, 1.3 d rotation, amplitude evolving by 30 % over 20 d
            product['flux'] *= 1 + 0.02 * np.sin(2 * np.pi * product['time'] / 1.3) * (1 + 0.3 * np.sin(2 * np.pi * product['time'] / 20))
            products.append(product)
        act = S.activity(products)
        self.assertAlmostEqual(act['rotationDays'], 1.3, delta=0.02)
        self.assertTrue(act['prewhitened'])
        default, _ = S.bls_signals(S.flatten(products))
        self.assertAlmostEqual(default[0]['period'], 1.3, delta=0.01)        # without: the rotation is "found"
        record = S.search_products(products, self.STAR)
        self.assertTrue(record['signals'])
        self.assertAlmostEqual(record['signals'][0]['period'], planet[0], delta=0.005)
        self.assertFalse(S.activity([sector(1000.0, 1), sector(1027.0, 2)])['prewhitened'])

    def test_centroid_moves_for_an_eclipse_on_a_neighbour_star(self):
        planet = (3.4567, 1003.2, 0.09, 1.5e-3)
        products = []
        for start, number in ((1000.0, 1), (1027.0, 2)):
            product = sector(start, number, transits=[planet])
            phase = (product['time'] - planet[1] + planet[0] / 2) % planet[0] - planet[0] / 2
            col, row = RNG.normal(0, 2e-3, len(product['time'])), RNG.normal(0, 2e-3, len(product['time']))
            products.append({**product, 'centroid': (col, row)})
        on_target = S.centroid_shift(S.flatten(products), planet[0], planet[1], planet[2], planet[3])
        self.assertEqual(on_target['status'], 'NO_SIGNIFICANT_SHIFT')
        # the 3-sigma limit of the source distance: a neighbour at one pixel (21") would have been seen
        self.assertLess(on_target['limitArcsec'], 21.0)
        for product in products:   # source 1 pixel away: the centroid moves by depth x 1 px in transit
            phase = (product['time'] - planet[1] + planet[0] / 2) % planet[0] - planet[0] / 2
            product['centroid'][0][np.abs(phase) < planet[2] / 2] += planet[3] * 1.0
        shifted = S.centroid_shift(S.flatten(products), planet[0], planet[1], planet[2], planet[3])
        self.assertEqual(shifted['status'], 'SHIFT')
        self.assertAlmostEqual(shifted['offsetArcsec'], 21.0, delta=5)
        record = S.search_products(products, self.STAR)
        self.assertIn('CENTROID_SHIFT_REVIEW', record['signals'][0]['flags'])
        self.assertEqual(record['signals'][0]['status'], 'REVIEW')

    def test_centroid_jumps_are_no_shift(self):
        # correlated centroid noise: short excursions (momentum dumps, scattered light) all over the
        # sector, one of them inside a transit. The chi-square alone calls this a shift; the phases
        # without a transit show such excursions are common, so it is not one.
        planet = (3.4567, 1003.2, 0.09, 1.5e-3)
        rng = np.random.default_rng(7)
        products = []
        for start, number in ((1000.0, 1), (1027.0, 2)):
            product = sector(start, number, transits=[planet])
            t = product['time']
            col, row = rng.normal(0, 2e-3, len(t)), rng.normal(0, 2e-3, len(t))
            centres = list(rng.uniform(start, start + 26.0, 40)) + [planet[1] + planet[0] * (number - 1) * 8]
            for centre in centres:
                hit = np.abs(t - centre) < 0.05
                col[hit] += rng.choice([-1, 1]) * 0.01
                row[hit] += rng.choice([-1, 1]) * 0.01
            products.append({**product, 'centroid': (col, row)})
        result = S.centroid_shift(S.flatten(products), *planet)
        self.assertLess(result['pValue'], C.CENTROID_P_VALUE)          # the plain test would warn
        self.assertGreater(result['permutationP'], C.CENTROID_PERMUTATION_P)
        self.assertEqual(result['status'], 'NO_SIGNIFICANT_SHIFT')

    def test_no_products_is_no_data(self):
        self.assertEqual(S.search_products([], self.STAR)['status'], 'NO_DATA')


if __name__ == '__main__':
    unittest.main()


class FrozenPhotometryCore(unittest.TestCase):
    """The release QC blocks every deploy if photometry_v3.py differs from the evaluated core."""

    def test_core_file_matches_the_published_reassessment(self):
        import hashlib
        root = Path(__file__).resolve().parents[2]
        run = json.loads((root / 'dashboard/reassessment-v3-run.json').read_text())
        self.assertEqual(hashlib.sha256((root / 'main/photometry_v3.py').read_bytes()).hexdigest(), run['core_sha256'],
                         'photometry_v3.py changed; the published candidates must be reassessed before release')

    def test_survey_trend_window_is_temporary(self):
        before = dict(S.P.CONFIG)
        t = np.arange(0, 10, 2 / 1440)
        product = {'time': t, 'flux': 1 + 1e-4 * np.sin(t), 'sap': np.ones_like(t)}
        S.flatten([product], 4.0)
        self.assertEqual(S.P.CONFIG, before)
