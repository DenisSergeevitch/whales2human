"""Check the two mixed reads and stage decision without field recordings."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stages as s


class ReadoutStages(unittest.TestCase):
    def test_cross_uses_training_letter_first(self):
        fits = (np.array([[2, 3]]), np.array([[5, 7]]))
        windows = (np.array([[11], [13]]), np.array([[17], [19]]))
        np.testing.assert_array_equal(s.cross(fits, windows),
                                      [[[22, 26], [33, 39]], [[55, 65], [77, 91]],
                                       [[34, 38], [51, 57]], [[85, 95], [119, 133]]])

    def test_same_method_grids_match_previous_programs(self):
        early, late = s.base.schedule(3, 0)
        late = late[:2]
        d = np.random.default_rng(3).normal(size=(60000, 3))
        for rate in (10, 12.5):
            train, tests, _ = s.readout.indices(early, late, rate)
            ll, nl, ln, nn = s.grid(d, rate, early, late, train[0], tests[:, :, :2])
            np.testing.assert_allclose(ll, s.base.grid(d, rate, early, late), atol=1e-12, rtol=0)
            np.testing.assert_allclose(nn, s.readout.direct(d, train, tests)[0], atol=1e-12, rtol=0)
            self.assertFalse(np.allclose(nl, ln))

    def test_both_paths_and_interaction(self):
        y = np.array([[20, 15, 24, 27], [50, 52, 49, 51]])
        c = s.contrasts(y)
        np.testing.assert_array_equal(c["J"], [8, 0])
        np.testing.assert_array_equal(c["T"], [-1, 2])
        np.testing.assert_array_equal(c["V"], [8, -1])
        np.testing.assert_array_equal(c["T"] + c["V"], c["total"])
        np.testing.assert_array_equal(c["V"] - c["T"], c["H"])
        np.testing.assert_array_equal(c["H"], y[:, 2] - y[:, 1])

    def test_threshold_and_interval_are_separate(self):
        for sign, stage in ((1, "late"), (-1, "training")):
            def choose(mean, low):
                a = np.array([mean, low, 2 * mean - low]) * sign
                return s.verdict((a[0], min(a[1:]), max(a[1:])), True)
            self.assertEqual(choose(.05, .01), stage)
            self.assertEqual(choose(.05, 0), "neither by rule")
            self.assertEqual(choose(.049, .01), "neither by rule")

    def test_one_bad_control_blocks_stage_call(self):
        votes = np.zeros((32, 4, 3, 3, 3, 50, 2))
        votes[..., 0] = 1
        votes[:, 2, 1, 1:, 0, :10, 0] = 0

        def summary():
            with redirect_stdout(StringIO()) as out:
                s.report(votes)
            return out.getvalue()

        report = summary()
        self.assertIn("D H 10.00000", report)
        self.assertIn("E H 0.00000", report)
        self.assertIn("stage late", report)
        votes[:, 1, 2, 2, 2] = 1
        self.assertIn("stage inconclusive", summary())

    def test_endpoint_tie_stops_replay(self):
        with self.assertRaisesRegex(ValueError, "tie"):
            s.check_endpoints(10, np.full((32, 4, 5, 2, 3, 3, 48, 2), .5))

    def test_zero_display_after_division(self):
        self.assertEqual(s.points([-1e-16, 0, -.001]), "0.00000 0.00000 -0.10000")


if __name__ == "__main__":
    unittest.main()
