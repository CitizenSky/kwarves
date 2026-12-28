"""Older QLP products (SAP_FLUX and KSPSAP_FLUX only) are read with SAP_FLUX instead of being dropped (2026-12-19)."""
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from astropy.io import fits

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import reassess_v3 as R  # noqa: E402
import single_transit_search as S  # noqa: E402


def write(folder, name, columns, tic=7, sector=16):
    t = np.arange(1000.0, 1010.0, 600 / 86400)
    cols = [fits.Column(name="TIME", format="D", array=t), fits.Column(name="QUALITY", format="J", array=np.zeros(len(t), int))]
    rng = np.random.default_rng(1)
    for c in columns:
        cols.append(fits.Column(name=c, format="E", array=1000 + rng.normal(0, 1, len(t))))
    primary = fits.PrimaryHDU(); primary.header["TICID"] = tic; primary.header["SECTOR"] = sector
    path = Path(folder) / name
    fits.HDUList([primary, fits.BinTableHDU.from_columns(cols)]).writeto(path)
    return str(path)


class LegacyQlp(unittest.TestCase):
    def test_legacy_qlp_uses_sap_without_comparison(self):
        with tempfile.TemporaryDirectory() as d:
            path = write(d, "hlsp_qlp_tess_ffi_s0016-0000000000000007_tess_v01_llc.fits", ["SAP_FLUX", "KSPSAP_FLUX"])
            p = R.load_product(path, 7)
            self.assertTrue(p["legacy_sap_only"])
            self.assertNotIn("sap", p)
            self.assertGreater(len(p["time"]), 100)
            q = S.load_product(path, 7)
            self.assertTrue(q["legacySapOnly"])
            self.assertNotIn("sap", q)

    def test_new_qlp_and_spoc_unchanged(self):
        with tempfile.TemporaryDirectory() as d:
            qlp = R.load_product(write(d, "hlsp_qlp_tess_ffi_s0056-0000000000000007_tess_v01_llc.fits", ["SAP_FLUX", "SYS_RM_FLUX"]), 7)
            spoc = R.load_product(write(d, "tess2022-s0056-0000000000000007-0000-s_lc.fits", ["SAP_FLUX", "PDCSAP_FLUX"]), 7)
            for p in (qlp, spoc):
                self.assertFalse(p["legacy_sap_only"])
                self.assertIn("sap", p)

    def test_other_providers_without_corrected_flux_are_still_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            path = write(d, "hlsp_tars_tess_ffi_s0071-0000000000000007_tess_v01_lc.fits", ["SAP_FLUX"])
            with self.assertRaises(ValueError):
                R.load_product(path, 7)



class SurveyLegacyQlp(unittest.TestCase):
    """The survey search (survey/search.py, version 1.3) reads older QLP sectors the same way (2026-12-28: 62 % of
    the QLP files of the benchmark were rejected as 'unknown light-curve format' before)."""

    def setUp(self):
        sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "survey"))
        import search as SS
        self.S = SS

    def test_legacy_qlp_is_read_without_sap(self):
        with tempfile.TemporaryDirectory() as d:
            p = self.S.load_product(Path(write(d, "hlsp_qlp_tess_ffi_s0016-0000000000000007_tess_v01_llc.fits",
                                               ["SAP_FLUX", "KSPSAP_FLUX"])), 7)
            self.assertTrue(p["legacySapOnly"])
            self.assertNotIn("sap", p)
            self.assertEqual(p["provider"], "QLP")
            flat = self.S.flatten([p])
            self.assertNotIn("sap", flat[0])

    def test_new_qlp_and_spoc_keep_their_sap(self):
        with tempfile.TemporaryDirectory() as d:
            for name, cols in (("hlsp_qlp_tess_ffi_s0056-0000000000000007_tess_v01_llc.fits", ["SAP_FLUX", "SYS_RM_FLUX"]),
                               ("tess2022-s0056-0000000000000007-0000-s_lc.fits", ["SAP_FLUX", "PDCSAP_FLUX"])):
                p = self.S.load_product(Path(write(d, name, cols)), 7)
                self.assertIn("sap", p)
                self.assertNotIn("legacySapOnly", p)

    def test_other_products_without_corrected_flux_are_still_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                self.S.load_product(Path(write(d, "hlsp_tars_tess_ffi_s0071-0000000000000007_tess_v01_lc.fits", ["SAP_FLUX"])), 7)


if __name__ == "__main__":
    unittest.main()
