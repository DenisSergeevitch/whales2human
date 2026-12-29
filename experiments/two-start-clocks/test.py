"""Artificial clock and cutoff checks, including reversal and a competing mate."""

from decimal import Decimal as D
from pathlib import Path
from runpy import run_path
import unittest

model = run_path(str(Path(__file__).with_name("score.py")))


class ClockTests(unittest.TestCase):
    def test_intervals(self):
        limits = model["limits"]
        a, b = D(1300), D(1203)
        refs = [(D(300), D(200)), (D(302), D(202))]
        need, low, high, largest, smallest = limits(refs, a, b)
        self.assertEqual(need, 0)
        self.assertEqual((largest, smallest), (3, 3))
        self.assertEqual(low, 3-D(".04")-1001*D(".00005"))
        self.assertEqual(high, 6-low)
        self.assertGreater(low-2, 0)
        self.assertLess(low-5, 0)
        # Add a whole arbitrary constant to B, then swap target order.
        shifted = [(x, y+777) for x, y in refs]
        self.assertEqual(limits(shifted, a, b+777), limits(refs, a, b))
        self.assertLess(limits(refs, a+10, b)[2]+D("2.5"), 0)
        self.assertGreater(limits(refs+[(D(310), D(208))], a, b)[0], D(".9"))

    def test_future_and_competition(self):
        section, windows, match = (model[name] for name in ("section", "windows", "match"))
        a = list(map(D, "0 .51 1.15 2.45 3.25 4.12 5.2 6".split()))
        b = [v+100 for v in a]
        before = section(a, "061b", 400)
        self.assertEqual(before, section(a+[100, 399, 400, 900], "061b", 400))
        aw, bw = list(windows(before)), list(windows(b))
        self.assertEqual(match(aw, bw), (1, [(0, 0)]))
        self.assertEqual(match(aw, bw, True), (0, []))
        self.assertEqual(match(aw, list(windows(b+[v+100 for v in b]))), (2, []))


if __name__ == "__main__":
    unittest.main()
