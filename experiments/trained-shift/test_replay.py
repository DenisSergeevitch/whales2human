"""Synthetic checks for the trained one-mark shift."""

import contextlib
import io
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import replay


class TrainedShift(unittest.TestCase):
    def test_immediate_successor_and_wear_limit(self):
        x = 50 + np.arange(48) * .5
        for gap in (.25, 1.5):
            t = np.r_[9, x, x[-1] + gap]
            found = list(replay.eligible(t, [x], t[-1] + 48))
            self.assertEqual(found[0][:2], (0, 2))
            np.testing.assert_array_equal(found[0][2], t[1:])
            self.assertFalse(list(replay.eligible(t, [x], t[-1] + 47.99)))
        for t in (x, np.r_[x, 75.01], np.r_[x, 73.6, 74]):
            self.assertFalse(list(replay.eligible(t, [x], 200)))
        with self.assertRaises(ValueError):
            list(replay.eligible(np.insert(x, 3, x[2] + .1), [x], 200))

    def test_adjacent_parent_blocks_share_one_mark(self):
        t = np.arange(97) * .5 + 51
        samples = list(replay.eligible(t, [t[:48], t[48:96]], 200))
        self.assertEqual([rank for _, rank, _ in samples], [1, 49])
        self.assertEqual(samples[0][2][-1], samples[1][2][0])

    def test_compare_both_sides_at_each_shift(self):
        t = 50 + np.cumsum(np.linspace(.3, .8, 49))
        rng = np.random.default_rng(42)
        d, w = rng.normal(size=(1500, 3)), rng.normal(size=15)
        for rate in (10, 12.5):
            y = replay.scores(d, rate, w, t)
            for start in (0, 1):
                x = t[start:start + 48]
                local = x[0] + x[-1] - x[::-1]
                common = t[0] + t[-1] - x[::-1]
                for i, offset in enumerate((0, -17, 17)):
                    expected = [replay.vector(d, z + offset, rate)[0] @ w
                                for z in (x, local, common)]
                    np.testing.assert_allclose(y[start, i], expected, rtol=0, atol=1e-11)

    def test_ties_and_strict_switches(self):
        x = np.array([[[1, 2, 1], [1, 2, 3], [2, 1, 3]],
                      [[2, 1, 1], [2, 1, 1], [2, 1, 1]]])
        got = dict(zip(replay.LABELS, replay.measures(x).T, strict=True))
        np.testing.assert_array_equal(got["F1"], [.5, 0, 0])
        np.testing.assert_array_equal(got["tieF"], [1, 0, 0])
        np.testing.assert_array_equal(got["onlyR"], [1, 0, 0])
        np.testing.assert_array_equal(got["both"], [0, 1, 0])
        np.testing.assert_array_equal(got["onlyF"], [0, 0, 1])
        np.testing.assert_array_equal(got["gainR"], [1, 1, 0])
        np.testing.assert_array_equal(replay.measures(x[::-1])[:, replay.LABELS.index("lossR")],
                                      [1, 1, 0])

    def test_other_wearers(self):
        for tag in ("sw15_100a", "sw15_100b", "sw14_114a", "sw16_134a", "sw16_103a"):
            self.assertIsNone(replay.other(tag))
        self.assertEqual(replay.other("sw14_114b"), replay.other("sw16_133a"))
        self.assertEqual(replay.other("sw16_133a"), 5987)

    def test_parent_requires_omissions_but_not_magnetic_specificity(self):
        a = np.tile([.65, .5, .5], (6, 1))
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertTrue(replay.parent_criteria(a, a))
            self.assertFalse(replay.parent_criteria(a[:-1], a[:-1]))
            a[:, 0] = [.98, .54, .54, .54, .54, .54]
            self.assertFalse(replay.parent_criteria(a, a))

    def test_empty_subset_abstains(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            replay.report([], "primary")
        self.assertIn("abstain", output.getvalue())


if __name__ == "__main__":
    unittest.main()
