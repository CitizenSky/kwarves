import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'special'))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from gaia_dr3_astrometry import NSS_TABLES,summarize,reflex_scale
from merge_candidate_analyses import integrate

class GaiaDr3AstrometryTest(unittest.TestCase):
    def test_official_unique_dr2_link_is_required_for_changed_source_identity(self):
        candidate={'id':1,'TIC':123,'gaia_id':'111','best_period':10.}
        base={'status':'SPC','status_color':'GREEN','extended_class':'SPC_STRONG','evidence_score':96,'decision_reason':'Core','next_step':'Review'}
        association={'method':'gaiadr3.dr2_neighbourhood','original_source_id':'111','resolved_source_id':'222',
                     'match_count':1,'ambiguous':False,'link':{'dr2_source_id':'111','dr3_source_id':'222'}}
        data={'source_id':'222','association':association,'summary':{'status':'NO_STRONG_CATALOGUE_INDICATOR'}}
        record={'data':data,'timestamp':'2000-01-01','path':'gaia.json'}
        def state():
            result=integrate(base,candidate,{'gaia_dr3':record})
            return json.loads(result['analysis_sources_json'])['sources']['gaia_dr3']['status']
        self.assertEqual(state(),'CURRENT')
        association['ambiguous']=True;self.assertEqual(state(),'STALE')
        association['ambiguous']=False;association['link']['dr3_source_id']='333';self.assertEqual(state(),'STALE')
    def fixture(self):
        row={'source_id':'1264654395913772416','ruwe':'1.122','astrometric_excess_noise':'.096','astrometric_excess_noise_sig':'16.42','duplicated_source':'False'}
        tables={name:{'status':'SUCCESS','rows':0,'data':[]} for name in NSS_TABLES}
        tables['gaia_source']={'status':'SUCCESS','rows':1,'data':[row]}
        return {'tables':tables}

    def test_significant_excess_noise_is_not_an_orbit_or_planet_detection(self):
        result=summarize(self.fixture(),'1264654395913772416')
        self.assertEqual(result['status'],'EXCESS_NOISE_WITHOUT_NSS_SOLUTION')
        self.assertTrue(result['nss_query_complete'])
        self.assertFalse(result['duplicated_source'])
        self.assertEqual(sum(result['nss_rows'].values()),0)

    def test_failed_empty_query_cannot_be_reported_as_no_orbit(self):
        query=self.fixture();query['tables']['nss_two_body_orbit']={'status':'ERROR'}
        result=summarize(query,'1264654395913772416')
        self.assertEqual(result['status'],'INCOMPLETE_NSS_CHECK')
        self.assertIsNone(result['nss_rows']['nss_two_body_orbit'])

    def test_source_identity_is_exact_and_never_rounded_through_float(self):
        with self.assertRaisesRegex(ValueError,'identity mismatch'):
            summarize(self.fixture(),'1264654395913772417')

    def test_model_scale_has_expected_units_and_mass_scaling(self):
        earth=reflex_scale(100,365.25,1,1)
        self.assertAlmostEqual(earth,.30035,places=4)
        self.assertAlmostEqual(reflex_scale(100,365.25,1,5)/earth,5,places=3)

    def test_gaia_review_survives_tess_period_change_but_not_changed_gaia_id(self):
        candidate={'id':1,'TIC':123,'gaia_id':'1264654395913772416','best_period':10.,'transit_time':100.,'duration':.2}
        base={'status':'SPC','status_color':'GREEN','extended_class':'SPC_STRONG','evidence_score':96,'decision_reason':'Core','next_step':'Review'}
        record={'data':{'TIC':123,'source_id':candidate['gaia_id'],'summary':summarize(self.fixture(),candidate['gaia_id'])},'timestamp':'2000-01-01','path':'gaia.json'}
        result=integrate(base,{**candidate,'best_period':12},{'gaia_dr3':record})
        self.assertEqual(json.loads(result['analysis_sources_json'])['sources']['gaia_dr3']['status'],'CURRENT')
        self.assertEqual(result['status_color'],'YELLOW')
        self.assertEqual(result['evidence_score'],96)
        result=integrate(base,{**candidate,'gaia_id':'other'},{'gaia_dr3':record})
        self.assertEqual(json.loads(result['analysis_sources_json'])['sources']['gaia_dr3']['status'],'STALE')
        self.assertEqual(result['status_color'],'GREEN')

if __name__=='__main__':unittest.main()
