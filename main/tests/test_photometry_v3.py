from pathlib import Path
import sys,unittest,tempfile,json
from unittest.mock import patch
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from photometry_v3 import prepare,event,assess,phase


class NativePhotometryTest(unittest.TestCase):
    def test_release_gate_rejects_results_from_a_changed_core(self):
        import quality_control
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'dashboard').mkdir();(root/'main').mkdir()
            (root/'main/photometry_v3.py').write_text('changed scientific code')
            (root/'dashboard/candidates-summary.json').write_text(json.dumps({'candidates':[{'tic':123,'nativeReassessmentVersion':'3.0.1'}]}))
            (root/'dashboard/reassessment-v3-run.json').write_text(json.dumps({'version':'3.0.1','core_sha256':'old'}))
            with patch.object(quality_control,'SCRIPTS',root):
                with self.assertRaisesRegex(ValueError,'different photometry core'):quality_control.data_checks()

    def test_deep_negative_transits_are_not_removed_and_depth_is_preserved(self):
        t=np.arange(0,20,1/720);f=1+np.random.default_rng(13).normal(0,.0002,len(t))
        inside=np.abs(phase(t,3.,.7))<.06;f[inside]-=.01
        x,y=prepare(t,f)
        self.assertEqual(len(x),len(t))
        self.assertGreater((np.median(y[~inside])-np.median(y[inside]))/.01,.9)

    def test_cadence_changes_do_not_change_the_physical_trend_window(self):
        retained=[]
        for cadence in [20/86400,120/86400]:
            t=np.arange(0,8,cadence);inside=np.abs(phase(t,2.,.5))<.05
            f=1+.001*np.sin(2*np.pi*t/8);f[inside]-=.004
            _,y=prepare(t,f);retained.append((np.median(y[~inside])-np.median(y[inside]))/.004)
        self.assertTrue(all(x>.9 for x in retained))
        self.assertLess(abs(retained[0]-retained[1]),.05)

    def test_missing_one_side_is_not_a_precise_transit_measurement(self):
        t=np.arange(0,.5,.002);f=np.ones_like(t);f[t<.05]-=.01
        self.assertEqual(event(t,f,0,.1)['status'],'INSUFFICIENT_COVERAGE')

    def test_depths_remain_signed(self):
        t=np.arange(-.5,.5,.002);f=np.ones_like(t);f[np.abs(t)<.05]+=.003
        self.assertLess(event(t,f,0,.1)['depth'],0)

    def test_one_deep_transient_does_not_replace_repeating_local_transits(self):
        t=np.arange(0,27,1/720);f=1+np.random.default_rng(41).normal(0,.0003,len(t))
        f[np.abs(phase(t,3.125,.7))<.06]-=.003
        f[np.abs(t-1.9)<.08]-=.04
        x,y=prepare(t,f)
        m=assess([{'time':x,'flux':y,'sap':y,'product':'test','sector':1}],3.125,.7,.12)
        self.assertGreaterEqual(m['detected_events'],7)
        self.assertLess(abs(m['search']['period']/3.125-1),.002)
        self.assertEqual(m['confirmation'],'NOT_A_PLANET_CONFIRMATION')


if __name__=='__main__':unittest.main()
