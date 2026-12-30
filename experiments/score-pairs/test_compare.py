"""Small checks for matched scores, decision rules and group weights."""

import contextlib
import io
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import compare


class ScorePairs(unittest.TestCase):
    def test_projection_control(self):
        x = np.array([1., 0.])
        for y, expected in [([1, 0], 0), ([1, 1], .25), ([0, 1], .5), ([-3, 0], 1), ([0, 0], 0)]:
            self.assertAlmostEqual(compare.random_switch(x, np.array(y)), expected)

    def test_shift_both_rivals_and_keep_the_same_marks(self):
        t = 51 + np.cumsum(np.linspace(.27, .77, 49))
        d = np.random.default_rng(87).normal(size=(1450, 3))
        for rate in (10, 12.5):
            scores, _ = compare.untrained(d, rate, t)
            for i in (0, 1):
                x = t[i:i + 48]
                local = x[0] + x[-1] - x[::-1]
                common = t[0] + t[-1] - x[::-1]
                for j, offset in enumerate((0, -17, 17)):
                    expected = [np.sum(compare.vector(d, z + offset, rate)[0] ** 2)
                                for z in (x, local, common)]
                    np.testing.assert_allclose(scores[i, j], expected, atol=1e-12, rtol=0)

    def test_threshold_ties_and_shifted_opponents(self):
        # First X ties its own +17 control, second beats both shifts but ties F.
        scores = np.array([[[[4, 3, 2], [1, 0, 1], [4, 5, 6]],
                            [[4, 3, 4], [1, 0, 2], [2, 6, 5]]]])
        direct, extra = compare.decisions(scores)
        np.testing.assert_array_equal(direct[0, 0], [[1, 1], [1, .5], [0, 0]])
        np.testing.assert_array_equal(direct[0, 1, 0], [1, .5])
        np.testing.assert_array_equal(extra[0], [[0, 0], [1, 0]])

    def test_switch_table_and_half_credit(self):
        t = np.array([[0, 1], [1, 0], [1, 1], [.5, 0]])
        u = np.array([[1, 0], [0, 0], [0, 1], [1, .5]])
        result = compare.paired(t, u)
        columns = dict(zip(compare.LABELS, result.T, strict=True))
        np.testing.assert_array_equal(result[:, -4:], np.eye(4))
        np.testing.assert_array_equal(columns["gainT"], [1, 0, 0, 0])
        np.testing.assert_array_equal(columns["lossU"], [1, 0, 0, 0])
        np.testing.assert_array_equal(columns["tieT"], [0, 0, 0, 1])
        np.testing.assert_array_equal(compare.gap(result), [0, 1, -1, 0])
        self.assertEqual(columns["T1"].mean(), .625)

    def test_tags_before_groups(self):
        rows = [{"tag": tag} for tag in ("sw14_106a", "sw14_106a", "sw14_106b",
                                         "sw14_114b", "sw16_133a", "sw16_103a")]
        values = [1, 1, 0, 0, 1, 1]
        days = compare.grouped(rows, values, compare.replay.date)
        ids = compare.grouped(rows, values, compare.replay.other)
        self.assertEqual(days["sw14_106"], .5)
        self.assertEqual(ids[5987], .5)
        self.assertNotIn(None, ids)
        with self.assertRaises(ValueError):
            compare.grouped(rows, values[:-1], compare.replay.date)

    def test_majority_and_omission_are_both_required(self):
        def supported(gaps):
            groups = {}
            for i, gap in enumerate(gaps):
                v = np.zeros(len(compare.LABELS))
                v[compare.LABELS.index("switchT")] = .5 + gap
                v[compare.LABELS.index("switchU")] = .5
                groups[i] = v
            with contextlib.redirect_stdout(io.StringIO()):
                return compare.contrast(groups, 4)
        self.assertTrue(supported([.25, .25, .25, -.125]))
        self.assertFalse(supported([.25, .25, 0, 0]))
        self.assertFalse(supported([.5, .125, .125, -.25]))
        self.assertFalse(supported([.25, .25, .25]))


if __name__ == "__main__":
    unittest.main()
