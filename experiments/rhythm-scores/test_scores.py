"""Small exact examples for the paired score comparison."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scores as m


def split(f, g, subtract=False):
    return m.decompose(np.array(f, dtype=float), np.array(g, dtype=float), subtract)[1]


class Comparison(unittest.TestCase):
    def test_each_score_can_win_on_its_own(self):
        for f, u, w in [([3, 2, 0], 1, 0), ([1, 0, 0], 0, 1)]:
            votes = split(f, [1, 2, 0])
            self.assertEqual((votes["U"], votes["W"], votes["gain"]), (u, w, 1))

    def test_either_change_is_enough(self):
        votes = split([3, 0, 0], [1, 2, 0])
        self.assertEqual((votes["U0"], votes["U1"], votes["J"]), (1, 0, -1))
        self.assertEqual((votes["U"], votes["W"]), (.5, .5))

    def test_ties_get_half_credit(self):
        votes = split([2, 2, 0], [1, 2, 0])
        self.assertEqual((votes["U"], votes["W"], votes["gain"]), (.5, 0, .5))

    def test_common_offset_alters_only_mixed_choices(self):
        f, g = [4, 3, 2], [2, 1, 0]
        before, after = split(f, g), split(f, g, True)
        self.assertEqual((before["difference"], after["difference"]), (1, 0))
        self.assertEqual((before["gain"], after["gain"]), (0, 0))

    def test_midpoint_centering_forces_equal_mixed_votes(self):
        votes = split([[4, 2, 3], [7, 3, 5]], [[1, 3, 2], [-3, -1, -2]], True)
        np.testing.assert_array_equal(votes["CFG"], [.5, 1])
        np.testing.assert_array_equal(votes["difference"], 0)

    def test_both_starts_use_two_of_48_unit_vectors(self):
        # Include the two 17-second background windows used by base.vector.
        d = np.random.default_rng(4850).normal(size=(900, 3))
        late = (np.arange(49) + 20.06)[None, :]
        linear, nearest = m.endpoint_vectors(d, 10, late)
        for j in (0, 1):
            t = late[0, [j, j+47]]
            ref = [m.base.vector(d, np.array([x]), 10)[0] for x in t]
            np.testing.assert_allclose(linear[0, j], sum(ref)/48)
            ref = [m.base.vector(d, np.array([round(10*x)/10]), 10)[0] for x in t]
            np.testing.assert_allclose(nearest[0, j], sum(ref)/48)

    def test_cancellation_across_methods_and_fits(self):
        f = np.zeros((2, 4, 16, 48, 2))
        g = np.zeros_like(f)
        for k, n in enumerate((1, 2, 4)):
            f[:, k, 0, :n, 0] = 1
        g[:, 3, 0, :7, 0] = -1
        g[1, 3, 0, 7, 0] = -.5
        x = m.by_run(f, g)
        self.assertEqual(x[0], 0)
        self.assertEqual(m.first_index(x < 0, 32), [33])
        self.assertEqual(m.first_index(x > 0, 32), [])

    def test_one_failed_control_is_enough(self):
        data = {k: np.full((32, 4), .5) for k in ("CFG", "CGF")}
        self.assertTrue(m.mixed_ok(data))
        data["CGF"][:, 2] = .56
        self.assertFalse(m.mixed_ok(data))

    def test_difference_alone_cannot_establish_gain(self):
        row = {k: np.ones((32, 4)) for k in ("difference", "gain", "U")}
        self.assertEqual(m.verdict(row, True), ("positive", "U"))
        self.assertEqual(m.verdict(row, False), ("inconclusive", "none"))
        row["gain"].fill(0)
        self.assertEqual(m.verdict(row, True), ("positive", "none"))


if __name__ == "__main__":
    unittest.main()
