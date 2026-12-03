"""DACE archive RVs (HARPS-N, HARPS, ESPRESSO): cone match, identity, statistics and publication."""
from pathlib import Path
import json, sys, tempfile, unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'main'))
sys.path.insert(0, str(ROOT / 'special' / 'harpsn'))
import dace_rv_crossmatch as D  # noqa: E402
import publish_dace_rv as P  # noqa: E402


class FakeDace:
    """Two targets near the star (one at 1", one at 40") and a HARPS-N + HARPS time series."""
    def __init__(self, ra, dec, second_close=False):
        self.ra, self.dec, self.second_close = ra, dec, second_close
        self.series_for = []

    def query_database(self, limit, filters, output_format):
        off = 1 / 3600
        names = ['GJ 1', 'GJ 1', 'GJ 1', 'BD+00 2' if not self.second_close else 'GJ 1B']
        decs = [self.dec + off] * 3 + [self.dec + (5 if self.second_close else 40) / 3600]
        return {'target_catname': names, 'ra_deg': [self.ra] * 4, 'dec_deg': decs,
                'instrument_name': ['HARPN', 'HARPN', 'HARPS15', 'HARPN']}

    def get_timeseries(self, name, sorted_by_instrument, output_format):
        self.series_for.append(name)
        return {'rv': [-18000.0, -18003.0, -17998.0, -18001.0, 5000.0, 2500.0],
                'rv_err': [1.0, 1.2, 0.9, 1.1, 3.0, 3.0],
                'rjd': [58000.0, 58100.0, 58400.0, 59000.0, 57000.0, 57010.0],
                'drs_qc': [True, True, True, True, True, False],
                'instrument_name': ['HARPN', 'HARPN', 'HARPN', 'HARPN', 'HARPS15', 'HARPS15']}


class DaceCrossmatchTest(unittest.TestCase):
    def test_cone_filter_splits_at_ra_zero(self):
        self.assertEqual(len(D.cone_filters(10.0, 20.0)), 1)
        parts = D.cone_filters(0.005, 20.0)
        self.assertEqual(len(parts), 2)
        self.assertEqual(parts[0]['ra_deg']['max'], 360.0)
        self.assertEqual(parts[1]['ra_deg']['min'], 0.0)

    def test_nearest_target_with_statistics(self):
        client = FakeDace(150.0, 40.0)
        record = D.record_for(7, 150.0, 40.0, client)
        self.assertEqual((record['daceTarget'], record['identity']), ('GJ 1', 'MATCHED'))
        self.assertEqual(client.series_for, ['GJ 1'])
        harpsn = record['rv']['HARPS-N']
        self.assertEqual((harpsn['rvCount'], harpsn['baselineDays'], harpsn['rvPeakToPeakMs']), (4, 1000.0, 5.0))
        self.assertAlmostEqual(harpsn['rvScatterMs'], 2.08, places=2)
        self.assertEqual(record['rv']['HARPS']['rvCount'], 1)           # failed quality check dropped
        self.assertIsNone(record['rv']['HARPS']['rvPeakToPeakMs'])
        self.assertEqual(record['harpsnRvCount'], 4)
        self.assertEqual(record['flags'], [])

    def test_two_targets_within_ten_arcsec_need_identity_review(self):
        record = D.record_for(7, 150.0, 40.0, FakeDace(150.0, 40.0, second_close=True))
        self.assertEqual(record['identity'], 'MULTIPLE_TARGETS')
        self.assertIn('IDENTITY_REVIEW', record['flags'])

    def test_offsets_between_series_do_not_fake_variation(self):
        # HARPS before/after the fibre upgrade and published relative RVs have their own zero points
        series = {'rv': [-18000.0, -18002.0, -18001.0, -17980.0, -17981.0, 1.0, -1.0, 0.5],
                  'rjd': [55000.0, 55100.0, 55200.0, 57500.0, 57600.0, 55050.0, 55150.0, 55250.0],
                  'instrument_name': ['HARPS03'] * 3 + ['HARPS15'] * 2 + ['HARPS03'] * 3,
                  'program_code': ['', '', '', '', '', 'PUB', 'PUB', 'PUB'],
                  'pub_bibcode': [''] * 5 + ['2020A&A...1X'] * 3}
        stats = D.rv_statistics(series)['HARPS']
        self.assertEqual((stats['rvCount'], stats['series']), (8, 3))
        self.assertLess(stats['rvPeakToPeakMs'], 5)
        self.assertLess(stats['rvScatterMs'], 2)
        self.assertEqual(D.flags_for('MATCHED', {'HARPS': stats}), [])

    def test_large_variation_is_a_companion_warning(self):
        stats = {'HARPS-N': {'rvCount': 5, 'rvPeakToPeakMs': 8000.0, 'rvScatterMs': 3000.0}}
        self.assertEqual(D.flags_for('MATCHED', stats), ['LARGE_RV_VARIATION'])
        self.assertEqual(D.flags_for('MATCHED', {'HARPS-N': {'rvCount': 5, 'mainSeriesCount': 5, 'rvPeakToPeakMs': 90.0, 'rvScatterMs': 30.0}}),
                         ['ELEVATED_RV_SCATTER'])

    def test_no_spectra_near_the_star(self):
        class Empty(FakeDace):
            def query_database(self, **kw):
                return {}
        self.assertIsNone(D.record_for(7, 150.0, 40.0, Empty(150.0, 40.0)))


class DacePublishTest(unittest.TestCase):
    def test_publication_adds_inventory_without_touching_evidence(self):
        with tempfile.TemporaryDirectory() as folder:
            dash = Path(folder)
            (dash / 'candidate-details').mkdir()
            candidates = [{'tic': 1, 'evidenceScore': 70, 'matrixColor': 'GREEN', 'detailsPath': 'candidate-details/TIC_1.json'},
                          {'tic': 2, 'evidenceScore': 40, 'matrixColor': 'YELLOW', 'detailsPath': 'candidate-details/TIC_2.json'}]
            (dash / 'candidates-summary.json').write_text(json.dumps({'candidates': candidates}))
            for c in candidates:
                (dash / c['detailsPath']).write_text(json.dumps({'tic': c['tic'], 'raDeg': 1.0, 'decDeg': 2.0}))
            record = D.record_for(1, 150.0, 40.0, FakeDace(150.0, 40.0))
            inventory = dash / 'inv.json'
            inventory.write_text(json.dumps({'generated': '2026-12-03', 'stars': {'1': record}}))
            P.main(['--dashboard', str(dash), '--inventory', str(inventory)])
            summary = json.loads((dash / 'candidates-summary.json').read_text())
            first, second = summary['candidates']
            self.assertEqual(first['daceRvStatus'], 'RV_AVAILABLE')
            self.assertEqual(first['rvMeasurement']['measurementCount'], 5)
            self.assertEqual(first['rvMeasurementStatus'], 'MEASUREMENTS_WITHOUT_ORBIT_FIT')
            self.assertEqual(first['rvMeasurement']['evidencePoints'], 0)
            self.assertEqual((first['evidenceScore'], first['matrixColor']), (70, 'GREEN'))
            self.assertEqual(second['daceRvStatus'], 'NO_PUBLIC_DACE_DATA')
            detail = json.loads((dash / 'candidate-details/TIC_1.json').read_text())
            self.assertEqual(detail['daceRv']['harpsnRvCount'], 4)
            self.assertEqual(summary['summary']['daceRv'], {'RV_AVAILABLE': 1, 'NO_PUBLIC_DACE_DATA': 1})


if __name__ == '__main__':
    unittest.main()
