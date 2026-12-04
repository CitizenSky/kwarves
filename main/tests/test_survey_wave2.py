"""Second survey wave: catalogue cross-match, search order, parallel shards, injection and recovery."""
from pathlib import Path
from types import SimpleNamespace
import io, json, sys, tempfile, unittest
from contextlib import redirect_stdout

import numpy as np

SURVEY = Path(__file__).resolve().parents[2] / 'survey'
sys.path.insert(0, str(SURVEY))
sys.path.insert(0, str(SURVEY.parent / 'main'))
import catalogs as K  # noqa: E402
import config as C  # noqa: E402
import injection_recovery as J  # noqa: E402
import native_assessment as N  # noqa: E402
import priority as P  # noqa: E402
import run_survey as R  # noqa: E402


class Catalogues(unittest.TestCase):
    PLANET = {'name': 'HD 1 b', 'periodDays': 3.0, 'epochBtjd': 1000.0}

    def test_period_and_alias_match(self):
        self.assertEqual(K.period_match(3.0, 3.01), 1.0)
        self.assertEqual(K.period_match(1.5, 3.0), 2.0)
        self.assertEqual(K.period_match(6.0, 3.0), 0.5)
        self.assertIsNone(K.period_match(3.0, 3.5))
        self.assertIsNone(K.period_match(None, 3.0))

    def test_status(self):
        self.assertEqual(K.classify(3.0, [self.PLANET], [], [])['status'], 'KNOWN_PLANET')
        self.assertEqual(K.classify(6.0, [self.PLANET], [], [])['status'], 'KNOWN_PLANET')
        self.assertEqual(K.classify(11.0, [self.PLANET], [], [])['status'], 'OTHER_SIGNAL_KNOWN')
        self.assertEqual(K.classify(11.0, [], [], [])['status'], 'NEW')
        toi = {'toi': '100.01', 'disposition': 'PC', 'periodDays': 5.0}
        self.assertEqual(K.classify(5.0, [], [toi], [])['status'], 'KNOWN_TOI')
        self.assertEqual(K.classify(5.0, [], [{**toi, 'disposition': 'FP'}], [])['status'], 'KNOWN_FALSE_POSITIVE')
        self.assertEqual(K.classify(5.0, [], [{**toi, 'disposition': 'CP'}], [])['status'], 'KNOWN_PLANET')
        self.assertEqual(K.classify(2.5, [], [], [{'periodDays': 5.0}])['status'], 'KNOWN_FALSE_POSITIVE')

    def test_single_transit_matches_by_ephemeris(self):
        self.assertEqual(K.classify(None, [self.PLANET], [], [], event_time=1030.05)['status'], 'KNOWN_PLANET')
        self.assertEqual(K.classify(None, [self.PLANET], [], [], event_time=1031.0)['status'], 'OTHER_SIGNAL_KNOWN')

    def test_btjd(self):
        self.assertAlmostEqual(K._btjd('2459000.5'), 2000.5)


class SearchOrder(unittest.TestCase):
    STAR = {'teff': 4500, 'rstar': 0.7, 'mstar': 0.72, 'tmag': 8.0}

    def test_brighter_and_more_sectors_score_higher(self):
        base = P.earth_hz_snr(self.STAR, 4)
        self.assertGreater(base, 0)
        self.assertGreater(P.earth_hz_snr({**self.STAR, 'tmag': 7.0}, 4), base)
        self.assertAlmostEqual(P.earth_hz_snr(self.STAR, 16), 2 * base)
        self.assertGreater(P.earth_hz_snr({**self.STAR, 'rstar': 0.6, 'teff': 4000}, 4), base)

    def test_missing_values_go_last(self):
        self.assertEqual(P.earth_hz_snr({**self.STAR, 'tmag': None}, 4), 0.0)
        self.assertEqual(P.earth_hz_snr(self.STAR, 0), 0.0)


def _state(path, rows):
    conn = R.connect(path)
    conn.executemany('INSERT INTO targets (tic, priority, star, state, version, updated_at, attempts) VALUES (?,?,?,?,?,?,?)', rows)
    conn.commit()
    return conn


class Shards(unittest.TestCase):
    def test_merge_takes_only_the_shard_stars(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = _state(Path(tmp, 'base.db'), [(t, 1, '{}', 'INVENTORIED', None, 'a', 0) for t in (10, 11, 12, 13)])
            shard = _state(Path(tmp, 'shard.db'), [(10, 1, '{}', 'DONE', C.VERSION, 'b', 1),
                                                    (11, 1, '{}', 'DONE', C.VERSION, 'b', 1),
                                                    (12, 1, '{}', 'INVENTORIED', None, 'a', 0),
                                                    (13, 1, '{}', 'DONE', C.VERSION, 'b', 1)])
            shard.close()
            with redirect_stdout(io.StringIO()):
                R.cmd_merge(base, SimpleNamespace(source=Path(tmp, 'shard.db'), shard='0/2'))
            states = dict(base.execute('SELECT tic, state FROM targets'))
            self.assertEqual(states, {10: 'DONE', 11: 'INVENTORIED', 12: 'INVENTORIED', 13: 'INVENTORIED'})
            out = io.StringIO()
            with redirect_stdout(out):
                R.cmd_queue(base, SimpleNamespace())
            self.assertEqual(out.getvalue().strip(), '3')
            base.execute("UPDATE targets SET state='DONE', version='0.9' WHERE tic=11")
            out = io.StringIO()
            with redirect_stdout(out):
                R.cmd_queue(base, SimpleNamespace())
            self.assertEqual(out.getvalue().strip(), '3')     # older version: second pass


class NativeParallel(unittest.TestCase):
    def test_merge_keeps_the_newest_record(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b, out = Path(tmp, 'a.json'), Path(tmp, 'b.json'), Path(tmp, 'out.json')
            a.write_text(json.dumps({'selected': 3, 'assessments': {'5': {'assessedAtUtc': '2026-01-01'}, '7': {'assessedAtUtc': '2026-02-01'}}}))
            b.write_text(json.dumps({'selected': 3, 'deferred': 2, 'assessments': {'5': {'assessedAtUtc': '2026-03-01'}}}))
            with redirect_stdout(io.StringIO()):
                N.merge([a, b], out)
            merged = json.loads(out.read_text())
            self.assertEqual(merged['assessments']['5']['assessedAtUtc'], '2026-03-01')
            self.assertEqual(sorted(merged['assessments']), ['5', '7'])
            self.assertEqual(merged['deferred'], 2)

    def test_known_planets_are_assessed_last(self):
        with tempfile.TemporaryDirectory() as tmp:
            context = Path(tmp, 'context.json')
            context.write_text(json.dumps({'catalogs': {'stars': {'1': {'knownPlanets': [{'name': 'x b', 'periodDays': 2.0}]}}}}))
            selected = [{'tic': 1, 'hypothesis': {'period': 2.0}}, {'tic': 2, 'hypothesis': {'period': 9.0}}]
            self.assertEqual([t['tic'] for t in N.order_targets(selected, context)], [2, 1])


class InjectionRecovery(unittest.TestCase):
    STAR = {'rstar': 0.7, 'mstar': 0.72, 'teff': 4500}

    def products(self):
        t = np.arange(1000.0, 1027.0, 2 / 1440)
        return [{'time': t, 'flux': np.ones_like(t), 'sap': np.ones_like(t), 'sector': 1}]

    def test_injected_depth_and_times(self):
        trial = J.draw(__import__('random').Random(1), self.STAR)
        trial.update(radiusEarth=2.0, periodDays=5.0, phase=0.2, depth=0.001, durationDays=0.1)
        products, times = J.inject(self.products(), trial)
        self.assertAlmostEqual(products[0]['flux'].min(), 0.999)
        self.assertEqual(len(times), 6)           # 1001 ... 1026
        self.assertAlmostEqual(times[0], 1001.0, places=3)

    def test_recovered_labels(self):
        trial = {'periodDays': 5.0, 'epoch': 1001.0, 'durationDays': 0.1}
        found = {'signals': [{'status': 'CANDIDATE', 'period': 5.01, 'epoch': 1006.02, 'duration': 0.1}]}
        self.assertEqual(J.recovered(found, trial, [1001.0]), 'PERIODIC')
        alias = {'signals': [{'status': 'REVIEW', 'period': 10.0, 'epoch': 1001.0, 'duration': 0.1}]}
        self.assertEqual(J.recovered(alias, trial, [1001.0]), 'ALIAS')
        wrong_phase = {'signals': [{'status': 'CANDIDATE', 'period': 5.0, 'epoch': 1003.5, 'duration': 0.1}]}
        self.assertEqual(J.recovered(wrong_phase, trial, [1001.0]), 'NONE')
        single = {'signals': [], 'singleTransit': {'status': 'SINGLE_TRANSIT', 'leadEvent': {'time': 1001.05}}}
        self.assertEqual(J.recovered(single, trial, [1001.0]), 'SINGLE')

    def test_table_and_merge(self):
        trials = [{'tic': 1, 'version': C.VERSION, 'radiusEarth': 1.2, 'periodDays': 5.0, 'recovered': 'PERIODIC'},
                  {'tic': 2, 'version': C.VERSION, 'radiusEarth': 1.3, 'periodDays': 6.0, 'recovered': 'NONE'},
                  {'tic': 3, 'version': '0.1', 'radiusEarth': 1.3, 'periodDays': 6.0, 'recovered': 'NONE'},
                  {'tic': 4, 'version': C.VERSION, 'radiusEarth': 1.3, 'periodDays': 150.0, 'recovered': 'NONE', 'transitsInData': 0}]
        cell = next(c for c in J.table(trials[:2]) if c['radius'] == [1.0, 1.5] and c['period'] == [3.0, 10.0])
        self.assertEqual((cell['trials'], cell['recovered'], cell['fraction']), (2, 1, 0.5))
        with tempfile.TemporaryDirectory() as tmp:
            part = Path(tmp, 'part.json')
            part.write_text(json.dumps({'trials': trials}))
            args = SimpleNamespace(parts=[part], output=Path(tmp, 'all.json'), dashboard=Path(tmp, 'dash.json'))
            with redirect_stdout(io.StringIO()):
                J.merge(args)
            summary = json.loads(args.dashboard.read_text())
            self.assertEqual((summary['trials'], summary['stars']), (2, 2))     # current version, transit in the data
            self.assertEqual(summary['noTransitInData'], 1)
            self.assertEqual(len(json.loads(args.output.read_text())['trials']), 4)


if __name__ == '__main__':
    unittest.main()
