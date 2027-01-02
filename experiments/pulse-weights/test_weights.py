"""Direct window counts, limiting cases of the split and sign checks."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import weights as m


class Weights(unittest.TestCase):
    def setUp(self):
        self.mask = np.array([[True, True, False, False]])
        self.a = np.array([[[1., 2., 3., 7.]]])
        self.x = np.array([[[3., 0., 1., 4.]]])

    def test_explicit_two_windows(self):
        values, means = m.decompose(self.a * self.x, self.a, self.mask)
        # Window weights [1,2,3] and [2,3,7]. Unscaled terms [3,0,1] and [0,1,4].
        np.testing.assert_allclose(means, [[3, 5/3, 13/3]])
        np.testing.assert_allclose(values["local"], [[1, 34/3, -31/3]])
        np.testing.assert_allclose(values["equal"], [[3, 6, -3]])
        np.testing.assert_allclose(values["within"], [[-2/3, 8/3, -10/3]])
        np.testing.assert_allclose(values["between"], [[-4/3, 8/3, -4]])

    def test_unique_marks_recompute_means(self):
        values, means = m.decompose(self.a * self.x, self.a, self.mask, once=True)
        np.testing.assert_allclose(means, [[13/4, 1.5, 5]])
        np.testing.assert_allclose(values["equal"], [[39/8, 65/8, -13/4]])

    def test_constant_weights(self):
        a = np.full_like(self.a, 2.)
        values, _ = m.decompose(a * self.x, a, self.mask)
        for k in ("within", "between", "gap"):
            np.testing.assert_array_equal(values[k], 0.)

    def test_only_group_means_differ(self):
        a = np.array([[[1., 1., 2., 2.]]])
        values, _ = m.decompose(a * self.x, a, self.mask)
        np.testing.assert_array_equal(values["within"], 0.)
        np.testing.assert_allclose(values["between"], [[-.5, 1., -1.5]])

    def test_only_within_group_association(self):
        a = np.array([[[1., 4., 3., 3.]]])
        values, _ = m.decompose(a * self.x, a, self.mask)
        np.testing.assert_array_equal(values["between"], 0.)
        np.testing.assert_allclose(values["within"], [[-2., 0., -2.]])

    def test_method_and_state_alignment(self):
        weights = np.concatenate((self.a, self.a[..., ::-1] + 1))
        a = np.repeat(weights, 2, axis=0)
        raw = np.arange(4*2*2*4*3*4.).reshape(4, 2, 2, 4, 3, 1, 4)
        local = raw * a[:, None, :, :]
        actual = m.equal_states(local, a)
        for j, weight in enumerate((3., 3., 4., 4.)):
            np.testing.assert_allclose(actual[:, :, :, j], raw[:, :, :, j]*weight)

    def test_invalid_weights_and_absent_group(self):
        for v in (0., -1., np.nan, np.inf):
            with self.assertRaises(ValueError):
                m.average_weight(np.full_like(self.a, v))
        vals, _ = m.decompose(self.a*self.x, self.a, ~np.ones_like(self.mask))
        self.assertTrue(np.isnan(vals["gap"][0, 2]))
        x = np.full(32, np.nan)
        self.assertEqual(m.scale.guarded(x, x, True), "inconclusive")

    def test_interaction_checked_before_averaging(self):
        states = np.zeros((4, 2, 2, 4, 3, 1, 4))
        states[3, :, :, :, 0] = 1
        states[3, :, :, :, 1] = -1
        with self.assertRaises(ValueError):
            m.contributions(states, np.full((2, 1, 4), 3))


if __name__ == "__main__":
    unittest.main()
