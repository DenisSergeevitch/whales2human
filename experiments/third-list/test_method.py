"""Tests on artificial schedules and scores. No field data needed."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run


class ThirdList(unittest.TestCase):
    def test_split_boundaries(self):
        # Window [0,600] gives inclusive edges 53 and 547, open split 235 and 365.
        t = np.arange(48.)
        rows = np.concatenate([t+i for i in (53, 188, 365, 500)])
        early, late = run.split(rows, 0, 600, [])
        np.testing.assert_array_equal(early, [t+53])
        np.testing.assert_array_equal(late, [t+500])
        self.assertFalse(len(run.split(rows, 0, 600, [(100, 120)])[0]))

    def test_pairs_do_not_reuse_either_member(self):
        t = np.arange(48.)
        rows = np.array([t, t+83, t+170, t+260])
        np.testing.assert_array_equal(run.match(rows), [0, 1, 2, 3])
        rows[1] -= .01
        np.testing.assert_array_equal(run.match(rows), [0, 2, 1, 3])
        rows[1] = t*1.06 + 90
        self.assertFalse(len(run.match(rows[:2])))

    def test_sample_shifts_match_single_sensor_method(self):
        rng = np.random.default_rng(27)
        d = rng.normal(size=(2200, 3))
        w = rng.normal(size=15)
        t = np.arange(48)*.75 + 80.037
        expected = [run.vector(d, t+tick/10)[0] @ w for tick in run.TICKS]
        actual = run.project(d, t, w, run.TICKS)
        np.testing.assert_allclose(actual, expected, atol=1e-11)
        np.testing.assert_allclose(actual[:3], run.vector(d, t)[:3] @ w)
        np.testing.assert_array_equal(np.sort(run.TICKS[3:]), np.r_[-50:0, 1:51])

    def test_auc_crosses_every_train_and_counts_ties(self):
        x = np.array([1., 2.])
        c = np.array([0., 1., 3.])
        self.assertAlmostEqual(run.auc(x, c), 3.5/6)
        # A common clock shift applies to every C observation.
        clocks = np.column_stack((c, c+4))
        np.testing.assert_allclose(run.auc(x[:, None], clocks), [3.5/6, 0.])

    def test_split_boundary_ties_and_abstain_on_tied_sensors(self):
        conf = np.array([1., 2., 2., 3.])
        cut, fraction = run.boundary(conf)
        accepted = run.accept(conf, False, cut, fraction)
        self.assertAlmostEqual(accepted.mean(), .8)
        cut, fraction = run.boundary(np.array([1., 1., 2., 3., 4.]))
        np.testing.assert_allclose(run.accept(conf, [False, False, False, True], cut, fraction),
                                   [.5, 1., 1., 0.])

    def test_compare_within_half_and_weight_lists_equally(self):
        labels, values = [], []
        for h in (0, 1):
            # A has twice as many trains. Adding ten to both scores in one
            # half should have no effect on either within-half ranking.
            for j, (n, scores) in enumerate(((10, (3, 2)), (5, (0, 1)), (5, (2, 0)))):
                for i in range(n):
                    labels.append((h, j, i+1))
                    values.append(np.array(scores) + 10*h)
        row = run.evaluate("test", np.array(labels).T, np.array(values)[:, None, :])
        np.testing.assert_allclose(row, [1., .5, 0., .5, .5, 0.])


if __name__ == "__main__":
    unittest.main()
