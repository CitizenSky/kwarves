import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'special'))
from run_all_gaia_astrometry import run_batch, save
from gaia_dr3_astrometry import NSS_TABLES


class AllGaiaAstrometryTest(unittest.TestCase):
    def targets(self):
        return [{'tic': tic, 'candidate': {'gaia_id': str(1264654395913772416 + tic)}} for tic in [1, 2, 3]]

    def fake_query(self, targets, folder, refresh=False, fail=False):
        for t in targets:
            dest = folder / f"TIC_{t['tic']}"
            dest.mkdir(exist_ok=True)
            tables = {name: {'status': 'SUCCESS', 'data': []} for name in ['gaia_source', *NSS_TABLES]}
            if fail:
                tables['gaia_source']['status'] = 'ERROR'
            save(dest / 'gaia_queries_final.json', {'tables': tables})
            save(dest / 'gaia_astrometry_review.json', {
                'TIC': t['tic'], 'source_id': t['candidate']['gaia_id'],
                'summary': {'status': 'INCOMPLETE_NSS_CHECK' if fail else 'NSS_SOLUTION_REPORTED',
                            'nss_query_complete': not fail, 'nss_rows': {name: 0 for name in NSS_TABLES},
                            'nss_solutions': [{'table': 'nss_two_body_orbit', 'solution_type': 'SB2', 'period_days': 10},
                                              {'table': 'nss_acceleration_astro', 'solution_type': 'Acceleration7'}],
                            'interpretation_de': 'Catalogue flag, no planet confirmation'}})

    def test_complete_frozen_manifest_batches_preserve_ids_and_do_not_count_planets(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp)
            targets = self.targets()
            save(run / 'targets.json', targets)
            with patch('run_all_gaia_astrometry.check_gaia', side_effect=self.fake_query) as query:
                result = run_batch(run, targets, batch_size=2)
                self.assertEqual(query.call_count, 2)
                run_batch(run, targets, batch_size=2)
                self.assertEqual(query.call_count, 2)
            self.assertEqual(result['targets'], 3)
            self.assertEqual(result['complete_nss_checks'], 3)
            self.assertEqual(result['planet_multiplicity_determined'], 0)
            self.assertEqual(result['candidates'][0]['dr3_source_id'], '1264654395913772417')
            self.assertEqual(result['candidates'][0]['planet_multiplicity'], 'NOT_DETERMINABLE_FROM_DR3_CATALOGUE')
            self.assertTrue((run / 'complete.json').exists())

    def test_failed_queries_do_not_publish_or_prevent_retry(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp)
            targets = self.targets()
            save(run / 'targets.json', targets)
            save(run / 'complete.json', {'targets': 3})
            def failed(*args):
                return self.fake_query(*args, fail=True)
            with patch('run_all_gaia_astrometry.check_gaia', side_effect=failed):
                with self.assertRaisesRegex(RuntimeError, 'failed catalogue queries'):
                    run_batch(run, targets, batch_size=2)
            self.assertFalse((run / 'complete.json').exists())
            with patch('run_all_gaia_astrometry.check_gaia', side_effect=self.fake_query) as query:
                self.assertEqual(run_batch(run, targets, batch_size=2)['complete_nss_checks'], 3)
                self.assertEqual(query.call_count, 2)


if __name__ == '__main__':
    unittest.main()
