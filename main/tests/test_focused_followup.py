import csv
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest

import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'special'))
from focus_transit_candidate import measure, alias_scan
from merge_candidate_analyses import integrate
import advanced_bayesian_vetting as advanced


class FocusedFollowupTest(unittest.TestCase):
    def test_signed_depth_recovers_transit_on_sloping_baseline_and_preserves_brightening(self):
        time=np.arange(-2,2,.01)
        for depth in [.0006,-.0006]:
            flux=1+.0003*time-depth*(np.abs(time)<=.15)
            result=measure(time,flux,0,.3)
            self.assertAlmostEqual(result['signed_depth_ppt'],depth*1000,places=7)
            self.assertTrue(result['two_sided_baseline'])

    def test_edge_measurement_does_not_claim_two_sided_coverage(self):
        time=np.arange(0,1,.01);flux=1-.0006*(time<=.15)
        result=measure(time,flux,0,.3)
        self.assertFalse(result['two_sided_baseline'])
        self.assertLess(result['transit_sampling_fraction'],.6)
        self.assertEqual(measure(time+10,flux,0,.3)['status'],'INSUFFICIENT_COVERAGE')

    def test_two_events_in_sparse_data_do_not_determine_unique_period(self):
        time=np.r_[np.arange(-1,1,.01),np.arange(79,81,.01)]
        flux=np.ones_like(time)
        rows=alias_scan(time,flux,[0,80],.2,max_cycles=8)
        self.assertEqual([r['period_days'] for r in rows],[80,40,80/3,20,16,80/6,80/7,10])
        self.assertTrue(all(r['status']=='NOT_EXCLUDED_BY_SAMPLING' for r in rows))

    def test_explicit_gp_target_overrides_recommendation_without_changing_batch_filter(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'target.csv'
            fields=['TIC','candidate_id','period','epoch','duration','depth','evidence_score','evidence_class','hz_class','bayes_recommended']
            with path.open('w') as f:
                writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader()
                writer.writerow(dict(zip(fields,[229902009,1913,94.5,2031.47,.265,.00058,63,'NEEDS_MORE_TESS_DATA','KONSERVATIVE_HZ',0])))
            self.assertEqual(advanced.load_candidates_from_csv(path,SimpleNamespace(tic=None,max_candidates=None)),[])
            chosen=advanced.load_candidates_from_csv(path,SimpleNamespace(tic=[229902009],max_candidates=None))
            self.assertEqual([c.tic for c in chosen],[229902009])

    def test_focused_risk_is_integrated_and_old_period_is_excluded(self):
        candidate={'id':1,'TIC':123,'best_period':10.,'transit_time':100.,'duration':.2}
        base={'status':'SPC','status_color':'GREEN','extended_class':'SPC_STRONG','evidence_score':96,'decision_reason':'Core','next_step':'Wait'}
        record={'data':{'TIC':123,'period':10,'epoch':100,'duration':.2,'status':'FOCUSED_REVIEW','summary':{
            'review_flags':['FOCUS_SIGNAL_NOT_REPRODUCED_IN_SAP_QLP'],'interpretation_de':'Original signal not reproduced','next_step_de':'Resolve product mismatch'}},'path':'report.json','timestamp':'2026-11-28T23:00:00'}
        result=integrate(base,candidate,{'focused_followup':record})
        self.assertEqual((result['status_color'],result['evidence_score']),('YELLOW',96))
        self.assertEqual(result['next_step'],'Resolve product mismatch')
        self.assertEqual(result['sap_pdcsap_match'],'MISMATCH')
        record['data']['period']=11
        result=integrate(base,candidate,{'focused_followup':record})
        self.assertEqual(result['status_color'],'GREEN')
        self.assertEqual(json.loads(result['analysis_sources_json'])['sources']['focused_followup']['status'],'STALE')

if __name__=='__main__':unittest.main()
