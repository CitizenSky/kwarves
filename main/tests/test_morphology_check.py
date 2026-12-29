"""Morphology slot (eclipsing-binary check, confirmed on the benchmark 2026-12-29)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import morphology_check as M  # noqa: E402
import validation_checks as V  # noqa: E402

STAR = {"rstar": 0.7, "mstar": 0.7}
P = 10.0


def metrics(snr=20.0, secondary=1.0, duration=0.1):
    return {"search": {"period": P, "epoch": 0.0, "duration": duration}, "diagnostic_snr": snr,
            "secondary_search": [{"snr": secondary}]}


def shape(t14, ratio, depth):
    return {"depth": depth, "t14": t14, "t23_t14": ratio, "dx": 0.0, "bins": 100}


def test_planet_like_shape_passes_and_eb_like_fails():
    tmax = M.t14_max_central(P, 0.7, 0.7, 0.03)
    assert M.classify(shape(tmax, 0.8, 0.001), metrics(), STAR)["status"] == "PASS"
    long = M.classify(shape(2 * tmax, 0.8, 0.001), metrics(), STAR)
    assert long["status"] == "FAILED" and "DURATION_TOO_LONG_FOR_STAR" in long["reasons"]
    v = M.classify(shape(tmax, 0.05, 0.04), metrics(snr=40), STAR)
    assert v["status"] == "FAILED" and "V_SHAPED" in v["reasons"]
    assert M.classify(shape(tmax, 0.8, 0.001), metrics(secondary=8), STAR)["reasons"] == ["SECONDARY_ECLIPSE"]
    assert M.classify(shape(tmax, 0.8, 0.001), metrics(secondary=5), STAR)["status"] == "NOT_VALIDATED"
    assert M.classify(None, metrics(), STAR)["status"] == "NOT_VALIDATED"


def test_trapezoid_fit_recovers_a_box_transit():
    rng = np.random.default_rng(1)
    t = np.arange(0, 60, 2 / 1440.0)
    x = ((t + P / 2) % P) - P / 2
    f = 1 + rng.normal(0, 2e-4, len(t))
    f[np.abs(x) < 0.04] -= 2e-3
    fit = M.fit_shape([{"time": t, "flux": f}], P, 0.0, 0.08)
    assert abs(fit["depth"] - 2e-3) < 3e-4 and fit["t23_t14"] > 0.6


def test_slot_stays_not_validated_without_a_current_shape_measurement():
    record = {"status": "COMPLETE", "version": V.MEASUREMENT_VERSION, "centroid": {}, "activity": {}}
    assert V.morphology_validation(record, metrics()) is None            # old record: unchanged behaviour
    tmax = M.t14_max_central(P, 0.7, 0.7, 0.03)
    record["morphology"] = {"version": M.MORPHOLOGY_VERSION, "shape": shape(tmax, 0.8, 0.001), "star": STAR}
    v = V.morphology_validation(record, metrics())
    assert v["status"] == "PASS" and v["points"] == 10
    record["morphology"]["shape"] = shape(2 * tmax, 0.8, 0.001)
    v = V.morphology_validation(record, metrics())
    assert v["status"] == "FAILED" and v["points"] == 0 and v["flag"] == "MORPHOLOGY_EB_LIKE"


def test_old_records_are_measured_again_for_the_shape():
    target = {"hypothesis": {"period": 1.0}, "sectors": [1]}
    old = {"status": "COMPLETE", "version": V.MEASUREMENT_VERSION, "hypothesis": {"period": 1.0}, "sectors": [1]}
    assert not V.reusable(old, target)
    old["morphology"] = {"version": M.MORPHOLOGY_VERSION}
    assert V.reusable(old, target)
    assert V.reusable({**old, "status": "NO_PRODUCTS", "morphology": None}, target)
