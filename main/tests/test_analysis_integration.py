import csv
import json
import hashlib
import os
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
import importlib.util
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from merge_candidate_analyses import integrate, load_sources, input_fingerprint, canonical_final_decision, VERSION


class AnalysisIntegrationTest(unittest.TestCase):
    def setUp(self):
        self.candidate = {"id": 1, "TIC": 123, "best_period": 10., "transit_time": 100., "duration": .2}
        self.base = {"status": "SPC", "status_color": "GREEN", "extended_class": "SPC_STRONG",
                     "evidence_score": 96, "decision_reason": "Core checks passed.", "next_step": "Review."}

    def record(self, data):
        return {"data": data, "path": "analysis/report.json", "timestamp": "2026-11-28T16:00:00"}

    def test_unrelated_high_full_fits_score_does_not_promote_weak_matrix(self):
        base = {**self.base, "status": "NEEDS_MORE_DATA", "status_color": "PURPLE", "extended_class": "SPC_WEAK_DATA", "evidence_score": 57}
        result = integrate(base, self.candidate, {"full_fits": self.record({"period_input": 10, "classification": "HIGH_VALUE_HZ_RECHECK", "evidence_score": 81, "todo_modules": ["Centroid"]})})
        self.assertEqual((result["status_color"], result["evidence_score"]), ("PURPLE", 57))
        source = json.loads(result["analysis_sources_json"])["sources"]["full_fits"]
        self.assertEqual(source["metrics"]["evidence_score"], 81)
        self.assertIn("INCOMPLETE_DIAGNOSTICS", source["flags"])

    def test_manual_verdict_marks_only_its_signal_as_false_positive(self):
        verdict = {"tic": 123, "periodDays": 10.0, "verdict": "FALSE_POSITIVE", "textDe": "Manuelle Prüfung: kein Planet."}
        with patch("merge_candidate_analyses.find_manual_verdict", lambda tic, period: verdict if abs(period - 10) < .1 else None):
            result = integrate(self.base, self.candidate, {})
            other = integrate(self.base, {**self.candidate, "best_period": 1190.}, {})
        self.assertEqual((result["status"], result["status_color"], result["extended_class"], result["evidence_score"]),
                         ("FP", "RED", "MANUAL_FALSE_POSITIVE", 0))
        self.assertTrue(result["decision_reason"].startswith("Manuelle Prüfung"))
        payload = json.loads(result["analysis_sources_json"])
        self.assertEqual(payload["decision"]["status"], "FP")
        # archived at 0 points; the local measurements stay in the archived assessment
        self.assertEqual((payload["investigationStatus"], payload["researchEligible"]), ("COMPLETED_FALSE_POSITIVE", False))
        self.assertEqual((payload["candidateAssessment"]["score"], payload["candidateAssessment"]["basis"]), (0, "MANUAL_FALSE_POSITIVE"))
        self.assertEqual(json.loads(other["analysis_sources_json"])["investigationStatus"], "ACTIVE")
        self.assertEqual(payload["manualVerdict"]["verdict"], "FALSE_POSITIVE")
        self.assertEqual(other["status"], "SPC")

    def test_negative_gp_model_gates_green_without_changing_or_averaging_score(self):
        base = {**self.base, "next_step": "Level6-Dossier vorbereiten."}
        result = integrate(base, self.candidate, {"gp_bic": self.record({"period": 10, "epoch": 100, "bayes_class": "MODEL_NOT_FAVORED", "evidence_score": 85, "delta_bic": -12})})
        self.assertEqual((result["status"], result["status_color"], result["evidence_score"]), ("SPC_ART", "YELLOW", 96))
        self.assertIn("GP_BIC_MODEL_NOT_FAVORED", result["analysis_flags"])
        self.assertTrue(result["next_step"].startswith("Widerspruechliche Zusatzbefunde manuell klaeren"))
        self.assertNotIn("Level6-Dossier vorbereiten", result["next_step"])

    def test_hz_followup_retains_core_score_and_excludes_changed_ephemerides(self):
        self.candidate['gaia_id']='111'
        data={'period':10.,'epoch':100.,'duration':.2,'summary':{
            'status':'SIGNAL_NOT_ESTABLISHED','usable_events':3,'detected_events':0,
            'plot_paths':['/private/report.png'],'plot_files':['lightcurves/TIC_123_hz_pixel_0.png'],
            'review_flags':['HZ_PIXEL_SIGNAL_NOT_ESTABLISHED'],'next_step_de':'Review original pixels',
            'hgca':{'status':'NO_MATCH_IN_HGCA_EDR3'},'harps':{'measurement_count':0}}}
        result=integrate(self.base,self.candidate,{'hz_followup':self.record(data)})
        self.assertEqual((result['status_color'],result['evidence_score']),('YELLOW',96))
        self.assertEqual(result['hz_pixel_detected_events'],0)
        self.assertEqual(result['next_step'],'Review original pixels')
        metrics=json.loads(result['analysis_sources_json'])['sources']['hz_followup']['metrics']
        self.assertNotIn('plot_paths',metrics)
        self.assertEqual(len(metrics['plot_files']),1)
        data['period']=11.
        stale=integrate(self.base,self.candidate,{'hz_followup':self.record(data)})
        self.assertIsNone(stale['hz_pixel_detected_events'])
        self.assertEqual(stale['status_color'],'GREEN')
        data['period']=10.;data['input_gaia_id']='222'
        stale=integrate(self.base,self.candidate,{'hz_followup':self.record(data)})
        self.assertIn('INPUT_GAIA_ID_CHANGED',stale['analysis_sources_json'])

    def test_positive_model_cannot_override_hard_rejection(self):
        base = {**self.base, "status": "FP", "status_color": "RED", "extended_class": "EB_RISK"}
        result = integrate(base, self.candidate, {"gp_bic": self.record({"period": 10, "bayes_class": "BAYES_STRONG", "delta_bic": 1000})})
        self.assertEqual(result["status_color"], "RED")

    def test_deep_single_event_review_cannot_promote_and_stale_period_is_excluded(self):
        data={'period':10.,'summary':{'status':'DEEP_REVIEW_UNRESOLVED','review_flags':['DEEP_SINGLE_EVENT_NOT_PERIOD_VALIDATION'],
                                    'next_step_de':'Need independent events','interpretation_de':'Source unresolved'}}
        record=self.record(data)
        result=integrate(self.base,self.candidate,{'hz_deep':record})
        self.assertEqual((result['status_color'],result['evidence_score']),('YELLOW',96))
        self.assertEqual(result['next_step'],'Need independent events')
        data['period']=11.
        result=integrate(self.base,self.candidate,{'hz_deep':record})
        self.assertEqual(result['status_color'],'GREEN')
        self.assertIn('INPUT_PERIOD_CHANGED',result['analysis_sources_json'])
        data['period']=10.
        parent=self.record({'period':10.,'summary':{}})
        data['parent_hz_fingerprint']=hashlib.sha256(json.dumps(parent['data'],sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
        result=integrate(self.base,self.candidate,{'hz_deep':record,'hz_followup':parent})
        self.assertIn('DEEP_SINGLE_EVENT_NOT_PERIOD_VALIDATION',result['analysis_flags'])
        parent['data']['new_sector']=99
        result=integrate(self.base,self.candidate,{'hz_deep':record,'hz_followup':parent})
        self.assertIn('PARENT_HZ_ANALYSIS_CHANGED',result['analysis_sources_json'])
        self.assertEqual(result['status_color'],'GREEN')

    def test_tls_disagreement_and_injection_recovery_remain_separate(self):
        windows = {str(i): {"tls": {"period_days": 8+i*.1}, "injection_tls": {"period_days": 10 if i < 3 else 12}} for i in range(6)}
        result = integrate(self.base, self.candidate, {"tls_artifact": self.record({"candidate_period_days": 10, "candidate_t0": 100, "flux_products": {"SAP": windows}})})
        analysis = json.loads(result["analysis_sources_json"])
        self.assertEqual(analysis["sources"]["tls_artifact"]["metrics"]["candidate_period_matches"], 0)
        self.assertEqual(analysis["sources"]["tls_artifact"]["metrics"]["injection_recoveries"], 3)
        self.assertEqual(analysis["decision"]["color"], result["status_color"])
        self.assertEqual(result["status_color"], "YELLOW")

    def test_timing_measurements_alone_do_not_block_or_reject(self):
        result = integrate(self.base, self.candidate, {"ttv": self.record({"period": 10, "status": "TIMING_MEASURED", "measurement_count": 100})})
        self.assertEqual(result["status_color"], "GREEN")
        self.assertFalse(result["analysis_review_required"])

    def test_changed_input_period_and_epoch_exclude_old_model(self):
        for data in ({"period": 11, "bayes_class": "MODEL_NOT_FAVORED"}, {"period": 10, "epoch": 101, "bayes_class": "MODEL_NOT_FAVORED"}, {"period": 10, "duration": .4, "bayes_class": "MODEL_NOT_FAVORED"}):
            result = integrate(self.base, self.candidate, {"gp_bic": self.record(data)})
            self.assertEqual(result["status_color"], "GREEN")
            self.assertEqual(json.loads(result["analysis_sources_json"])["sources"]["gp_bic"]["status"], "STALE")

    def test_new_lightcurve_excludes_old_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "lc.csv";path.write_text("time,flux\n1,1\n")
            candidate = {**self.candidate, "lightcurve_dir": str(path)}
            record = self.record({"period": 10, "evidence_class": "SPC_ART"});record["timestamp"] = "2000-01-01T00:00:00"
            result = integrate(self.base, candidate, {"evidence": record})
            self.assertEqual(result["status_color"], "GREEN")
            self.assertIn("LIGHTCURVE_UPDATED_AFTER_ANALYSIS", result["analysis_sources_json"])

    def test_newest_failed_fit_is_not_replaced_by_old_positive_fit(self):
        with tempfile.TemporaryDirectory() as directory, sqlite3.connect(":memory:") as connection:
            root = Path(directory);connection.row_factory = sqlite3.Row
            for run_id, outcome in (("20261127_100000", "BAYES_STRONG"), ("20261128_100000", "FAILED")):
                path = root / "advanced_bayesian_vetting" / run_id / "advanced_vetting_results.csv";path.parent.mkdir(parents=True)
                with path.open("w", newline="") as handle:
                    writer = csv.DictWriter(handle, fieldnames=["TIC", "period", "bayes_class", "run_id"]);writer.writeheader();writer.writerow({"TIC": 123, "period": 10, "bayes_class": outcome, "run_id": run_id})
            source = load_sources(connection, root)[123]["gp_bic"]
            self.assertEqual(source["data"]["bayes_class"], "FAILED")

    def test_missing_optional_analyses_are_explicit_not_passed(self):
        result = integrate(self.base, self.candidate, {})
        sources = json.loads(result["analysis_sources_json"])["sources"]
        self.assertEqual(len(sources), 16)
        self.assertTrue(all(source["status"] == "NOT_COMPUTED" for source in sources.values()))

    def test_native_reassessment_excludes_legacy_rejections_but_keeps_gaia(self):
        candidate={**self.candidate,'gaia_id':'123'}
        base={**self.base,'status':'SPC_ART','status_color':'YELLOW','evidence_score':93}
        records={'native_v3':self.record({'period':10.,'summary':{'version':'3.0.1','evidence_score':93,'review_flags':[]}}),
                 'level5':self.record({'status':'REJECT_LEVEL5_LOCAL'}),
                 'gaia_dr3':self.record({'source_id':'123','summary':{'status':'NSS_SOLUTION_REPORTED'}})}
        result=integrate(base,candidate,records);sources=json.loads(result['analysis_sources_json'])['sources']
        self.assertEqual(result['evidence_score'],55.8)
        self.assertEqual(sources['native_v3']['status'],'CURRENT')
        self.assertEqual(sources['level5']['status'],'STALE')
        self.assertIn('REPLACED_BY_NATIVE_PHOTOMETRY_V3',sources['level5']['flags'])
        self.assertEqual(sources['gaia_dr3']['status'],'CURRENT')
        self.assertNotEqual(result['status_color'],'GREEN')

    def test_diagnostic_fp_cannot_override_canonical_data_limited_decision(self):
        diagnostic = {"status": "RED_FP", "check_tree": [{"name": "Decision", "status": "failed"}]}
        final = canonical_final_decision(diagnostic, {"decision": {"status": "NEEDS_MORE_DATA"}}, "Data limited", "Wait")
        self.assertEqual(final["status"], "YELLOW_RECHECK")
        self.assertEqual(final["diagnosticStatus"], "RED_FP")
        self.assertEqual(len(final["check_tree"]), 1)

    def test_late_analysis_changes_the_persisted_input_fingerprint(self):
        original = input_fingerprint(self.candidate, {})
        updated = input_fingerprint(self.candidate, {"tls_artifact": self.record({"candidate_period_days": 10})})
        self.assertNotEqual(original, updated)
        self.assertEqual(updated, input_fingerprint(dict(self.candidate), {"tls_artifact": self.record({"candidate_period_days": 10})}))
        self.assertNotEqual(original, input_fingerprint({**self.candidate, "stellar_radius": 1.2}, {}))

    def test_science_rebuild_preserves_cloud_archive_watch_state(self):
        module_path = Path(__file__).resolve().parents[2] / 'dashboard/build_dashboard_data.py'
        spec = importlib.util.spec_from_file_location('dashboard_writer_test', module_path)
        builder = importlib.util.module_from_spec(spec);spec.loader.exec_module(builder)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'candidates-summary.json'
            path.write_text(json.dumps({'archiveWatch': {'latestGaiaRelease': 3}, 'candidates': [{'tic': 999}]}))
            with patch.object(builder, 'CANDIDATE_SUMMARY_PATH', path):
                builder.write_candidate_summary_data({'candidates': [{'tic':123}], 'generatedAt':'now'})
            result = json.loads(path.read_text())
            self.assertEqual(result['archiveWatch'], {'latestGaiaRelease':3})
            self.assertEqual([r['tic'] for r in result['candidates']], [123])

    def test_catalogue_match_sets_known_object_status_and_blocks_clean_for_exofop(self):
        module_path = Path(__file__).resolve().parents[2] / 'dashboard/build_dashboard_data.py'
        spec = importlib.util.spec_from_file_location('dashboard_known_object_test', module_path)
        builder = importlib.util.module_from_spec(spec);spec.loader.exec_module(builder)
        def evidence(status):
            return builder.build_multi_method_evidence(
                tic=1, merged={'visible_transits': 4}, matrix={'visible_transits': 4}, monitor_result={'productsAvailable': True},
                full_vetting={}, single_transit_statistics={}, ttv_oc_metrics=None, observed_sectors=[1, 2], distance=50.0,
                period=5.0, snr=12.0, evidence_score=80.0, hz='ZU_HEISS', is_violet=False, catalogue_status=status)
        self.assertEqual(evidence('NO_MATCH')['knownObjectStatus'], 'NO_KNOWN_MATCH')
        for status, expected in (('CONFIRMED_PLANET', 'KNOWN_PLANET'), ('HOST_ONLY', 'KNOWN_MATCH_REVIEW'),
                                 ('CATALOGUE_FALSE_POSITIVE', 'KNOWN_FP_OR_EB')):
            result = evidence(status)
            self.assertEqual(result['knownObjectStatus'], expected)
            self.assertFalse(result['cleanForExofop'])

    def test_export_refuses_late_analysis_when_automatic_rebuild_is_disabled(self):
        module_path = Path(__file__).resolve().parents[2] / "dashboard/build_dashboard_data.py"
        spec = importlib.util.spec_from_file_location("dashboard_builder_test", module_path)
        builder = importlib.util.module_from_spec(spec);spec.loader.exec_module(builder)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory);db = root / "test.db"
            with sqlite3.connect(db) as conn:
                conn.execute("CREATE TABLE candidates_v2 (id INTEGER, TIC INTEGER, best_period REAL, transit_time REAL, duration REAL)")
                conn.execute("INSERT INTO candidates_v2 VALUES (1,123,10,100,.2)")
            candidate = {"id": 1, "TIC": 123, "best_period": 10., "transit_time": 100., "duration": .2}
            rows = {123: {"analysis_sources_json": json.dumps({"version": VERSION, "inputFingerprint": input_fingerprint(candidate,{})})}}
            args = SimpleNamespace(no_auto_update=True, matrix_build_timeout=10)
            with patch.object(builder, "DB_PATH", db), patch.object(builder, "PROJECT_ROOT", root):
                self.assertFalse(builder.ensure_integrated_matrix_current(args, rows))
                report = root / "reports/project_reassessment/new/spc_art_TIC_123/vetting_report.json"
                report.parent.mkdir(parents=True);report.write_text(json.dumps({"tic_id":123,"candidate_period_days":10,"flux_products":{}}))
                with self.assertRaisesRegex(RuntimeError, "Integrated matrix outdated"):
                    builder.ensure_integrated_matrix_current(args, rows)

    def test_archive_watch_keeps_data_limited_candidates_with_canonical_status(self):
        module_path = Path(__file__).resolve().parents[2] / "dashboard/update_archive_data.py"
        sys.path.insert(0, str(module_path.parent))
        spec = importlib.util.spec_from_file_location("archive_updater_test", module_path)
        updater = importlib.util.module_from_spec(spec);spec.loader.exec_module(updater)
        summary = {"candidates": [
            {"tic": 1, "status": "NEEDS_MORE_DATA", "matrixColor": "PURPLE"},
            {"tic": 2, "status": "IGNORE", "matrixColor": "GRAY"},
            {"tic": 3, "status": "FP", "matrixColor": "RED"},
        ]}
        with patch.object(updater, "fetch_tess_sectors", return_value={1: set(), 2: set()}) as fetch:
            self.assertEqual(updater.refresh_tess(summary, "2026-11-28"), 0)
            fetch.assert_called_once_with([1, 2])


    def test_catalogue_confirmation_closes_matched_signal_despite_local_diagnostics(self):
        from catalogue_identity import identify_catalogue
        entries = [
            {"kind": "CONFIRMED", "name": "TOI-2134 b", "toi": "", "disposition": "CP", "period": 9.2292078},
            {"kind": "CONFIRMED", "name": "TOI-2134 b", "toi": "", "disposition": "CP", "period": 9.229198},
            {"kind": "TOI", "name": "", "toi": "2134.01", "disposition": "CP", "period": 9.2292078},
            {"kind": "TOI", "name": "", "toi": "2134.02", "disposition": "CP", "period": 95.853},
        ]
        candidate = {**self.candidate, "best_period": 9.229291}
        records = {"catalogue_identity": self.record({"entries": entries, "sources": [{"path": "catalogue.csv"}]}),
                   "gp_bic": self.record({"period": 9.229291, "bayes_class": "MODEL_NOT_FAVORED"})}
        result = integrate(self.base, candidate, records)
        identity = json.loads(result["catalogue_json"])
        self.assertEqual(identity["status"], "CONFIRMED_PLANET")
        self.assertEqual(identity["planetNames"], ["TOI-2134 b"])
        self.assertEqual(identity["toiIds"], ["2134.01"])
        self.assertEqual((result["status_color"], result["evidence_score"]), ("DARK_GREEN", 100))
        self.assertEqual(identify_catalogue({**candidate, "best_period": 12}, records["catalogue_identity"])["status"], "HOST_ONLY")
        self.assertNotEqual(input_fingerprint(candidate, {}), input_fingerprint(candidate, records))
        alias = identify_catalogue({**candidate, "best_period": 9.229291 / 2}, records["catalogue_identity"])
        self.assertEqual(alias["status"], "HOST_ONLY")  # a 2:1 resonant planet stays possible
        self.assertEqual({h["periodRatio"] for h in alias["periodAliasOf"]}, {0.5})
        self.assertIn("Alias", alias["label"])
        self.assertEqual(identify_catalogue({**candidate, "best_period": 12}, records["catalogue_identity"])["periodAliasOf"], [])
        # a long-period BLS value 0.5 % off still matches; 1.5 % off does not
        self.assertEqual(identify_catalogue({**candidate, "best_period": 95.853 * 1.005}, records["catalogue_identity"])["status"], "CONFIRMED_PLANET")
        self.assertEqual(identify_catalogue({**candidate, "best_period": 95.853 * 1.015}, records["catalogue_identity"])["status"], "HOST_ONLY")

    def test_toi_candidate_is_not_confirmation_and_conflicts_are_explicit(self):
        from catalogue_identity import identify_catalogue
        entry = {"kind": "TOI", "name": "", "toi": "1.01", "disposition": "PC", "period": 10.}
        record = self.record({"entries": [entry], "sources": [{"path": "toi.csv"}]})
        self.assertEqual(identify_catalogue(self.candidate, record)["status"], "TOI_CANDIDATE")
        record["data"]["entries"] = [{**entry, "disposition": "CP"}, {**entry, "disposition": "FP"}]
        self.assertEqual(identify_catalogue(self.candidate, record)["status"], "CATALOGUE_CONFLICT")
        self.assertEqual(identify_catalogue(self.candidate, None)["status"], "NOT_CHECKED")
        self.assertEqual(identify_catalogue({**self.candidate, "best_period": None}, record)["planetNames"], [])

    def test_catalogue_loader_matches_tic_exactly_and_records_provenance(self):
        from catalogue_identity import load_catalogue_sources
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            cache = root / "level3_externe_katalogpruefung/level3_00_externe_catalog_cache"
            cache.mkdir(parents=True)
            (cache / "nasa_exoplanet_archive_confirmed_planets.csv").write_text(
                "tic_id,pl_name,pl_orbper\nTIC 123,Planet b,10\nTIC 1234,Other b,10\n")
            record = load_catalogue_sources(root, [123])[123]
            self.assertEqual([e["name"] for e in record["data"]["entries"]], ["Planet b"])
            self.assertTrue(record["data"]["sources"][0]["updatedAt"])


if __name__ == "__main__":
    unittest.main()
