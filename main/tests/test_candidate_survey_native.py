import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'main'))
sys.path.insert(0, str(ROOT / 'survey'))

import native_assessment as N  # noqa: E402

TIC = 900000123
PERIOD, EPOCH, DURATION, DEPTH = 3.3, 1401.0, 0.1, 2e-3


def write_spoc(path: Path, sector: int, start: float) -> None:
    from astropy.io import fits
    rng = np.random.default_rng(sector)
    time = np.arange(start, start + 26.0, 2 / 1440)
    flux = 1 + rng.normal(0, 4e-4, time.size)
    phase = (time - EPOCH + PERIOD / 2) % PERIOD - PERIOD / 2
    flux[np.abs(phase) < DURATION / 2] -= DEPTH
    columns = [fits.Column(name='TIME', format='D', array=time),
               fits.Column(name='PDCSAP_FLUX', format='E', array=flux * 1000),
               fits.Column(name='SAP_FLUX', format='E', array=flux * 1010),
               fits.Column(name='QUALITY', format='J', array=np.zeros(time.size, int))]
    table = fits.BinTableHDU.from_columns(columns)
    table.header['CROWDSAP'] = 0.99
    primary = fits.PrimaryHDU()
    primary.header['TICID'] = TIC
    primary.header['SECTOR'] = sector
    fits.HDUList([primary, table]).writeto(path)


def detection(period=PERIOD, status='CANDIDATE'):
    return {'star': {'tic': TIC, 'gaiaDr3': '42'}, 'tic': TIC, 'status': status,
            'signals': [{'status': status, 'period': period, 'epoch': EPOCH, 'duration': DURATION, 'snr': 15.0},
                        {'status': 'WEAK', 'period': 7.7, 'epoch': 1400.2, 'duration': 0.1, 'snr': 40.0}]}


class SurveyNativeAssessment(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())
        self.originals = self.folder / 'originals'
        self.originals.mkdir()
        write_spoc(self.originals / 'tess-s0010-spoc_lc.fits', 10, 1395.0)
        write_spoc(self.originals / 'tess-s0011-spoc_lc.fits', 11, 1422.0)
        self.observations = [{'sector': 10, 'provider': 'SPOC', 'obsid': '1', 'exptime': 120.0},
                             {'sector': 11, 'provider': 'SPOC', 'obsid': '2', 'exptime': 120.0},
                             {'sector': 12, 'provider': 'QLP', 'obsid': '3', 'exptime': 600.0}]
        self.downloads = 0

    def run_main(self, detections, observations=None):
        source = self.folder / 'detections.json'
        source.write_text(json.dumps({'detections': detections}))
        summary = self.folder / 'summary.json'
        summary.write_text(json.dumps({'candidates': [{'tic': 25}]}))
        observations = self.observations if observations is None else observations

        def files(chosen):
            return [{**o, 'filename': f"tess-s{o['sector']:04d}-spoc_lc.fits", 'uri': 'x'} for o in chosen]

        def download(product, folder):
            self.downloads += 1
            return self.originals / product['filename']

        with mock.patch.object(N.I, 'inventory_batch', lambda tics: {t: observations for t in tics}), \
                mock.patch.object(N.I, 'product_files', files), mock.patch.object(N.I, 'download', download):
            N.main(['--detections', str(source), '--summary', str(summary), '--output', str(self.folder / 'out.json'),
                    '--work', str(self.folder / 'work'), '--minutes', '30'])
        return json.loads((self.folder / 'out.json').read_text())

    def test_matrix_code_scores_the_candidate_signal_from_native_spoc_products(self):
        record = self.run_main([detection()])['assessments'][str(TIC)]
        self.assertEqual(record['status'], 'COMPLETE')
        self.assertEqual(record['hypothesis'], {'period': PERIOD, 'epoch': EPOCH, 'duration': DURATION})
        self.assertEqual(record['availableSectors'], [10, 11])                # QLP is not a native product
        self.assertEqual(sorted(p['sector'] for p in record['products']), [10, 11])
        self.assertGreaterEqual(record['detectedEvents'], 10)
        self.assertGreater(record['localSignalScore'], 80)                  # raw photometry_v3 score
        from candidate_assessment import assess_candidate, policy_hash
        self.assertEqual(record['policySha256'], policy_hash())
        self.assertEqual(record['assessment']['signalPoints'] + record['assessment']['validationPoints'], record['evidenceScore'])
        self.assertLessEqual(record['evidenceScore'], 70)                  # morphology/source/activity not validated
        self.assertEqual(record['assessment']['validations']['sector_repeatability'], 'PASS')
        self.assertEqual(record['coreSha256'], N.core_sha())
        self.assertAlmostEqual(record['period'], PERIOD, places=2)

    def test_unchanged_records_are_reused_and_qlp_only_stars_get_no_score(self):
        self.run_main([detection()])
        first = self.downloads
        self.run_main([detection()])
        self.assertEqual(self.downloads, first)                             # reused, nothing downloaded again
        record = self.run_main([detection()], observations=[self.observations[2]])['assessments'][str(TIC)]
        self.assertEqual((record['status'], record['evidenceScore']), ('NO_NATIVE_PRODUCTS', None))

    def test_only_periodic_candidates_and_review_cases_of_new_stars_are_assessed(self):
        weak = {**detection(status='WEAK'), 'tic': 1, 'star': {'tic': 1}}
        known = {**detection(), 'tic': 25, 'star': {'tic': 25}}
        self.assertEqual(N.targets([weak, known, detection()], {25}),
                         [{'tic': TIC, 'gaia': '42', 'hypothesis': {'period': PERIOD, 'epoch': EPOCH, 'duration': DURATION}}])


if __name__ == '__main__':
    unittest.main()
