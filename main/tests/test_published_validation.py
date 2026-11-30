import csv,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from catalogue_identity import load_catalogue_sources,identify_catalogue

class PublishedValidationTest(unittest.TestCase):
    def record(self,root,toi='493.01'):
        folder=root/'level3_externe_katalogpruefung/level3_00_externe_catalog_cache';folder.mkdir(parents=True)
        path=folder/'nasa_exoplanet_archive_toi.csv'
        with path.open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=['tid','toi','tfopwg_disp','pl_orbper']);writer.writeheader()
            writer.writerow({'tid':19025965,'toi':toi,'tfopwg_disp':'PC','pl_orbper':5.944441})
        return load_catalogue_sources(root,[19025965])[19025965]

    def test_primary_publication_closes_exact_signal_and_preserves_method(self):
        with tempfile.TemporaryDirectory() as tmp:
            r=self.record(Path(tmp))
            c={'TIC':19025965,'best_period':5.944457660820929}
            result=identify_catalogue(c,r)
            self.assertEqual(result['status'],'CONFIRMED_PLANET')
            self.assertEqual(result['planetNames'],['TOI-493 b'])
            self.assertIn('Statistisch',result['label'])
            self.assertEqual(result['validationReferences'][0]['arxiv'],'2611.20785v1')
            self.assertEqual(identify_catalogue({**c,'best_period':12},r)['status'],'HOST_ONLY')
            r['data']['entries'].append({'kind':'TOI','name':'','toi':'493.01','disposition':'FP','period':5.944441})
            self.assertEqual(identify_catalogue(c,r)['status'],'CATALOGUE_CONFLICT')

    def test_wrong_toi_identity_cannot_inherit_published_validation(self):
        with tempfile.TemporaryDirectory() as tmp:
            r=self.record(Path(tmp),toi='999.01')
            result=identify_catalogue({'TIC':19025965,'best_period':5.944441},r)
            self.assertEqual(result['status'],'TOI_CANDIDATE')
            self.assertEqual(result['validationReferences'],[])

if __name__=='__main__':unittest.main()
