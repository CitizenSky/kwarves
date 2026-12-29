"""Benchmark entry for the eclipsing-binary morphology check; the code lives in main/morphology_check.py
(the same module the production validation uses, so benchmark and production cannot drift apart)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "main"))
from morphology_check import check, classify, fit_shape, t14_max_central, trapezoid  # noqa: E402,F401
