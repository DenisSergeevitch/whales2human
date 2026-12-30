"""Check the position profile, occurrence means and the paired decision rule."""

from math import gamma, sqrt
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phase as m


class Position(unittest.TestCase):
    def setUp(self):
        self.u = np.array([[0., .125, .5, .875]])
        self.a = np.array([[[1., 2., 4., 5.]], [[2., 5., 3., 6.]]])
        self.profile = m.expected(self.u)[0]
        self.shifted = m.expected((self.u+.5) % 1)[0]

    def test_isotropic_limit(self):
        # Five equal eigenvalues on each axis give a scaled chi with 15 degrees of freedom.
        expected = gamma(7) / (sqrt(2)*gamma(7.5))
        self.assertAlmostEqual(m.expected(0.)[1], expected, places=12)
        self.assertAlmostEqual(m.integrate(np.full(5, 4.), 128), expected/2, places=12)

    def test_symmetry_and_shape(self):
        grid = np.linspace(0, 1, 21).reshape(3, 7)
        values = m.expected(grid)
        self.assertEqual(values.shape, (2, 3, 7))
        np.testing.assert_allclose(values, m.expected(1-grid), atol=1e-12, rtol=0)
        np.testing.assert_allclose(m.expected(0.), m.expected(1.), atol=1e-12, rtol=0)

    def test_invalid_fractions(self):
        for u in (-.01, np.inf, np.nan, 1.01):
            with self.assertRaises(ValueError):
                m.expected(u)

    def test_swap_only_the_profile(self):
        self.assertAlmostEqual(self.profile[0, 0], self.shifted[0, 2])
        self.assertAlmostEqual(self.profile[0, 2], self.shifted[0, 0])
        self.assertGreater(self.profile[0, 2], self.profile[0, 0])
        rules = m.profiles(self.a, self.profile, self.shifted)
        for key in ("phase", "shifted"):
            np.testing.assert_array_equal(rules[key][1], rules["equal"][1])
        self.assertGreater(rules["phase"][0, 0, 2], rules["phase"][0, 0, 0])
        self.assertLess(rules["shifted"][0, 0, 2], rules["shifted"][0, 0, 0])

    def test_mean_preserved_across_windows_and_unique_marks(self):
        for once, indices in ((False, [0, 1, 2, 1, 2, 3]), (True, [0, 1, 2, 3])):
            rules = m.profiles(self.a, self.profile, self.shifted, once)
            target = self.a[:, 0, indices].mean(axis=-1)
            for x in rules.values():
                np.testing.assert_allclose(x[:, 0, indices].mean(axis=-1), target)
            expected = target[0] * self.profile / self.profile[0, indices].mean()
            np.testing.assert_allclose(rules["phase"][0], expected)

    def test_late_method_selects_weight_for_all_states(self):
        target = m.profiles(self.a, self.profile, self.shifted)["phase"]
        raw = np.arange(4*2*2*4*3*4.).reshape(4, 2, 2, 4, 3, 1, 4)
        local = raw * self.a[[0, 0, 1, 1], None]
        out = m.reweight(local, self.a, target)
        for method, late in enumerate((0, 0, 1, 1)):
            np.testing.assert_allclose(out[:, :, :, method], raw[:, :, :, method]*target[late])

    def test_nearest_and_within_group_identity(self):
        states = np.random.default_rng(4951).normal(size=(4, 2, 2, 4, 3, 1, 4))
        states[3] = states[1] + states[2] - states[0]
        row = m.measure(states, self.a, self.profile, self.shifted,
                        np.array([[True, False, False, True]]), np.full((2, 1, 4), 3))
        np.testing.assert_allclose(row["phase-equal"], row["within"]+row["between"], atol=1e-12)
        np.testing.assert_array_equal(row["phase-shifted"][..., 2:], 0)
        np.testing.assert_array_equal(row["phase-equal once"][..., 2:], 0)

    def test_direction_needs_both_comparisons_and_baseline(self):
        signs = dict.fromkeys(("local-equal", "phase-equal", "phase-shifted"), "positive")
        self.assertEqual(m.verdict(signs), "supported")
        self.assertEqual(m.verdict({**signs, "local-phase": "inconclusive"}), "supported")
        for key in signs:
            self.assertEqual(m.verdict({**signs, key: "unresolved"}), "unresolved")
            self.assertEqual(m.verdict({**signs, key: "inconclusive"}), "inconclusive")
        self.assertEqual(m.verdict({**signs, "phase-shifted": "negative"}), "contradicted")
        self.assertEqual(m.verdict({**signs, "local-equal": "negative"}), "unresolved")


if __name__ == "__main__":
    unittest.main()
