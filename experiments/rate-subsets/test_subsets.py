"""Check the common baseline, endpoint counts and paired decisions."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import subsets as study


class SubsetTests(unittest.TestCase):
    def test_shared_endpoint_and_short_gap(self):
        # The first mark pair qualifies on both grids. The second shares
        # its middle mark but qualifies only at 10 Hz.
        times = np.array([[0., .31, .62, 1.5, 1.85, 2.4]])
        both, only, neither, short = study.partition(times)
        np.testing.assert_array_equal(both, [[1, 1, 0, 0, 0, 0]])
        np.testing.assert_array_equal(only, [[0, 0, 1, 1, 1, 0]])
        np.testing.assert_array_equal(neither, [[0, 0, 0, 0, 0, 1]])
        np.testing.assert_array_equal(short, [[0, 0, 1, 0, 0, 0]])

    def test_short_cutoff_is_strict(self):
        both, only, _, short = study.partition(np.array([[0., .32]]))
        self.assertTrue(only.all())
        self.assertFalse(both.any() or short.any())

    def test_fail_outside_nested_design(self):
        with self.assertRaises(ValueError):
            study.partition(np.array([[0., .25]]))

    def test_common_baseline_and_counting(self):
        groups = np.array([[[1, 0, 0, 0, 0]], [[0, 1, 1, 0, 0]], [[0, 0, 0, 1, 1]],
                           [[0, 1, 0, 0, 0]]], dtype=bool)
        x = np.array([[[11., 4., 6., 1., 1.]], [[8., 4., 4., 2., 2.]]])
        n, p, pairs = study.contrasts(x, groups, np.array([5.2, 2.8]), False)
        np.testing.assert_array_equal(n, [1, 4, 3, 2])
        self.assertEqual(p, .2)
        np.testing.assert_allclose(pairs["U"], [10, 6])
        np.testing.assert_allclose(pairs["V"], [4, 2])
        np.testing.assert_allclose(pairs["U-V"], [6, 4])
        np.testing.assert_allclose(pairs["W part minus R part"], [1.2, .4])
        np.testing.assert_allclose(pairs["both minus short 10-only"], [7, 4])
        n, p, pairs = study.contrasts(x, groups, np.array([6, 10/3]), True)
        np.testing.assert_array_equal(n, [1, 2, 2, 1])
        self.assertEqual(p, 1/3)
        np.testing.assert_allclose(pairs["R part"], [10/3, 2])
        np.testing.assert_allclose(pairs["W part"], [8/3, 4/3])

    def test_missing_diagnostic_keeps_primary(self):
        groups = study.partition(np.array([[0., .31, 1.5, 1.85, 2.4]]))
        _, _, pairs = study.contrasts(np.ones((2, 1, 5)), groups, np.zeros(2), False)
        self.assertTrue(np.isnan(pairs["both minus short 10-only"]).all())
        self.assertTrue(all(np.isfinite(pairs[k]).all() for k in study.PRIMARY))

    def test_missing_primary_cannot_pass(self):
        groups = study.partition(np.array([[0., .32, 1.2]]))
        _, _, pairs = study.contrasts(np.ones((2, 1, 3)), groups, np.zeros(2), False)
        self.assertTrue(np.isnan(pairs["U"]).all())
        self.assertEqual(study.direction(np.tile(pairs["U"], (32, 1))), "missing")

    def test_mismatched_parent_stops(self):
        groups = study.partition(np.array([[0., .31, .62, 1.5]]))
        with self.assertRaises(AssertionError):
            study.contrasts(np.ones((2, 1, 4)), groups, np.ones(2), False)

    def test_paired_decision(self):
        passed = ["positive"]*5
        self.assertEqual(study.verdict(passed, True), "supported")
        self.assertEqual(study.verdict(passed, False), "inconclusive")
        for sign, expected in (("negative", "contradicted"), ("unresolved", "unresolved"),
                               ("missing", "inconclusive")):
            self.assertEqual(study.verdict([*passed[:4], sign], True), expected)
        self.assertEqual(study.direction(np.tile([1., 2.], (32, 1))), "unresolved")


if __name__ == "__main__":
    unittest.main()
