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
