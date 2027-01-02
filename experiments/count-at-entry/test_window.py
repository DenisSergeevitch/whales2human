"""Small cases with known optima and independent enumeration of every interval."""
from fractions import Fraction as F
from math import log2
from pathlib import Path
from random import Random
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import window as m


class Window(unittest.TestCase):
    def test_age_and_line(self):
        # B at 20, L at 7. Only age 2 wins the short window, using line 8.
        clicks = [(7,1,4), (10,3,3), (18,5,5), (18,8,4), (20,9,4), (21,1,2)]
        picks = m.options(clicks, 7, 20, 4, F(1,5))
        self.assertEqual(picks, [(2,5),(10,0)])
        rows = [("a",1,picks)]
        self.assertEqual(m.summary(rows, 0, 2, F(1,4)), (1,1,1,1))
        self.assertEqual(m.summary(rows, 2, 10, F(1,2)), (1,1,0,-1))
        self.assertEqual(m.summary(rows, 2, 2, 1), (1,0,0,0))

    def test_clip_and_left(self):
        clicks = [(1,1,1), (2,1,2), (3,1,3), (4,1,4), (5,1,5)]
        self.assertEqual(m.options(clicks, 4, 6, 5, F(1,2)), [(1,2)])
        self.assertEqual(m.options([(1,1,1)], 0, 5, 3, F(1,3)), [(4,3)])
        self.assertEqual(m.options([(1,1,15)], 0, 5, 8, F(1,4)), [(4,4)])

    def test_partial_history_at_onset(self):
        def row(role, onset, gaps):
            fields = dict(Tag="sw106a", REC="s", TsTo=onset, Focal=role, nClicks=len(gaps)+1)
            fields.update({f"ICI{i}":g for i,g in enumerate(gaps, 1)})
            return fields

        # B starts at 4. Only three of the older B's five marks are visible.
        # The A mark at 3.5 is eligible. Its continuation at 4.5 is hidden.
        rows = [row("1.0", 0, [1,1,6,1]), row("0.0", "3.5", [1]), row("1.0", 4, [1,1])]
        with patch.object(m, "read", side_effect=[[], rows]):
            result = list(m.sample(None, "retag"))
        self.assertEqual(result, [("106",4,[(F(1,2),F(14,9))])])

    def test_simultaneous_penalty(self):
        self.assertEqual(m.sweep([[],[(0,10),(0,-4)]], {10:10,-4:-4}), (6,0,1))

    def test_need_both_boundaries(self):
        # Only windows discarding both the newest and oldest mark can gain 10.
        events = [[],[(0,1)],[(1,10)],[(0,-100)]]
        self.assertEqual(m.sweep(events, {1:1,10:10,-100:-100}), (10,1,2))

    def test_against_direct_windows(self):
        rand = Random(4912)
        for _ in range(200):
            rows = [("day", i, [(d, rand.randint(-4, 7))
                     for d in sorted(rand.sample(range(1,10), rand.randrange(6)))])
                    for i in range(8)]
            ages, events = m.batches(rows)
            values = {key:key[0] for group in events for _,key in group}
            best, i, j = m.sweep(events, values)
            def total(a, b):
                return sum(next((v for d,v in picks if a < d <= b), 0) for _,_,picks in rows)
            self.assertLessEqual(i, j)
            self.assertEqual(best, total(ages[i], ages[j]))
            self.assertEqual(best, max(total(a,b) for a in range(10) for b in range(a,10)))

    def test_all_misses_and_empty(self):
        for picks in ([], [(1,F(0))]):
            (low,*_), high, _, _ = m.bound([("d",1,picks)])
            self.assertEqual(low, 0)
            self.assertLessEqual(high, m.SCALE//10000)

    def test_equal_dates_with_abstention(self):
        # One hit and one abstention on one day, nine misses on the other.
        rows = [("a",1,[(2,F(7))]), ("a",2,[])] + [("b",i,[(2,F(0))]) for i in range(9)]
        w = F(2,9)  # d/dw [log(1+6w)/4 + log(1-w)/2] = 0
        exact = log2(1+6*w)/4 + log2(1-w)/2
        self.assertAlmostEqual(m.summary(rows, 0, 2, w)[-1], exact)
        self.assertEqual(m.summary(rows, 0, 2, 1)[-1], -float("inf"))
        (lo,a,b,chosen), hi, _, _ = m.bound(rows)
        self.assertLessEqual(lo/m.SCALE, exact)
        self.assertGreaterEqual(hi/m.SCALE, exact)
        self.assertLessEqual(hi-lo, m.SCALE//10000)
        self.assertAlmostEqual(lo/m.SCALE, m.summary(rows,a,b,chosen)[-1], places=9)

    def test_both_sides_of_target(self):
        result = lambda r: m.bound([("a",1,[(1,r)])])
        self.assertLess(result(F(101,100))[1]*50, m.SCALE)
        self.assertGreater(result(F(102,100))[0][0]*50, m.SCALE)

    def test_endpoint_and_tangent_sign(self):
        (lo,*_), hi, _, _ = m.bound([("a",1,[(1,F(4))])])
        self.assertLessEqual(lo, 2*m.SCALE)
        self.assertGreaterEqual(hi, 2*m.SCALE)
        self.assertLessEqual(hi-lo, m.SCALE//10000)
        for r in (F(0),F(4,3),F(28)):
            floor, left, right = m.limits((r, 3), F(3,4), F(1,4))
            mid = log2(float(1 + (r-1)*F(3,4)))/3
            self.assertLessEqual(floor/m.SCALE, mid+1e-15)
            self.assertLess(mid-floor/m.SCALE, 1.01e-12)
            for i in range(20):
                w = .5 + i/40
                line = (left*(20-i)+right*i)/(20*m.SCALE)
                self.assertLessEqual(log2(1+float(r-1)*w)/3, line+1e-15)


if __name__ == "__main__":
    unittest.main()
