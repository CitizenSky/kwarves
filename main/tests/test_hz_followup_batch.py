from pathlib import Path
import sys,unittest,subprocess,tempfile,json
from unittest.mock import patch
import numpy as np
import io
from astropy.table import Table,MaskedColumn
from astropy.io.votable import from_table,writeto
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'special'))
from hz_followup_batch import expected_centres,aperture_masks,cube_photometry,difference_fit,classify,target_coordinate,bounded_native_comparisons
from hz_catalogue_followup import parse_votable

class HzFollowupBatchTest(unittest.TestCase):
 def test_timed_out_archive_process_cannot_reuse_an_old_success_file(self):
  with tempfile.TemporaryDirectory() as d:
   directory=Path(d);(directory/'native_results.json').write_text(json.dumps({'measurements':['old'],'products':[]}))
   with patch('hz_followup_batch.subprocess.run',side_effect=subprocess.TimeoutExpired('archive',240)):
    with self.assertRaises(subprocess.TimeoutExpired):bounded_native_comparisons({},directory,[])
 def test_current_dr3_coordinates_replace_legacy_cached_position_and_propagate_motion(self):
  target={'dashboard':{'raDeg':10.,'decDeg':20.},'gaia_metrics':{'ra_deg':30.,'dec_deg':40.,'pmra_masyr':4000.,'pmdec_masyr':3000.,'parallax_mas':285.}}
  self.assertAlmostEqual(target_coordinate(target).ra.deg,30.)
  sky=target_coordinate(target,2458849.5-2457000.)
  self.assertGreater(sky.ra.deg,30.005)
  self.assertGreater(sky.dec.deg,40.003)
 def test_failed_or_truncated_tap_table_cannot_be_used_as_an_empty_success(self):
  for status in ['ERROR','OVERFLOW']:
   with self.assertRaisesRegex(RuntimeError,'not complete'):
    parse_votable(f'<VOTABLE><RESOURCE><INFO name="QUERY_STATUS" value="{status}">bad</INFO></RESOURCE></VOTABLE>'.encode())
 def test_scalar_nss_parameters_survive_vector_columns_and_masked_first_rows(self):
  table=Table({'source_id':np.array([2145277550935525760,2145277550935525760],dtype=np.int64),
               'period':MaskedColumn([32.26,5.977],mask=[True,False]),'covariance':np.array([[1.,2.],[3.,4.]])})
  stream=io.BytesIO();writeto(from_table(table),stream)
  rows=parse_votable(stream.getvalue())
  self.assertEqual(rows[1]['source_id'],'2145277550935525760')
  self.assertEqual(float(rows[1]['period']),5.977)
  self.assertNotIn('covariance',rows[1])
 def test_expected_times_include_partial_edge_events_but_not_empty_gaps(self):
  self.assertEqual(expected_centres(0,2,10,1,.2),[1])
  self.assertEqual(expected_centres(2,8,10,1,.2),[])
  self.assertEqual(expected_centres(1.05,2,10,1,.2),[1])
  self.assertEqual(expected_centres(0,2,0,1,.2),[])
 def test_aperture_background_and_missing_pixels_do_not_create_zero_flux_dips(self):
  cube=np.full((3,7,7),10.);cube[:,3,3]+=100
  masks,bg=aperture_masks((7,7),3,3)
  raw,corrected=cube_photometry(cube,masks['r1'],bg)
  np.testing.assert_allclose(corrected,100)
  cube[1,3,3]=np.nan
  self.assertTrue(np.isnan(cube_photometry(cube,masks['r1'],bg)[1][1]))
 def test_difference_fit_localizes_injected_source_and_preserves_signed_depth(self):
  t=np.arange(-1.2,1.2,.01);cube=np.full((len(t),7,7),100.)
  cube[:,3,3]+=200;cube[np.abs(t)<=.15,3,3]-=5
  cube+=np.random.default_rng(123).normal(0,.05,cube.shape)
  status,diff,_=difference_fit(t,cube,0,.3,3,3,20)
  self.assertEqual(status['status'],'TARGET_REGION_COMPATIBLE')
  self.assertAlmostEqual(diff[3,3],5,delta=.1)
 def test_no_pixel_data_is_explicit_and_never_a_clean_planet(self):
  result=classify([],[],[],[{'stage':'download'}])
  self.assertEqual(result['status'],'PIXEL_DATA_UNAVAILABLE')
  self.assertIn('HZ_PIXEL_PARTIAL_ARCHIVE_COVERAGE',result['review_flags'])
 def test_noisy_sap_does_not_create_a_rejection_from_a_pdc_detection(self):
  common={'status':'MEASURED','two_sided_baseline':True,'author':'SPOC','sector':1,'center_btjd':10.,'crowdsap':1.}
  rows=[{**common,'column':'pdcsap_flux','diagnostic_snr':10,'signed_depth_ppt':1.},
        {**common,'column':'sap_flux','diagnostic_snr':0,'signed_depth_ppt':0.,'depth_error_ppt':2.}]
  result=classify([],rows,[{'status':'AUDITED'}],[])
  self.assertFalse(result['native_product_disagreements'])
  rows[1]['depth_error_ppt']=.02
  self.assertTrue(classify([],rows,[{'status':'AUDITED'}],[])['native_product_disagreements'])

if __name__=='__main__':unittest.main()
