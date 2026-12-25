import json,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import candidate_lifecycle as lifecycle
from merge_candidate_analyses import integrate

class LifecycleTest(unittest.TestCase):
    def test_completed_signal_is_skipped_but_different_period_and_open_toi_remain(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'summary.json'
            path.write_text(json.dumps({'candidates':[{'tic':123,'period':10,'signalPeriodDays':10,'catalogueStatus':'CONFIRMED_PLANET','investigationStatus':'COMPLETED_CONFIRMED'}, {'tic':456,'period':2,'catalogueStatus':'TOI_CANDIDATE','investigationStatus':'ACTIVE'}]}))
            with patch.object(lifecycle,'SUMMARY',path):
                lifecycle.completed_signals.cache_clear()
                rows=[{'TIC':123,'best_period':10},{'TIC':123,'best_period':20},{'TIC':456,'best_period':2}]
                self.assertEqual(lifecycle.active_targets(rows),rows[1:])
                self.assertFalse(lifecycle.should_investigate(123))
            lifecycle.completed_signals.cache_clear()

    def test_archived_false_positive_is_skipped_but_other_periods_of_the_star_remain(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'summary.json'
            path.write_text(json.dumps({'candidates':[{'tic':789,'period':0.81,'signalPeriodDays':0.81,'investigationStatus':'COMPLETED_FALSE_POSITIVE',
                                                       'candidateAssessment':{'basis':'MANUAL_FALSE_POSITIVE','score':0}}]}))
            with patch.object(lifecycle,'SUMMARY',path), patch('manual_verdicts.find', lambda tic, period: None):
                lifecycle.completed_signals.cache_clear()
                rows=[{'TIC':789,'best_period':0.81},{'TIC':789,'best_period':37.0}]
                self.assertEqual(lifecycle.active_targets(rows),rows[1:])
                self.assertTrue(lifecycle.is_archived({'investigationStatus':'COMPLETED_FALSE_POSITIVE'}))
                self.assertEqual(lifecycle.completed_signals(),{})
            lifecycle.completed_signals.cache_clear()

    def test_archived_assessment_is_taken_in_full_from_the_detail_file(self):
        # the summary holds a reduced assessment (main/summary_fields.py); the full one must be carried forward
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'summary.json'; (Path(tmp)/'candidate-details').mkdir()
            full={'basis':'MANUAL_FALSE_POSITIVE','score':0,'interpretation':'long text','archivedLocalAssessment':{'score':64}}
            (Path(tmp)/'candidate-details/TIC_789.json').write_text(json.dumps({'candidateAssessment':full}))
            path.write_text(json.dumps({'candidates':[{'tic':789,'period':0.81,'signalPeriodDays':0.81,'investigationStatus':'COMPLETED_FALSE_POSITIVE',
                                                       'detailsPath':'candidate-details/TIC_789.json',
                                                       'candidateAssessment':{'basis':'MANUAL_FALSE_POSITIVE','score':0,'archivedLocalAssessment':{'score':64}}}]}))
            with patch.object(lifecycle,'SUMMARY',path):
                lifecycle.completed_signals.cache_clear()
                self.assertEqual(lifecycle.false_positive_assessment({}, 'MANUAL_FALSE_POSITIVE', 789), full)
            lifecycle.completed_signals.cache_clear()

    def test_manual_verdict_closes_the_signal_before_the_dashboard_knows_it(self):
        with patch('manual_verdicts.find', lambda tic, period: {'verdict':'FALSE_POSITIVE'} if abs(float(period)-0.81)<0.01 else None):
            self.assertFalse(lifecycle.should_investigate(42, 0.81))
            self.assertTrue(lifecycle.should_investigate(42, 3.0))

    def test_false_positive_assessment_keeps_the_original_local_measurement(self):
        local={'score':64,'localSignalScore':58,'basis':'NATIVE'}
        first=lifecycle.false_positive_assessment(local,'MANUAL_FALSE_POSITIVE')
        self.assertEqual((first['score'],first['basis'],first['archivedLocalAssessment']),(0,'MANUAL_FALSE_POSITIVE',local))
        self.assertEqual(lifecycle.false_positive_assessment(first,'MANUAL_FALSE_POSITIVE')['archivedLocalAssessment'],local)

    def test_matched_confirmation_closes_without_faking_local_measurement(self):
        base={'status':'SPC_ART','status_color':'YELLOW','extended_class':'NATIVE_SIGNAL_REVIEW','evidence_score':25,'decision_reason':'local weak','next_step':'review'}
        candidate={'TIC':123,'id':1,'best_period':10}
        record={'data':{'entries':[{'kind':'CONFIRMED','name':'Planet b','toi':'','disposition':'CP','period':10}],'sources':[]},'path':'catalogue','timestamp':''}
        result=integrate(base,candidate,{'catalogue_identity':record})
        self.assertEqual((result['status'],result['status_color'],result['evidence_score']),('COMPLETED_CONFIRMED','DARK_GREEN',100))
        payload=json.loads(result['analysis_sources_json']);self.assertFalse(payload['researchEligible']);self.assertFalse(payload['reviewRequired'])
        candidate['best_period']=20
        result=integrate(base,candidate,{'catalogue_identity':record})
        self.assertNotEqual(result['status'],'COMPLETED_CONFIRMED')

if __name__=='__main__':unittest.main()
