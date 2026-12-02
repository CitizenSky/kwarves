"""PLATO Input Catalogue context: flags follow the LOPS2PIC2.2.0.1 data definition; no evidence points."""
from pathlib import Path
import sys, unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'special'))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from publish_plato_pic import review_hints  # noqa: E402
from plato_pic import NSS_BITS, PLANET_BITS, decode, earth_transit_snr, plato_record, separation_deg  # noqa: E402


class PlatoPicTest(unittest.TestCase):
    ROW = {'PICname': 'PIC 1', 'StarName': 'Gaia DR3 42', 'Radius': '0.62', 'BOLnCameraObsNCAM_T': '6',
           'BOLrandomSysNSRNCAM_T': '113.4', 'PlatoMagNCAM': '11.33', 'PICmainSourceFlagBOL': '5',
           'tPICsourceFlagNCAM_BOL': '36', 'NSSFlag': '0', 'tPICplanetFlag': '0', 'qualityFlag': '512'}

    def test_bit_masks(self):
        self.assertEqual(decode('25', NSS_BITS), ['NSS', 'ASTROMETRIC_BINARY', 'SPECTROSCOPIC_BINARY'])
        self.assertEqual(decode('12', PLANET_BITS), ['CONFIRMED_RV', 'CANDIDATE_RV'])
        self.assertEqual(decode('', NSS_BITS), [])

    def test_earth_snr_uses_system_level_noise(self):
        # 1 R_earth on 0.62 R_sun: about 218 ppm; NSR is already system level, so no camera rescaling
        self.assertAlmostEqual(earth_transit_snr(0.62, 113.4), 218.4 / 113.4 * 30 ** 0.5, delta=0.2)
        self.assertIsNone(earth_transit_snr(None, 100.0))

    def test_records(self):
        record = plato_record(self.ROW, ra=95.31, dec=-47.89)
        self.assertEqual(record['status'], 'OBSERVED_IN_LOPS2')
        self.assertEqual(record['samples'], ['P5', 'PRIME_SAMPLE', 'tPIC'])
        self.assertTrue(record['earthDetectable'])
        self.assertFalse(record['binaryFlag'])
        self.assertLess(record['separationFromLops2CentreDeg'], 0.1)
        self.assertEqual(record['evidencePoints'], 0)
        gap = plato_record({**self.ROW, 'BOLnCameraObsNCAM_T': '0'})
        self.assertEqual(gap['status'], 'IN_PIC_CAMERA_GAP')
        self.assertIsNone(gap['earthTransitSnr'])
        self.assertEqual(plato_record(None)['status'], 'NOT_IN_PIC')
        self.assertTrue(plato_record({**self.ROW, 'NSSFlag': '5'})['binaryFlag'])

    def test_separation(self):
        self.assertAlmostEqual(separation_deg(95.310417, -47.886944), 0.0, places=6)
        self.assertAlmostEqual(separation_deg(95.310417, -37.886944), 10.0, places=6)

    def test_review_hints(self):
        record = plato_record({**self.ROW, 'NSSFlag': '19', 'qualityFlag': '36', 'tPICplanetFlag': '128',
                               'fgPICcPICvariabilityFlag': '1', 'Radius': '0.70'})
        codes = [h['code'] for h in review_hints(record, {'catalogueStatus': 'NO_MATCH'}, {'starRadius': 0.62, 'radius': 1.9})]
        self.assertEqual(codes, ['PIC_WIDE_BINARY_DILUTION', 'PIC_ORBIT_BINARY', 'PIC_GAIA_BLEND_OR_QUALITY', 'PIC_VARIABLE',
                                 'PIC_KNOWN_PLANET_NOT_IN_OUR_CATALOGUE', 'PIC_STELLAR_RADIUS_DIFFERS'])
        self.assertEqual(review_hints(plato_record(None), {}, {}), [])
        self.assertEqual(review_hints(plato_record(self.ROW), {}, {'starRadius': 0.62}), [])


if __name__ == '__main__':
    unittest.main()
