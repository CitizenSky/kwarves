"""Manual verdicts on single signals: matched by TIC and period, applied consistently, idempotent."""
from pathlib import Path
import json, sys, tempfile, unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import manual_verdicts as M  # noqa: E402

VERDICT = {'tic': 7, 'periodDays': 0.6, 'verdict': 'FALSE_POSITIVE', 'cause': 'CONTACT_BINARY_LIKELY_NEIGHBOUR',
           'textDe': 'Manuelle Prüfung: kein Planet.', 'textEn': 'Manual check: not a planet.'}


class ManualVerdicts(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.file = self.root / 'verdicts.json'
        self.file.write_text(json.dumps({'verdicts': [VERDICT]}))
        M.load.cache_clear()

    def tearDown(self):
        self.tmp.cleanup()
        M.load.cache_clear()

    def test_only_this_signal_is_matched(self):
        self.assertIsNotNone(M.find(7, 0.6005, self.file))
        self.assertIsNotNone(M.find('7', 1.2, self.file))          # same signal at twice the period
        self.assertIsNone(M.find(7, 1190.0, self.file))            # another signal of the star stays open
        self.assertIsNone(M.find(8, 0.6, self.file))
        self.assertIsNone(M.find(7, None, self.file))

    def test_published_files_are_changed_consistently_and_once(self):
        dash = self.root / 'dashboard'
        (dash / 'candidate-details').mkdir(parents=True)
        detail = {'tic': 7, 'status': 'SPC_ART', 'color': 'yellow', 'evidenceScore': 64.0, 'decisionReason': 'Automatisch.',
                  'displayLabels': ['NATIVE_SECONDARY_REVIEW', 'SPC_ART', 'VALIDATION_PENDING'],
                  'analysisIntegration': {'decision': {'status': 'SPC_ART', 'color': 'YELLOW', 'class': 'NATIVE_SECONDARY_REVIEW', 'score': 64.0}},
                  'finalDecision': {'status': 'PURPLE_SPC_ART', 'diagnosticStatus': 'RED_FP', 'diagnosticReason': 'secondary', 'check_tree': []}}
        (dash / 'candidate-details' / 'TIC_7.json').write_text(json.dumps(detail))
        summary = {'summary': {'yellow': 1, 'red': 0, 'green': 0},
                   'tree': [{'id': 'level0', 'children': [{'label': 'Gelb', 'count': 1}, {'label': 'Rot', 'count': 0}]}],
                   'candidates': [{'tic': 7, 'signalPeriodDays': 0.59897, 'color': 'yellow', 'detailsPath': 'candidate-details/TIC_7.json'},
                                  {'tic': 9, 'signalPeriodDays': 3.0, 'color': 'violet', 'detailsPath': 'x.json'}]}
        (dash / 'candidates-summary.json').write_text(json.dumps(summary))
        M.publish(dash, self.file)
        first = (dash / 'candidates-summary.json').read_text()
        M.publish(dash, self.file)
        self.assertEqual(first, (dash / 'candidates-summary.json').read_text())
        out = json.loads(first)
        row = out['candidates'][0]
        det = json.loads((dash / 'candidate-details' / 'TIC_7.json').read_text())
        self.assertEqual((row['status'], row['color'], row['matrixClass']), ('FP', 'red', 'MANUAL_FALSE_POSITIVE'))
        self.assertEqual(det['analysisIntegration']['decision'], {'status': 'FP', 'color': 'RED', 'class': 'MANUAL_FALSE_POSITIVE', 'score': 0})
        self.assertEqual((row['evidenceScore'], row['investigationStatus'], row['researchEligible']), (0, 'COMPLETED_FALSE_POSITIVE', False))
        self.assertEqual(det['finalDecision']['next_action'], 'none_completed')
        self.assertEqual(det['finalDecision']['status'], 'RED_FP')
        self.assertEqual(det['finalDecision']['diagnosticStatus'], 'RED_FP')
        self.assertTrue(det['decisionReason'].startswith('Manuelle Prüfung'))
        self.assertEqual(det['decisionReason'].count('Manuelle Prüfung'), 1)
        self.assertEqual(det['evidenceScore'], 0)                    # archived at 0 points ...
        self.assertEqual(det['candidateAssessment']['archivedLocalAssessment'].get('score'), 64.0)  # ... measurements stay
        self.assertEqual(out['summary']['yellow'], 0)
        self.assertEqual(out['tree'][0]['children'][1]['count'], 1)
        self.assertEqual(out['candidates'][1]['color'], 'violet')

    def test_the_project_file_is_valid(self):
        M.load.cache_clear()
        for verdict in M.load():
            self.assertIn(verdict['verdict'], M.CLASS)
            self.assertTrue(verdict['textDe'] and verdict['textEn'])
            self.assertIsNotNone(M.find(verdict['tic'], verdict['periodDays']))

class CompanionReviewAfterArchiving(unittest.TestCase):
    """Archived false positives leave the Gaia companion review, with the totals recounted (2026-12-18)."""

    def test_drops_archived_rows_and_recounts(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            rows = [{'tic': 1, 'category': 'A', 'priority': 'X', 'harps_measurements': 5, 'mass_model_count': 1},
                    {'tic': 2, 'category': 'A', 'priority': 'Y', 'harps_measurements': 0, 'mass_model_count': 0},
                    {'tic': 3, 'category': 'B', 'priority': 'X', 'harps_measurements': 2, 'mass_model_count': 1}]
            (d / 'gaia-companion-run.json').write_text(json.dumps({'targets': 3, 'candidates': rows}))
            (d / 'gaia-companion-summary.csv').write_text('tic,category\n1,A,extra\n2,A\n3,B\n')
            self.assertEqual(M.drop_archived_from_companion_review(d, {1}), 1)
            run = json.loads((d / 'gaia-companion-run.json').read_text())
            self.assertEqual([r['tic'] for r in run['candidates']], [2, 3])
            self.assertEqual((run['targets'], run['categories'], run['harps_measurements'], run['harps_matched_targets'], run['mass_models_available']),
                             (2, {'A': 1, 'B': 1}, 2, 1, 1))
            self.assertEqual((d / 'gaia-companion-summary.csv').read_text(), 'tic,category\n2,A\n3,B\n')
            self.assertEqual(M.drop_archived_from_companion_review(d, {1}), 0)


if __name__ == '__main__':
    unittest.main()
