import sys,unittest,tempfile,json
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'special'))
from hz_deep_followup import prf_stamp,bracket,pixel_difference,source_fit,trapezoid,period_windows,sensitivity,select_anchor,prf_grid
from finalize_hz_deep_followup import finalize

class DeepHzTest(unittest.TestCase):
 def test_photometry_kernels_do_not_get_mixed_into_the_commissioning_prf_grid(self):
  html='<a href="tess2019107181901-prf-4-2-row0001-col0045.fits">a</a><a href="tess-prf-phot-4-2-row0256-col0768.fits">b</a>'
  self.assertEqual(list(prf_grid(html)),[(1,45)])
 def test_stronger_partial_event_cannot_replace_the_fully_sampled_anchor(self):
  common={'aperture':'r1.5','variant':'background_subtracted','processing':'masked_flatten_2d','status':'MEASURED','two_sided_baseline':True}
  partial={**common,'transit_sampling_fraction':.45,'diagnostic_snr':10.,'sector':6}
  full={**common,'transit_sampling_fraction':.99,'diagnostic_snr':3.6,'sector':29}
  self.assertEqual(select_anchor([partial,full])['sector'],29)
  with self.assertRaises(ValueError):select_anchor([partial])
 def test_future_empty_selection_publishes_an_empty_manifest_without_inventing_results(self):
  with tempfile.TemporaryDirectory() as name:
   root=Path(name);run=root/'run';dashboard=root/'dashboard';run.mkdir();dashboard.mkdir()
   (run/'targets.json').write_text('[]')
   finalize(run,dashboard)
   self.assertEqual(json.loads((dashboard/'hz-deep-run.json').read_text())['targets'],0)
   self.assertEqual((dashboard/'hz-deep-summary.csv').read_text().strip(),'tic,source_status')
 def test_empty_or_too_short_sections_are_not_counted_as_failed_recoveries(self):
  for t in [np.array([]),np.arange(0,1,.01)]:
   self.assertEqual(sensitivity(t,np.ones(len(t)),100,50,.2,{'test':.001},1,np.random.default_rng(1),5),[])
 def test_prf_sampling_preserves_physical_pixel_scale_and_shift_direction(self):
  yy,xx=np.indices((117,117));image=np.exp(-((xx-58)**2+(yy-58)**2)/(2*9**2))
  stamp=prf_stamp(image,3.5,2.5,(7,7));y,x=np.indices(stamp.shape)
  self.assertAlmostEqual(float((stamp*x).sum()/stamp.sum()),3.5,delta=.03)
  self.assertAlmostEqual(float((stamp*y).sum()/stamp.sum()),2.5,delta=.03)
  self.assertEqual(bracket([1,513,1025],257),[(1,.5),(513,.5)])
 def test_signed_pixel_fit_recovers_dimming_not_brightening_as_positive(self):
  t=np.arange(-1.2,1.2,.01);cube=np.ones((len(t),7,7))*100
  cube[:,3,3]+=200;cube[np.abs(t)<.1,3,3]-=5
  cube+=np.random.default_rng(1).normal(0,.01,cube.shape)
  diff,error,*_=pixel_difference(t,cube,0,.2)
  self.assertAlmostEqual(diff.reshape(7,7)[3,3],5,delta=.3)
  template=np.zeros((7,7));template[3,3]=1
  chi,amplitude=source_fit(diff,error,template,np.ones((49,1)))
  self.assertAlmostEqual(amplitude,5,delta=.3)
  self.assertEqual(source_fit(-diff,error,template,np.ones((49,1)))[1],0)
 def test_missing_event_tension_is_conditional_and_edge_gaps_are_not_counted(self):
  t=np.r_[np.arange(-1.2,1.2,.01),np.arange(8.8,11.2,.01)]
  f=1+np.random.default_rng(3).normal(0,.00001,len(t));f-=.001*trapezoid(t,0,.2)
  result=period_windows([{'sector':1,'t':t,'f':f}],[10.],0,.2,.001)[0]
  self.assertEqual(result['additional_covered_events'],1)
  self.assertEqual(result['additional_detections'],0)
  self.assertEqual(result['status'],'CONDITIONAL_MISSING_EVENT_TENSION')
  cut=t<9.9
  result=period_windows([{'sector':1,'t':t[cut],'f':f[cut]}],[10.],0,.2,.001)[0]
  self.assertEqual(result['additional_covered_events'],0)
 def test_known_time_trapezoids_can_be_recovered_after_actual_detrending(self):
  t=np.arange(0,10,.01);f=1+.0001*np.sin(t)+np.random.default_rng(4).normal(0,.00001,len(t))
  rows=sensitivity(t,f,100,50,.2,{'test':.001},1,np.random.default_rng(5),5)
  self.assertEqual(len(rows),5)
  self.assertTrue(all(row['recovered'] for row in rows))

if __name__=='__main__':unittest.main()
