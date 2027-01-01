"""Centroid and activity checks as validation points: rules, assessment, publishing."""
from pathlib import Path
import copy, io, json, shutil, sys, tempfile, unittest
from contextlib import redirect_stdout

MAIN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MAIN))
import validation_checks as V  # noqa: E402
from candidate_assessment import assess_candidate  # noqa: E402

DASHBOARD = MAIN.parent / 'dashboard'


def _first_active():
    """A published active candidate with a native transit hypothesis (real file structure)."""
    summary = json.loads((DASHBOARD / 'candidates-summary.json').read_text(encoding='utf-8'))
    # short period: the synthetic records below cover two sectors, which can only rule out rotation for
    # periods up to about one sector (a long-period star would correctly stay NOT_VALIDATED)
    return next(c['tic'] for c in summary['candidates'] if c.get('investigationStatus') == 'ACTIVE' and c.get('color') == 'yellow'
                and 0 < float(c.get('signalPeriodDays') or c.get('period') or 0) < 10)


TIC = _first_active()


def published():
    summary = json.loads((DASHBOARD / 'candidates-summary.json').read_text(encoding='utf-8'))
    row = next(c for c in summary['candidates'] if c['tic'] == TIC)
    detail = json.loads((DASHBOARD / row['detailsPath']).read_text(encoding='utf-8'))
    return summary, row, detail


def metrics():
    return published()[2]['analysisIntegration']['sources']['native_v3']['metrics']


def established(m):
    """Metrics with three detected events in two sectors (an established period)."""
    events = [{'status': 'MEASURED', 'snr': 6.0, 'sector': s} for s in (34, 34, 35)]
    return {**m, 'events': events}


def record(m, centroid=None, activity=None, tessmag=11.0):
    return {'tic': TIC, 'version': V.MEASUREMENT_VERSION, 'checkedAtUtc': '2026-12-04T12:00:00+00:00', 'status': 'COMPLETE',
            'hypothesis': V.hypothesis(m), 'sectors': [34, 35], 'products': ['a_lc.fits'], 'tessmag': tessmag,
            'centroid': centroid or {'status': 'NO_SIGNIFICANT_SHIFT', 'pValue': 0.3, 'sectors': 2, 'offsetArcsec': 1.0, 'limitArcsec': 4.0},
            'activity': activity or {'rotationDays': 9.1, 'amplitude': 1e-4, 'power': 0.05, 'noise': 1e-4}}


class Rules(unittest.TestCase):
    def test_source_localisation(self):
        m = metrics()
        self.assertEqual(V.source_validation(record(m))['status'], 'PASS')
        shift = V.source_validation(record(m, {'status': 'SHIFT', 'offsetArcsec': 12.0, 'limitArcsec': 2.0}))
        self.assertEqual((shift['status'], shift['flag']), ('FAILED', 'CENTROID_SHIFT_REVIEW'))
        weak = V.source_validation(record(m, {'status': 'NO_SIGNIFICANT_SHIFT', 'limitArcsec': 40.0}))
        self.assertEqual((weak['status'], weak['reason']), ('NOT_VALIDATED', 'NOT_SENSITIVE'))
        self.assertEqual(V.source_validation(record(m, tessmag=5.5))['reason'], 'SATURATED_STAR')
        self.assertEqual(V.source_validation(record(m, {'status': 'NO_CENTROIDS'}))['reason'], 'NO_CENTROIDS')

    def test_marginal_shift_and_old_measurements(self):
        m = metrics()
        marginal = V.source_validation(record(m, {'status': 'NO_SIGNIFICANT_SHIFT', 'permutationP': 0.02, 'offsetArcsec': 17.0, 'limitArcsec': 18.0}))
        self.assertEqual((marginal['status'], marginal['reason'], marginal['points']), ('NOT_VALIDATED', 'MARGINAL_SHIFT', 0))
        self.assertNotIn('flag', marginal)
        clean = V.source_validation(record(m, {'status': 'NO_SIGNIFICANT_SHIFT', 'permutationP': 0.4, 'offsetArcsec': 1.0, 'limitArcsec': 15.0}))
        self.assertEqual(clean['status'], 'PASS')
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'checks.json'
            path.write_text(json.dumps({'checks': {str(TIC): {**record(m), 'version': V.MEASUREMENT_VERSION - 1}}}))
            V._load.cache_clear()
            self.assertIsNone(V.checks_for(TIC, m, path))   # miscalibrated older measurements no longer count
        V._load.cache_clear()

    def test_activity_and_systematics(self):
        m = established(metrics())
        spotted = {'rotationDays': 3.6, 'amplitude': 5e-3, 'power': 0.6, 'noise': 1e-3}
        self.assertEqual(V.activity_validation(record(m), 3.5632, m)['reason'], 'NO_CLEAR_MODULATION')
        match = V.activity_validation(record(m, activity=spotted), 3.5632, m)
        self.assertEqual((match['status'], match['flag']), ('FAILED', 'ACTIVITY_PERIOD_MATCH'))
        self.assertEqual(V.activity_validation(record(m, activity=spotted), 7.19, m)['flag'], 'ACTIVITY_PERIOD_MATCH')   # 2 x rotation
        unrelated = V.activity_validation(record(m, activity=spotted), 5.0, m)
        self.assertEqual((unrelated['status'], unrelated['reason']), ('PASS', 'ROTATION_UNRELATED'))
        self.assertEqual(V.activity_validation(record(m), 13.75, m)['flag'], 'TESS_ORBIT_PERIOD')
        self.assertEqual(V.activity_validation(record(m, activity={'rotationDays': None}), 5.0, m)['status'], 'NOT_VALIDATED')


    def test_activity_points_need_an_established_signal_in_rotation_range(self):
        m = metrics()
        single = {**m, 'events': [{'status': 'MEASURED', 'snr': 5.0, 'sector': 5}]}
        r = record(m)
        self.assertEqual(V.activity_validation(r, 3.0, single)['reason'], 'SIGNAL_NOT_ESTABLISHED')
        good = established(m)
        self.assertEqual(V.activity_validation(r, 3.0, good)['status'], 'PASS')
        # one pair of consecutive sectors (54.8 d): periods from 15 d on are out of the rotation range
        self.assertEqual(V.activity_validation(r, 14.29, good)['status'], 'PASS')
        self.assertEqual(V.activity_validation(r, 16.0, good)['reason'], 'ROTATION_RANGE')
        lone = {**r, 'sectors': [5, 30]}   # single sectors (27.4 d): only periods below 13.7 d
        self.assertEqual(V.activity_validation(lone, 14.29, good)['reason'], 'ROTATION_RANGE')
        self.assertEqual(V.activity_validation(lone, 12.0, good)['status'], 'PASS')
        # a warning counts even for a weak signal
        spotted = {**r, 'activity': {'rotationDays': 3.0, 'amplitude': 5e-3, 'power': 0.6, 'noise': 1e-3}}
        self.assertEqual(V.activity_validation(spotted, 3.0, single)['flag'], 'ACTIVITY_PERIOD_MATCH')
        self.assertEqual(V.rotation_baseline([34, 35, 36, 61]), 3 * 27.4)


class Assessment(unittest.TestCase):
    def test_without_record_is_the_policy(self):
        m = metrics()
        self.assertEqual(V.assess_with_checks(m, None), assess_candidate(m))

    def test_passes_add_points_and_clear_pending_flags(self):
        m = metrics()
        base, a = assess_candidate(m), V.assess_with_checks(m, record(m))
        self.assertEqual(a['validationPoints'], base['validationPoints'] + 20)
        self.assertEqual(a['score'], round(a['signalPoints'] + a['validationPoints'], 1))
        self.assertNotIn('SOURCE_LOCALIZATION_PENDING', a['reviewFlags'])
        self.assertNotIn('ACTIVITY_SYSTEMATICS_PENDING', a['reviewFlags'])
        self.assertIn('MORPHOLOGY_PENDING', a['reviewFlags'])
        self.assertLessEqual(a['score'], 90)
        self.assertTrue(V.blend_activity_resolved(a))

    def test_failure_adds_warning_and_text(self):
        m = metrics()
        a = V.assess_with_checks(m, record(m, {'status': 'SHIFT', 'offsetArcsec': 12.0, 'limitArcsec': 2.0}))
        self.assertIn('CENTROID_SHIFT_REVIEW', a['reviewFlags'])
        self.assertIn('SOURCE_LOCALIZATION_PENDING', a['reviewFlags'])
        self.assertEqual(a['validations']['source_localization']['points'], 0)
        self.assertFalse(V.blend_activity_resolved(a))
        self.assertIn('Nachbarstern', V.failure_text(a))
        self.assertEqual(V.failure_text(assess_candidate(m)), '')

    def test_record_counts_only_for_the_same_hypothesis(self):
        m = metrics()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'checks.json'
            path.write_text(json.dumps({'checks': {str(TIC): record(m)}}))
            self.assertIsNotNone(V.checks_for(TIC, m, path))
            other = copy.deepcopy(m)
            other['search']['period'] += 0.01
            self.assertIsNone(V.checks_for(TIC, other, path))

    def test_merged_flags(self):
        m = metrics()
        old, new = assess_candidate(m), V.assess_with_checks(m, record(m))
        flags = V.merged_flags(['GAIA_X', V.BLEND_ACTIVITY_PENDING, *old['reviewFlags']], old, new)
        self.assertEqual(flags, sorted({'GAIA_X', *new['reviewFlags']}))


class Publish(unittest.TestCase):
    def test_publish_rebuilds_published_files_and_is_idempotent(self):
        summary, row, detail = published()
        m = detail['analysisIntegration']['sources']['native_v3']['metrics']
        with tempfile.TemporaryDirectory() as tmp:
            dash = Path(tmp)
            (dash / 'candidate-details').mkdir()
            shutil.copy(DASHBOARD / row['detailsPath'], dash / row['detailsPath'])
            (dash / 'candidates-summary.json').write_text(json.dumps({**summary, 'candidates': [row]}))
            checks = dash / 'checks.json'
            checks.write_text(json.dumps({'checks': {str(TIC): record(m, {'status': 'SHIFT', 'offsetArcsec': 12.0, 'limitArcsec': 2.0})}}))
            V._load.cache_clear()
            with redirect_stdout(io.StringIO()):
                V.publish(dash, checks)
                first = (dash / row['detailsPath']).read_text()
                V.publish(dash, checks)
            self.assertEqual(first, (dash / row['detailsPath']).read_text())
            out = json.loads(first)
            new_row = json.loads((dash / 'candidates-summary.json').read_text())['candidates'][0]
            a = out['candidateAssessment']
            self.assertEqual(out['evidenceScore'], a['score'])
            self.assertEqual(out['analysisIntegration']['decision']['score'], a['score'])
            self.assertEqual(out['analysisIntegration']['candidateAssessment'], a)
            self.assertIn('CENTROID_SHIFT_REVIEW', out['analysisIntegration']['reviewFlags'])
            self.assertIn('Lichtschwerpunkt wandert', out['decisionReason'])
            self.assertEqual(out['decisionReason'].count('Zusammengefuehrte Pruefhinweise'), 1)
            self.assertEqual(out['finalDecision']['decisionReason'], out['decisionReason'])
            # validation_checks.py writes the full assessment to the summary as well: its file hash is stamped into every
            # result (externalChecks.policySha256), so it is not changed for the summary reduction (main/summary_fields.py)
            for key in ('evidenceScore', 'candidateAssessment', 'decisionReason', 'multiMethodScore'):
                self.assertEqual(new_row[key], out[key])
            # a later pass on the same star replaces the warning
            checks.write_text(json.dumps({'checks': {str(TIC): record(m)}}))
            V._load.cache_clear()
            with redirect_stdout(io.StringIO()):
                V.publish(dash, checks)
            out = json.loads((dash / row['detailsPath']).read_text())
            self.assertNotIn('Lichtschwerpunkt wandert', out['decisionReason'])
            self.assertNotIn('CENTROID_SHIFT_REVIEW', out['analysisIntegration']['reviewFlags'])
            self.assertNotIn(V.BLEND_ACTIVITY_PENDING, out['analysisIntegration']['reviewFlags'])
        V._load.cache_clear()

    def test_merge_keeps_newest_record(self):
        m = metrics()
        with tempfile.TemporaryDirectory() as tmp:
            a, b, out = Path(tmp) / 'a.json', Path(tmp) / 'b.json', Path(tmp) / 'out.json'
            old, new = record(m), {**record(m), 'checkedAtUtc': '2026-12-05T00:00:00+00:00', 'tessmag': 9.0}
            a.write_text(json.dumps({'measured': 1, 'checks': {str(TIC): old}}))
            b.write_text(json.dumps({'measured': 1, 'checks': {str(TIC): new, '7': {**old, 'tic': 7}}}))
            with redirect_stdout(io.StringIO()):
                V.merge([a, b], out, Path(tmp) / 'missing.json')
            merged = json.loads(out.read_text())
            self.assertEqual(merged['checks'][str(TIC)]['tessmag'], 9.0)
            self.assertEqual(list(merged['checks']), sorted(['7', str(TIC)], key=int))
        V._load.cache_clear()

    def test_adopt_takes_only_newer_incoming_records(self):
        m = metrics()
        with tempfile.TemporaryDirectory() as tmp:
            checks, incoming = Path(tmp) / 'checks.json', Path(tmp) / 'incoming.json'
            old = record(m)
            new = {**old, 'checkedAtUtc': '2026-12-05T00:00:00+00:00', 'tessmag': 9.0}
            stale = {**old, 'tic': 7, 'checkedAtUtc': '2026-01-01T00:00:00+00:00', 'tessmag': 1.0}
            checks.write_text(json.dumps({'schema': 1, 'checks': {str(TIC): old, '7': {**old, 'tic': 7}}}))
            incoming.write_text(json.dumps({'schema': 1, 'checks': {str(TIC): new, '7': stale, '8': {**old, 'tic': 8}}}))
            with redirect_stdout(io.StringIO()):
                V.adopt(incoming, checks)
            adopted = json.loads(checks.read_text())['checks']
            self.assertEqual(adopted[str(TIC)]['tessmag'], 9.0)        # newer measurement taken
            self.assertNotEqual(adopted['7'].get('tessmag'), 1.0)      # older incoming record does not replace
            self.assertIn('8', adopted)                                 # star only in the incoming file
            self.assertTrue(incoming.is_file())                         # kept: a measurement run may be writing it
            before = checks.read_text()
            with redirect_stdout(io.StringIO()):
                V.adopt(incoming, checks)
            self.assertEqual(checks.read_text(), before)                # adopting again changes nothing
        V._load.cache_clear()

    def test_policy_hash_covers_only_the_rules(self):
        import inspect
        source = inspect.getsource(V)
        for name in V.RULE_FUNCTIONS + ('publish', 'run', 'measure', 'merge', 'adopt'):
            self.assertIn(f'def {name}(', source)
        for name in V.RULE_CONSTANTS:
            self.assertTrue(hasattr(V, name), name)
        base = V.policy_hash()
        self.assertEqual(len(base), 64)
        V.policy_hash.cache_clear()
        saved = V.ORBIT_MATCH
        try:
            V.ORBIT_MATCH = saved + 0.01                                  # a rule change changes the stamp
            self.assertNotEqual(V.policy_hash(), base)
        finally:
            V.ORBIT_MATCH = saved
            V.policy_hash.cache_clear()
        self.assertEqual(V.policy_hash(), base)
        self.assertNotIn('def run(', '\n'.join(inspect.getsource(getattr(V, f)) for f in V.RULE_FUNCTIONS))


if __name__ == '__main__':
    unittest.main()
