"""A light curve without valid data points must not stop the single-transit search (2026-12-16)."""
import sys
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

MAIN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MAIN))
import single_transit_search as S  # noqa: E402


class EmptyProducts(unittest.TestCase):
    def test_empty_product_is_reported_not_used(self):
        good = {"time": np.array([1.0, 2.0, 3.0]), "sector": 1, "provider": "SPOC"}
        empty = {"time": np.array([]), "sector": 2, "provider": "SPOC"}
        with mock.patch.object(S, "load_product", side_effect=[good, empty]), \
                mock.patch.object(S, "product_rank", return_value=0):
            products, errors = S.load_products(["a.fits", "b.fits"], 7)
        self.assertEqual([p["sector"] for p in products], [1])
        self.assertEqual(errors, [{"product": "b.fits", "error": "no valid data points"}])


if __name__ == "__main__":
    unittest.main()
