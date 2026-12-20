"""Synthetic boundary checks for the continuation forecast. No observations required."""
import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from next_click_mark import Clock, MS, Train, decision, predict


def trial(offset=50*MS, h=100*MS, p=100*MS, g=100*MS, role=2,
          extra=(), later=(), prior=True):
    # Offset and h locate A's click relative to B's middle click.
    b = Train("sw106a001", 2, 1, (0, p, p+g) + later)
    a = Train(b.rec, 3, role, (p+offset-h, p+offset) if prior else (p+offset,))
    rows = [b, a]
    if extra:
        rows.append(Train(b.rec, 4, 3, extra))
    clock = Clock(rows)
    return decision(b, rows, clock, clock, Counter())


class Boundaries(unittest.TestCase):
    def test_eligibility(self):
        self.assertIsNone(trial(role=1))
        self.assertIsNone(trial(prior=False))
        self.assertIsNone(trial(extra=(150*MS,)))
        self.assertIsNone(trial(h=50*MS))  # A's previous click coincides with L.
        for edge, step in [(2*MS, 1), (98*MS, -1)]:
            self.assertIsNone(trial(offset=edge))
            self.assertIsNotNone(trial(offset=edge+step))
        for limit, step in [(30*MS, -1), (300*MS, 1)]:
            self.assertIsNotNone(trial(offset=10*MS, h=limit))
            self.assertIsNone(trial(offset=10*MS, h=limit+step))
            self.assertIsNotNone(trial(offset=10*MS, p=limit, g=limit))
            self.assertIsNone(trial(offset=10*MS, p=limit, g=limit+step))
        self.assertIsNotNone(trial(g=120*MS))
        self.assertIsNone(trial(g=120*MS+1))

    def test_phase_and_pace(self):
        for delta in (-1, 0, 1):
            self.assertEqual(trial(offset=50*MS+delta).phase, -delta)
        for h, sign in [(110*MS, 1), (110*MS+1, 0), (125*MS-1, 0),
                        (125*MS, -1), (80*MS, -1), (80*MS+1, 0)]:
            self.assertEqual(trial(h=h).pace, sign)

    def test_future(self):
        # Another row starts 1 ns after R. It changes coverage but is
        # unavailable to the clean screen and both forecasts at R.
        end = trial(offset=40*MS)
        more = trial(offset=40*MS, later=(300*MS,), extra=(200*MS+1, 1200*MS))
        self.assertEqual((end.y, more.y), (0, 1))
        self.assertLess(end.coverage, 0)
        self.assertEqual(more.coverage, 1000*MS)
        self.assertEqual((end.k, more.k, end.clean, more.clean), (3, 3, True, True))
        self.assertEqual(end.x, more.x)
        train = [trial(), trial(offset=60*MS, later=(300*MS,))]
        left, right = predict(train, [end, more])
        for rule in ("position", "base", "phase", "pace"):
            self.assertEqual(left.probability(rule), right.probability(rule))


if __name__ == "__main__":
    unittest.main()
