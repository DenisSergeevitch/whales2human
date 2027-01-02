"""Small offline checks for masks, weighting and the finite bootstrap."""
import itertools
import math
import sys
import unittest
from fractions import Fraction
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import FS, LONG, SHORT, guards
from summary import HOUR, contrast, interval


class AuditChecks(unittest.TestCase):
    def test_circular_seams(self):
        # Include coincident seams, overlap, clipping and both shifts > length.
        for n in [LONG-SHORT, LONG-SHORT+100, SHORT-1, SHORT+1, 13*FS, 90*FS]:
            regions = guards(n)
            if len(regions) > 1:
                self.assertLess(regions[0][1], regions[1][0])
            for s in (SHORT % n, LONG % n):
                for i in (s-84001, s-84000, s, s+83999, s+84000):
                    expected = 0 <= i < n and any(-84000 <= i-k % n < 84000 for k in (SHORT, LONG))
                    self.assertEqual(any(a <= i < b for a, b in regions), expected)

    def test_exact_interval(self):
        for values in [[-2, 0, 3, 3], [1], [4, 4, 4], [-7, 0, 0, 0, 1]]:
            data = list(map(Fraction, values))
            direct = sorted(mean(x) for x in itertools.product(data, repeat=len(data)))
            bounds = tuple(direct[math.ceil(p*len(direct)/40)-1] for p in [1, 39])
            self.assertEqual(interval(data), bounds)

    def test_equal_dates_and_empty_denominator(self):
        dates = {
            "a": dict(exposed=HOUR, O=10, SS=1, SL=2, LS=0, LL=5),
            "b": dict(exposed=2*HOUR, O=0, SS=4, SL=4, LS=4, LL=0),
        }
        self.assertEqual(contrast(dates, "hour", ()), (2, 2, 1.5, .5, -1, 2))
        self.assertEqual(contrast(dates, "original", ()), (1, 30, 10, 20, 20, 20))
        self.assertEqual(contrast(dates, "hour", ("a",)), (1, 1, 2, -1, -1, -1))


if __name__ == "__main__":
    unittest.main()
