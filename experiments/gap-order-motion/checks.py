"""Small source-free counterexamples and checks for T-4091."""

import sys
import unittest
from itertools import permutations
from pathlib import Path
from types import SimpleNamespace

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cohort import Mark, competition, contrast, covered
from model import forecast, gain, weights
from motion import Case, check_history, counts, history, movement


class Checks(unittest.TestCase):
    def test_order(self):
        grouped, switched = [.3, .3, .1, .1], [.3, .1, .3, .1]
        self.assertGreater(contrast(switched), contrast(grouped))
        self.assertAlmostEqual(np.mean([contrast(g) for g in permutations(grouped)]), 0)
        self.assertAlmostEqual(contrast(switched), contrast(np.array(switched) * 2))

    def test_motion(self):
        u = 2 * np.pi * np.arange(80) / 80
        one = np.column_stack((np.sin(3*u), u*0, u*0))
        pair = one + np.column_stack((u*0, np.cos(9*u), u*0))
        h, energy = movement(pair)
        # Disjoint Hann lobes of two equal-power frequencies.
        self.assertAlmostEqual(h - movement(one)[0], np.log(2) / np.log(16))
        self.assertAlmostEqual(energy, 0)
        q, _ = np.linalg.qr(np.random.default_rng(4).normal(size=(3, 3)))
        np.testing.assert_allclose(movement(pair @ q + 2), movement(pair), atol=1e-12)
        self.assertAlmostEqual(h, movement(pair * [-7, 7, 7])[0])

    def test_timing(self):
        def mark(t):
            return Mark(t, "091a", 1, "1", "1", (t,), (), 3.)
        self.assertFalse(covered(mark(6450)))
        self.assertTrue(covered(mark(6500)))
        self.assertTrue(competition(mark(100), [mark(100.002)])[0])
        self.assertFalse(competition(mark(100), [mark(100.0021)])[0])
        marks = [mark(t) for t in (39.9, 40, 100, 101)]
        self.assertEqual(counts(marks, 100), (np.log(2), np.log(2)))
        data = np.random.default_rng(8).normal(size=(1500, 4))
        check_history(data, 1020, marks, 100, history(data, 1020, marks, 100))

    def test_positive_and_reversed(self):
        np.testing.assert_allclose(weights(["a", "a", "b"]), [.25, .25, .5])
        for sign in (-1, 1):
            rows = []
            for i in range(36):
                e = SimpleNamespace(day=str(i // 12), b=SimpleNamespace(line=i))
                cue = float((i % 3) - 1)
                rows.append(Case(e, (.5,) * 24, cue, .5 + sign * .1 * cue))
            out = forecast(rows)
            self.assertAlmostEqual(gain(out), .96 if sign == 1 else 0)
            rows[0] = Case(rows[0].event, (.5,) * 24, -1.0, .99)
            self.assertEqual(out[0].prediction, forecast(rows)[0].prediction)


if __name__ == "__main__":
    unittest.main()
