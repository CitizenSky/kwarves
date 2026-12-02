from pathlib import Path
import json, sys, tempfile, unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

try:
    import rv_feasibility_report as report
    import tabulate  # noqa: F401  (required by DataFrame.to_markdown)
except ImportError:
    report = None


@unittest.skipIf(report is None, 'pandas/tabulate not installed')
class RvFeasibilityReportTest(unittest.TestCase):
    def test_semi_amplitude_matches_earth_around_the_sun(self):
        self.assertAlmostEqual(report.semi_amplitude(1.0, 1.0, 365.25), 0.0895, places=6)

    def test_mass_relation_and_strict_range(self):
        self.assertAlmostEqual(report.planet_mass(2.0), 2.69 * 2.0 ** 0.93)
        self.assertIsNone(report.planet_mass(1.37, strict=True))
        self.assertIsNone(report.planet_mass(None))

    def test_feasibility_thresholds(self):
        self.assertEqual(report.rv_feasible(3.0), 'ja')
        self.assertEqual(report.rv_feasible(1.0), 'grenzwertig')
        self.assertEqual(report.rv_feasible(0.99), 'nein')
        self.assertEqual(report.rv_feasible(None), '–')

    def test_missing_stellar_values_are_not_guessed(self):
        star = report.Star(1, 10.0, 2.0, None, None, 'NEEDS_MORE_DATA', 'B', 'Grund', '')
        row = report.rv_table([star]).iloc[0]
        self.assertEqual(row['M★ [M☉]'], '–')
        self.assertEqual(row['K [m/s]'], '–')
        self.assertEqual(row['RV machbar'], '–')
        self.assertEqual(row['Mp_est [M⊕]'], f'{2.69 * 2.0 ** 0.93:.2f}')

    def test_unknown_radius_and_extrapolation_marker(self):
        unknown = report.Star(1, 10.0, report.positive(0.0), 0.8, 10.0, 'NEEDS_MORE_DATA', 'B', 'Grund', '')
        large = report.Star(2, 10.0, 6.0, 0.8, 10.0, 'NEEDS_MORE_DATA', 'B', 'Grund', '')
        table = report.rv_table([unknown, large])
        self.assertEqual(table.iloc[0]['Rp [R⊕]'], '–')
        self.assertEqual(table.iloc[0]['K [m/s]'], '–')
        self.assertTrue(table.iloc[1]['Mp_est [M⊕]'].endswith('*'))
        self.assertIn('1 von 2 Sternen', report.render_report([unknown, large]))

    def test_false_positive_has_no_rv_amplitude(self):
        star = report.Star(3, 3.8, 3.47, 0.75, 12.7, 'FP', 'FP', 'Grund', '')
        row = report.rv_table([star]).iloc[0]
        self.assertEqual(row['K [m/s]'], '–')
        self.assertEqual(row['RV machbar'], '–')
        self.assertNotEqual(row['Mp_est [M⊕]'], '–')

    def test_false_positive_next_step(self):
        with tempfile.TemporaryDirectory() as tmp:
            dashboard = Path(tmp)
            (dashboard / 'candidate-details').mkdir()
            candidate = {'tic': 7, 'period': 3.8, 'matrixStatus': 'FP', 'catalogueStatus': 'CATALOGUE_FALSE_POSITIVE',
                         'nextStep': 'Quellenzuordnung validieren.', 'detailsPath': 'candidate-details/TIC_7.json'}
            (dashboard / 'candidates-summary.json').write_text(json.dumps({'candidates': [candidate]}))
            (dashboard / 'candidate-details/TIC_7.json').write_text(json.dumps({'radius': 2.0}))
            star = report.build_stars([7], dashboard, {})[0]
        self.assertEqual(star.next_step, report.FP_NEXT_STEP)
        self.assertIn('Nächster Schritt: Keine RV-Beobachtung', report.summary_text(star))

    def test_verdict_mapping(self):
        self.assertEqual(report.verdict({'matrixStatus': 'FP'}), 'FP')
        self.assertEqual(report.verdict({'catalogueStatus': 'CATALOGUE_FALSE_POSITIVE'}), 'FP')
        self.assertEqual(report.verdict({'investigationStatus': 'COMPLETED_CONFIRMED'}), 'A')
        self.assertEqual(report.verdict({'transitEvidenceStatus': 'SUPPORTS'}), 'A')
        self.assertEqual(report.verdict({'transitEvidenceStatus': 'SUPPORTS'}, ['SECONDARY_DIP_REQUIRES_REVIEW']), 'B')
        self.assertEqual(report.verdict({'transitEvidenceStatus': 'SUPPORTS'}, ['ODD_EVEN_MISMATCH']), 'B')
        self.assertEqual(report.verdict({'transitEvidenceStatus': 'SUPPORTS'}, ['GAIA_EXCESS_NOISE_REQUIRES_CONTEXT']), 'A')
        self.assertEqual(report.verdict({'matrixStatus': 'NEEDS_MORE_DATA'}), 'B')

    def test_report_has_one_table_and_short_text_without_table_numbers(self):
        with tempfile.TemporaryDirectory() as tmp:
            dashboard = Path(tmp)
            (dashboard / 'candidate-details').mkdir()
            candidate = {'tic': 42, 'period': 12.3456, 'matrixStatus': 'NEEDS_MORE_DATA',
                         'decisionReason': 'SIGNAL_NOT_ESTABLISHED, PERIOD_SEARCH_BOUNDARY',
                         'nextStep': 'Weitere Sektoren abwarten. Danach erneut prüfen.',
                         'detailsPath': 'candidate-details/TIC_42.json'}
            (dashboard / 'candidates-summary.json').write_text(json.dumps({'candidates': [candidate]}))
            (dashboard / 'candidate-details/TIC_42.json').write_text(json.dumps({'radius': 2.5}))
            stars = report.build_stars([42], dashboard, {42: {'mstar': 0.8, 'vmag': 10.5}})
            text = report.render_report(stars)
        self.assertEqual(text.count('| TIC'), 1)
        self.assertEqual(text.count('## Methodik'), 1)
        evaluation = text.split('## Bewertung je Stern', 1)[1]
        for value in ('12.35', '2.50', '0.80', '10.50'):
            self.assertNotIn(value, evaluation)
        self.assertIn('Urteil B', evaluation)
        self.assertIn('Nächster Schritt: Weitere Sektoren abwarten.', evaluation)
        self.assertNotIn('Danach erneut', evaluation)
        self.assertLessEqual(evaluation.count('. '), 3)


if __name__ == '__main__':
    unittest.main()
