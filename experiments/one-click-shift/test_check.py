"""Boundary, reversal, paired comparison and grouping checks."""

import contextlib
import io
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check


class Shift(unittest.TestCase):
    def test_first_pair_per_run(self):
        t = np.r_[48 + np.arange(48) * .5, 80 + np.arange(100) * .25,
                  110 + np.arange(49) * 1.5]
        short, wear, kept = check.pairs(t, (0, 230), set(range(230)))
        self.assertEqual((short, wear, [r for r, _, _ in kept]), (1, 0, [49, 149]))
        np.testing.assert_array_equal(kept[0][2], t[48:97])

    def test_no_sliding_past_wear_boundary(self):
        t = 47.5 + np.arange(52) * .5
        self.assertEqual(check.pairs(t, (0, 121), set(range(121))), (0, 1, []))
        self.assertEqual(check.pairs(t[1:], (0, 119), set(range(121))), (0, 1, []))
        self.assertTrue(check.pairs(t[1:], (0, 120), set(range(121)))[2][0][1])

    def test_position_includes_right_endpoint(self):
        t = 48.6 + np.arange(49) * .5
        self.assertTrue(check.pairs(t, (0, 121), set(range(31, 91)))[2][0][1])
        for missing in (31, 60, 90):
            clear = set(range(31, 91)) - {missing}
            self.assertFalse(check.pairs(t, (0, 121), clear)[2][0][1])

    def test_reflection_direction_at_each_rate(self):
        t = 50 + np.cumsum(np.linspace(.3, .8, 49))
        diff = np.random.default_rng(81).normal(size=(1500, 3))
        for rate in (10, 12.5):
            got = check.scores(diff, rate, t)
            for i in (0, 1):
                x = t[i:i + 48]
                # The common comparison translates each local reversal by one edge gap.
                local = x[0] + x[-1] - x[::-1]
                fixed = t[0] + t[-1] - x[::-1]
                expected = [np.sum(check.vector(diff, z, rate)[0] ** 2)
                            for z in (x, x - 17, x + 17, local, fixed)]
                np.testing.assert_allclose(got[i], expected, rtol=0, atol=1e-12)

    def test_directions_and_paired_counts(self):
        passed = [2, 1, 1, 1, 1]
        missed = [2, 1, 1, 3, 1]
        tied = [2, 1, 1, 2, 2]
        shifted = [2, 2, 1, 1, 1]
        for a, b, flags in (
            (missed, passed, "pass2 gain revGain separate onlyR"),
            (passed, missed, "pass1 loss revLoss separate onlyR"),
            (passed, tied, "pass1 loss separate common both"),
            (shifted, tied, "neither"),
            (missed, tied, "common onlyF"),
        ):
            row = check.metrics(np.array([a, b]))
            result = dict(zip(check.LABELS, row, strict=True))
            self.assertEqual({k for k in check.LABELS[:check.NCOUNTS] if result[k]}, set(flags.split()))

    def test_equal_tag_weights_and_unknown(self):
        tags = {"one": np.array([.2]), "two": np.array([.6]), "x": np.array([1.])}
        groups = check.grouped(tags, lambda t: None if t == "x" else 5987)
        self.assertEqual(list(groups), [5987])
        self.assertAlmostEqual(groups[5987][0], .4)

    def test_minimum_majority_and_omission(self):
        def passes(diffs):
            groups = {}
            for i, d in enumerate(diffs):
                row = np.zeros(len(check.LABELS))
                row[check.LABELS.index("separate")] = .5 + d
                row[check.LABELS.index("common")] = .5
                groups[i] = row
            with contextlib.redirect_stdout(io.StringIO()):
                return check.contrast(groups, 4)
        self.assertTrue(passes([.1, .1, .1, -.1]))
        self.assertFalse(passes([.1, .1, .1]))
        self.assertFalse(passes([.1, .1, 0, 0]))
        self.assertFalse(passes([.5, .125, .125, -.25]))


if __name__ == "__main__":
    unittest.main()
