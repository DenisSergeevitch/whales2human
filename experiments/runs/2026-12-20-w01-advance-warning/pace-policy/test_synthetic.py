"""Check timing availability, neighbour ties, coverage mixing and fold isolation."""
import importlib.util
import sys
import unittest
from fractions import Fraction as F
from pathlib import Path
src = Path(__file__).with_name('pace_review.py')
spec = importlib.util.spec_from_file_location('pace', src)
m = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = m
spec.loader.exec_module(m)

class CheckPolicy(unittest.TestCase):
    def test_alarm_gap_not_used_in_features(self):
        slow = [.04] * 11
        fast = slow.copy()
        slow[7] = .11
        A, B = m.traces([('one', slow, 0), ('two', fast, 0)])
        self.assertNotEqual(A[2], B[2])
        self.assertEqual(A[3][0], B[3][0])      # decision on click 9
        self.assertNotEqual(A[3][1], B[3][1])  # the previous gap is available at 10
        self.assertEqual(A[3][0][2], 280_000_000)
        later = fast.copy()
        later[-1] = .25
        C = m.traces([("c", later, 0)])[0]
        self.assertEqual(B[3][:-1], C[3][:-1])

    def test_ties_on_slot_cut(self):
        base=(35_000_000,400_000_000)
        tied=[(*base, 0), (*base, 1), (*base, 0), (*base, 0)]
        self.assertEqual(m.near(tied, *base), F(1,4))
        self.assertEqual(m.near(tied[::-1], *base), F(1,4))
        self.assertEqual(m.near([(45_000_000,500_000_000,1)], *base),F(1))
        self.assertIsNone(m.near([(45_000_001,400_000_000,1)], *base))

    def test_budget_not_a_test_constraint(self):
        calibration=[(F(1,2),F(1,4)),(F(1,3),F(3,4))]
        mixture, target, shortage = m.calibrate(calibration, F(5,8))
        self.assertEqual(mixture,[(F(1,2),F(1,2)),(F(1,3),F(1,2))])
        self.assertEqual(target,F(5,8))
        self.assertFalse(shortage)
        self.assertEqual(m.calibrate([(None,F(1))],F(1,2)), ([(None,F(1))],F(0),True))

    def test_outcome_label_of_held_call_removed(self):
        samples=m.traces([('a',[.04]*9,0),('b',[.04]*12,0),('c',[.04]*11,0)])
        a,b,c=samples
        corrupt_c=('c',20,None,c[3])
        cached=m.cached([a,b,c],[a,b,c])
        corrupt=m.cached([a,b,corrupt_c],[a,b,c])
        self.assertEqual(list(m.scorelist(c[3],cached,('c',))),list(m.scorelist(c[3],corrupt,('c',))))
        evaluation=m.cached([a,b],[c])
        self.assertEqual(list(m.scorelist(c[3],cached,('c',))),list(m.scorelist(c[3],evaluation,())))

if __name__ == '__main__':
    unittest.main()
