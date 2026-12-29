"""Synthetic cases for the T-38 design audit. No recording files required."""
from fractions import Fraction as F
from types import SimpleNamespace
import unittest

import numpy as np

import sixth_sensitivity as study


def row(rec, role=2, span=600):
    a = SimpleNamespace(rec=rec, role=role, gaps=(span * study.sixth.MS,))
    return SimpleNamespace(day="day", a=a)


class RotationTests(unittest.TestCase):
    def test_file_role_and_span_boundary(self):
        rows = [row("a"), row("a", span=599), row("b"), row("a", role=3), row("a", span=601)]
        cue = np.array([1, 0, 0, 0, 0])
        groups = study.blocks(rows, cue, cue)
        self.assertEqual([ix for ix, _, _ in groups], [[0, 4], [1], [2], [3]])

    def test_offsets_keep_multiplicity(self):
        self.assertEqual(study.mass([0, 0, 1], 1), {0: F(2, 3), 1: F(1, 3)})
        self.assertEqual(study.mass([0, 0, 1], 2), {0: F(1, 2), 1: F(1, 2)})
        self.assertEqual(study.mass([0, 0, 1], "max"), {1: 1})

    def test_weighted_counts_share_a_date_but_different_files(self):
        rows = [row("a"), row("a"), row("b"), row("b")]
        cue = np.array([1, 0, 1, 0])
        groups = study.blocks(rows, cue, cue)
        for unit in ("block", "file"):
            self.assertEqual(study.distribution(rows, groups, 2, unit),
                             {0: F(1, 9), 1: F(4, 9), 2: F(4, 9)})
        self.assertEqual(study.distribution(rows, groups, 2, "date"), {0: F(1, 3), 2: F(2, 3)})

    def test_shared_quantile_handles_unequal_steps_and_fixed_counts(self):
        parts = [{0: F(1, 2), 1: F(1, 2)}, {0: F(1, 3), 2: F(2, 3)}, {3: F(1)}]
        self.assertEqual(study.shared_quantile(parts), {3: F(1, 3), 5: F(1, 6), 6: F(1, 2)})

    def test_threshold_includes_ties_and_can_be_unattainable(self):
        self.assertEqual(study.cutoff({2: F(95, 100), 4: F(4, 100), 5: F(1, 100)}), 4)
        self.assertIsNone(study.cutoff({2: F(9, 10), 3: F(1, 10)}))

    def test_maximum_draws_choose_both_ties_and_keep_constant_blocks(self):
        rows = [row("a")] * 3 + [row("b")]
        cue, y = np.array([1, 0, 0, 1]), np.array([0, 1, 1, 0])
        groups = study.blocks(rows, cue, y)
        choices = {tuple(a) for a in study.draws(groups, cue, "max", 30)}
        self.assertEqual(choices, {(0, 1, 0, 1), (0, 0, 1, 1)})
        np.testing.assert_array_equal(cue, [1, 0, 0, 1])

    def test_zero_successes_still_have_sampling_uncertainty(self):
        low, high = study.wilson(0, 2000)
        self.assertAlmostEqual(low, 0)
        self.assertAlmostEqual(high, 3.8416 / 2003.8416)

    def test_gain_is_inclusive_but_slope_must_be_positive(self):
        self.assertTrue(study.meets_conditions(.005, 6, 9, .1))
        self.assertFalse(study.meets_conditions(.005, 6, 9, 0))
        self.assertFalse(study.meets_conditions(.005, 5, 8, .1))
        self.assertFalse(study.meets_conditions(.0049, 6, 6, .1))
