"""Small controls for T-3557. No field data or network access."""

import contextlib
import io
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import overlap
import score as sc
import timing


class Method(unittest.TestCase):
    def test_reverse_and_local_preserve_endpoints_and_gap_multiset(self):
        gaps = np.arange(1, 48, dtype=float) / 64 + 0.25
        t = np.r_[7, 7 + gaps.cumsum()][None, :]
        local = np.r_[gaps[:46].reshape(-1, 2)[:, ::-1].ravel(), gaps[-1]]
        for mode, expected in enumerate((gaps[::-1], local)):
            trial = sc.rival(t, mode)
            np.testing.assert_array_equal(np.diff(trial[0]), expected)
            np.testing.assert_array_equal(sc.rival(trial, mode), t)

    def test_block_before_wear_and_midpoint(self):
        # The first mark fails the wear guard. The first 48 fall together.
        t = np.r_[47 + np.arange(96), 483 + np.arange(48), 800 + np.arange(49)]
        with contextlib.redirect_stdout(io.StringIO()):
            (_, halves), (clock,), _ = sc.select(["a"], {"a": t}, {"a": len(t)}, {"a": (0, 1000)})
        np.testing.assert_array_equal(halves, [0, 1])
        np.testing.assert_array_equal(clock[:, 0], [95, 800])

    def test_five_mark_screen_edges(self):
        x = np.arange(5) + 10.0
        for shift, n in ((-5, 1), (4.99, 1), (5, 0)):
            self.assertEqual(len(sc.fives(x, x + shift, 5)[0]), n)
        # One five is a veto in the extension, too short to be a chain in P.
        self.assertEqual(sc.shared(x, x), (1, []))

    def test_filter_support(self):
        x = np.zeros((128, 1))
        np.testing.assert_array_equal(sc.features(x, np.array([[3.0]]), 10, [0]), 0.0)
        x[30, 0] = np.nan
        with self.assertRaisesRegex(ValueError, "Nonfinite"):
            sc.features(x, np.array([[3.0]]), 10, [0])
        with self.assertRaisesRegex(ValueError, "support"):
            sc.features(x, np.array([[0.0]]), 10, [0])
        np.testing.assert_array_equal(sc.credit(np.array([-1.0, 0.0, 1.0])), [0.0, 0.5, 1.0])

    def test_rotation_and_true_change_in_length(self):
        with contextlib.redirect_stdout(io.StringIO()) as stream:
            timing.example()
        self.assertIn("48.0 26.0 24.0", stream.getvalue())
        self.assertIn("illustration True", stream.getvalue())

    def test_minimum_overlap_mutual_and_early_tie(self):
        clock = np.array([[10, 20], [6, 16], [14, 24], [25, 35]])
        # Both rivals give overlap 5 in the worse of two clock shifts.
        groups = [np.array([0]), np.array([1, 2, 3])]
        np.testing.assert_array_equal(overlap.match(groups, clock, 1), [[0, 1]])
        self.assertEqual(len(overlap.match(groups, clock, 2)), 0)
        np.testing.assert_array_equal(overlap.match(groups[::-1], clock, 1), [[1, 0]])

    def test_pace_uses_only_opposite_half(self):
        clock = np.arange(48)[None, :] * np.array([0.50, 0.75, 0.70, 0.60])[:, None]
        groups = [
            [np.array([0] * 20), np.array([1] * 20)],
            [np.array([2] * 20), np.array([3] * 20)],
        ]
        pairs = np.array([[0, 1], [2, 3]])

        def rule():
            return np.sign(
                overlap.pace(clock, groups, pairs, np.array([0, 0, 1, 1]), np.ones(4, bool))
            )

        np.testing.assert_array_equal(rule(), [-1, -1])
        clock[2] = clock[3]
        np.testing.assert_array_equal(rule(), [0, 0])

    def test_hiding_origin_can_remove_apparent_certainty(self):
        x = np.ones((4, 2, 3))
        y = x.copy()
        y[0, 1, 0] = -1
        y[1, 0, 2] = 0
        x[2] *= -1
        y[2] *= -1
        np.testing.assert_array_equal(overlap.division(x), [1, 1, -1, 1])
        np.testing.assert_array_equal(overlap.division(x, y), [0, 0, -1, 1])
        np.testing.assert_array_equal(overlap.division(-y, -x), [0, 0, 1, -1])


if __name__ == "__main__":
    unittest.main()
