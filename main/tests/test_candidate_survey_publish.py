import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import publish_survey_detections as pub  # noqa: E402

STAR = {"tic": 900000001, "ra": 10.0, "dec": -5.0, "distanceLy": 80.0, "tmag": 9.1, "teff": 4600.0,
        "logg": 4.6, "rstar": 0.72, "mstar": 0.74, "gaiaDr3": "1"}


def signal(status, period, snr, radius=1.4):
    return {"status": status, "period": period, "epoch": 1500.0, "duration": 0.12, "depth": 3e-4,
            "depthError": 3e-5, "snr": snr, "sde": 12.0, "coveredEvents": 6, "detectedEvents": 5,
            "planetRadiusEarth": radius, "insolationEarth": 2.0, "oddEven": "CONSISTENT",
            "secondary": "NONE", "depthStability": "STABLE", "sapPdc": "CONSISTENT", "flags": [],
            "evidenceScore": 70, "events": [{"time": 1500.0, "sector": 10, "snr": 4.0}]}


class PublishSurveyDetections(unittest.TestCase):
    def payload(self):
        periodic = {"star": STAR, "tic": STAR["tic"], "version": "1.1.0", "status": "CANDIDATE",
                    "sectors": [10, 37], "providers": ["SPOC"], "flags": [],
                    "signals": [signal("REVIEW", 3.1, 20.0, 9.0), signal("CANDIDATE", 41.0, 9.0)],
                    "singleTransit": {"status": "NO_EVENT", "flags": [], "period": None, "hz": None}}
        single = {"star": {**STAR, "tic": 900000002, "distanceLy": 40.0}, "tic": 900000002, "status": "SINGLE_TRANSIT_CANDIDATE",
                  "sectors": [12], "providers": ["QLP"], "flags": [], "signals": [],
                  "singleTransit": {"status": "SINGLE_TRANSIT", "flags": [], "period": {"lowDays": 30.0, "highDays": 400.0},
                                    "hz": {"optimistic": 0.4}, "leadEvent": {"time": 1700.0, "depth": 6e-4, "durationDays": 0.3,
                                                                              "snr": 9.0, "planetRadiusEarth": 1.9, "sector": 12}}}
        known = {"star": {**STAR, "tic": 25}, "tic": 25, "status": "CANDIDATE", "signals": [signal("CANDIDATE", 5.0, 30.0)]}
        return {"version": "1.1.0", "generated": "2026-12-03T00:00:00+00:00", "progress": {"DONE": 3},
                "detections": [periodic, single, known]}

    def test_entries_use_the_candidate_signal_and_skip_matrix_candidates(self):
        result = pub.build(self.payload(), known={25})
        self.assertEqual(result["skippedKnownCandidates"], 1)
        self.assertEqual([e["tic"] for e in result["detections"]], [900000001, 900000002])  # candidate first
        periodic, single = result["detections"]
        self.assertEqual(periodic["signal"]["period"], 41.0)          # CANDIDATE wins over a stronger REVIEW
        self.assertEqual(len(periodic["signals"]), 2)
        self.assertNotIn("events", periodic["signal"])
        self.assertEqual(periodic["evidencePoints"], 0)
        self.assertIn(periodic["hz"], {"ZU_HEISS", "OPT_HZ_INNEN", "KONSERVATIVE_HZ", "OPT_HZ_AUSSEN", "ZU_KALT"})
        self.assertEqual(periodic["earthSimilarity"]["periodDays"], 41.0)
        self.assertEqual(single["hz"], "UNKNOWN")                       # no period guess for a single transit
        self.assertIsNone(single["signal"])
        self.assertEqual(single["singleTransit"]["leadEvent"]["planetRadiusEarth"], 1.9)
        self.assertEqual(result["counts"], {"CANDIDATE": 1, "SINGLE_TRANSIT_CANDIDATE": 1})

    def native(self, **changes):
        record = {"status": "COMPLETE", "coreSha256": "core", "policySha256": "policy", "evidenceScore": 85, "reviewFlags": [],
                  "hypothesis": {"period": 41.0, "epoch": 1500.0, "duration": 0.12}, "availableSectors": [10, 37]}
        return {**record, **changes}

    def test_native_reassessment_gives_evidence_points_and_matrix_rank(self):
        result = pub.build(self.payload(), {25}, {900000001: self.native()}, "core", [99.0, 90.0, 85.0, 40.0], "policy")
        periodic = result["detections"][0]
        self.assertEqual(periodic["evidencePoints"], 85)
        self.assertEqual(periodic["nativeAssessment"]["publishStatus"], "CURRENT")
        self.assertEqual((periodic["nativeAssessment"]["matrixRank"], periodic["nativeAssessment"]["matrixCandidates"]), (3, 4))
        self.assertEqual(result["nativeAssessed"], 1)
        self.assertEqual(result["detections"][1]["nativeAssessment"], None)   # single transit: nothing to assess

    def test_no_points_for_an_outdated_core_a_changed_signal_or_missing_products(self):
        cases = {"OUTDATED_CORE": (self.native(coreSha256="old"), "core"),
                 "OUTDATED_CORE ": (self.native(policySha256="old-policy"), "core"),
                 "OUTDATED_SIGNAL": (self.native(hypothesis={"period": 41.5, "epoch": 1500.0, "duration": 0.12}), "core"),
                 "NO_NATIVE_PRODUCTS": (self.native(status="NO_NATIVE_PRODUCTS", evidenceScore=None), "core")}
        for expected, (record, core) in cases.items():
            periodic = pub.build(self.payload(), {25}, {900000001: record}, core, [50.0], "policy")["detections"][0]
            self.assertEqual((periodic["evidencePoints"], periodic["nativeAssessment"]["publishStatus"]), (0, expected.strip()))

    def test_missing_export_publishes_an_empty_list(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "survey-detections.json"
            self.assertEqual(pub.main(["--input", str(Path(folder) / "none.json"), "--output", str(out),
                                       "--summary", str(Path(folder) / "none.json")]), 0)
            data = json.loads(out.read_text())
        self.assertEqual((data["detections"], data["counts"]), ([], {}))

    def test_gaia_dr4_and_archive_rvs_are_attached_and_unchecked_stars_say_so(self):
        summary = {"status": "NSS_SOLUTION_REPORTED", "source_id": "7", "ruwe": 1.1, "nss_solutions": [{"table": "nss_two_body_orbit", "period_days": 41.02}],
                   "nss_tables": ["nss_two_body_orbit"], "planet_candidates": [], "context": {}}
        context = {"gaiaDr4": {"900000001": {"checkedAtUtc": "2026-12-04T00:00:00+00:00", "summary": summary}},
                   "daceRv": {"900000001": {"checkedAtUtc": "2026-12-04T00:00:00+00:00", "record": None}}}
        result = pub.build(self.payload(), {25}, context=context)
        periodic, single = result["detections"]
        self.assertEqual(periodic["gaiaDr4"]["status"], "NSS_SOLUTION_REPORTED")
        self.assertEqual(periodic["gaiaReleaseComparison"]["companionOrbitPeriodMatch"]["factor"], 1.0)  # orbit = transit period
        self.assertEqual(periodic["daceRv"], {"status": "NO_PUBLIC_DACE_DATA", "evidencePoints": 0})
        self.assertEqual(periodic["evidencePoints"], 0)                     # context never adds points
        self.assertEqual((single["gaiaDr4"], single["gaiaReleaseComparison"], single["daceRv"]), (None, None, None))


if __name__ == "__main__":
    unittest.main()
