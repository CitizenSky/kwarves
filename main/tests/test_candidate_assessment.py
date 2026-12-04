"""Behavioural controls for incomplete and suspicious planet-candidate evidence."""
import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from candidate_assessment import assess_candidate


def signal(secondary=0,events=None):
    return {'evidence_score':100,'score_components':{'signal':30,'repeated_events':15,'native_data':10,'sap_pdc':10,'odd_even':15,'secondary':10,'depth_consistency':10},
            'secondary_search':[{'snr':secondary}], 'events':events or []}


class CandidateAssessmentTest(unittest.TestCase):
    def test_perfect_local_signal_cannot_pass_unperformed_validation(self):
        a=assess_candidate(signal())
        self.assertEqual(a['localSignalScore'],100)
        self.assertEqual(a['score'],60)
        self.assertEqual(a['validationPoints'],0)
        self.assertEqual(a['status'],'VALIDATION_PENDING')

    def test_tic_20153532_secondary_hint_reduces_overall_rating(self):
        a=assess_candidate(signal(5.540953957184548))
        self.assertEqual(a['score'],57)
        self.assertEqual(a['screenedSignalScore'],95)
        self.assertIn('SECONDARY_DIP_REQUIRES_REVIEW',a['reviewFlags'])

    def test_strong_secondary_never_receives_more_credit_than_weak_hint(self):
        self.assertLess(assess_candidate(signal(8))['score'],assess_candidate(signal(5))['score'])

    def test_single_sector_or_one_event_per_sector_is_not_replication(self):
        for sectors in ([80]*15,[80,81]):
            events=[{'sector':s,'status':'MEASURED','snr':5} for s in sectors]
            self.assertEqual(assess_candidate(signal(events=events))['validationPoints'],0)

    def test_replication_requires_two_detected_events_in_each_sector(self):
        events=[{'sector':s,'status':'MEASURED','snr':5} for s in [80,80,81,81]]
        a=assess_candidate(signal(events=events));self.assertEqual(a['score'],70)
        events[-1]['snr']=1
        self.assertEqual(assess_candidate(signal(events=events))['score'],60)

    def test_long_period_needs_three_events_in_two_sectors(self):
        # a 30-d planet fits at most one or two transits into a 27-d sector
        long = lambda sectors: {**signal(events=[{'sector':s,'status':'MEASURED','snr':5} for s in sectors]),'search':{'period':30.0}}
        a=assess_candidate(long([80,81,95]))
        self.assertEqual(a['validations']['sector_repeatability']['status'],'PASS')
        self.assertEqual(a['validations']['sector_repeatability']['rule'],'LONG_PERIOD_3_EVENTS_2_SECTORS')
        self.assertEqual(a['score'],70)
        self.assertEqual(assess_candidate(long([80,81]))['validationPoints'],0)       # two events are not enough
        self.assertEqual(assess_candidate(long([80,80,80]))['validationPoints'],0)    # one sector is not repetition
        short={**long([80,81,95]),'search':{'period':5.0}}                              # short periods keep the old rule
        self.assertEqual(assess_candidate(short)['validationPoints'],0)

    def test_legacy_passes_cannot_supply_new_validation_credit(self):
        m={**signal(),'blend_check':'PASS','morphology':'U_SHAPE','activity_status':'PASS','catalogueStatus':'CONFIRMED_PLANET'}
        self.assertEqual(assess_candidate(m)['validationPoints'],0)

if __name__=='__main__':unittest.main()
