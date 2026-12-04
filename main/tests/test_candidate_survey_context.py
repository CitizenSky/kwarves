import json
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'survey'))

import context_checks as C  # noqa: E402
import catalogs as K  # noqa: E402


def detections(folder: Path, tics) -> Path:
    path = folder / 'detections.json'
    path.write_text(json.dumps({'detections': [{'tic': t, 'star': {'tic': t, 'gaiaDr3': str(t * 10), 'ra': 10.0, 'dec': 5.0}}
                                               for t in tics]}))
    return path


class SurveyContextChecks(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())
        self.out = self.folder / 'context.json'
        self.gaia_calls, self.dace_calls = [], []

    def run_checks(self, tics, *extra, gaia_error=None, eb_error=None):
        def gaia(targets, work, endpoint):
            if gaia_error:
                raise gaia_error
            self.gaia_calls.append([t['tic'] for t in targets])
            return {str(t['tic']): {'checkedAtUtc': C.now(), 'summary': {'status': 'NO_STRONG_CATALOGUE_INDICATOR'}} for t in targets}

        def dace(targets):
            self.dace_calls.append([t['tic'] for t in targets])
            return {str(t['tic']): {'checkedAtUtc': C.now(), 'record': None} for t in targets}, []

        def ebs(tics):
            if eb_error:
                raise eb_error
            return {2: [{'periodDays': 1.5}]}

        with mock.patch.object(C, 'gaia_dr4', gaia), mock.patch.object(C, 'dace', dace), \
                mock.patch.object(K, 'fetch_known_planets', lambda: {1: [{'name': 'X b', 'periodDays': 3.0}]}), \
                mock.patch.object(K, 'fetch_tois', lambda: {}), mock.patch.object(K, 'fetch_tess_ebs', ebs):
            C.main(['--detections', str(detections(self.folder, tics)), '--output', str(self.out), *extra])
        return json.loads(self.out.read_text())

    def test_catalogues_are_stored_and_a_failed_source_keeps_old_entries(self):
        data = self.run_checks([1, 2])
        stars = data['catalogs']['stars']
        self.assertEqual(stars['1']['knownPlanets'][0]['name'], 'X b')
        self.assertEqual(stars['2']['eclipsingBinaries'], [{'periodDays': 1.5}])
        data = self.run_checks([1, 2], eb_error=ConnectionResetError('VizieR down'))
        self.assertEqual(data['catalogs']['stars']['2']['eclipsingBinaries'], [{'periodDays': 1.5}])
        self.assertEqual(data['catalogs']['sources']['eclipsingBinaries']['status'], 'OK')
        self.assertIn('VizieR down', data['catalogs']['sources']['eclipsingBinaries']['lastError'])
        self.assertTrue(any(e['service'] == 'catalog:eclipsingBinaries' for e in data['errors']))

    def test_only_new_or_stale_stars_are_queried(self):
        self.run_checks([1, 2])
        data = self.run_checks([1, 2, 3])
        self.assertEqual(self.gaia_calls, [[1, 2], [3]])
        self.assertEqual(self.dace_calls, [[1, 2], [3]])
        self.assertEqual(sorted(data['gaiaDr4']), ['1', '2', '3'])
        old = (datetime.now(timezone.utc) - timedelta(days=40)).isoformat(timespec='seconds')
        data['daceRv']['1']['checkedAtUtc'] = old
        self.out.write_text(json.dumps(data))
        self.run_checks([1, 2, 3])
        self.assertEqual(self.dace_calls[-1], [1])                           # a month later: new archive releases

    def test_a_failing_archive_keeps_earlier_results_and_is_reported(self):
        self.run_checks([1])
        data = self.run_checks([1, 2], gaia_error=RuntimeError('ESA down'))
        self.assertEqual(sorted(data['gaiaDr4']), ['1'])                    # star 2 is not marked as checked
        self.assertEqual(data['errors'][0]['service'], 'gaia')
        self.assertEqual(sorted(data['daceRv']), ['1', '2'])


if __name__ == '__main__':
    unittest.main()
