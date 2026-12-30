"""Exact examples for labels, denominators, pairing and controls."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import terms as m


class OverlapTerms(unittest.TestCase):
    def test_chain_and_window_boundaries(self):
        at = np.array([[10.8, 13.9, 16.1, 21.3, 26.1, 29.8]])
        mask, moved, shared = m.labels(at, 10, 64)
        self.assertEqual(shared, 1)
        np.testing.assert_array_equal(mask, [[1, 1, 1, 0, 1, 1]])
        # The penultimate mark still belongs to the pair outside the first cut.
        np.testing.assert_array_equal(m.windows(mask)[0, 0], [1, 1, 1, 0, 1])
        np.testing.assert_array_equal(moved.sum(axis=-1), 5)

    def test_shared_denominator_and_empty_group(self):
        v = np.array([3., 1., -1., 5.])
        self.assertEqual(m.split(v, [1, 0, 0, 0]), (.75, 1.25))
        self.assertEqual(m.split(v, [0, 0, 0, 0]), (0, 2))
        self.assertTrue(np.isnan(m.rate_per_mark(0, 0)))

    def test_normalize_before_projection(self):
        d = np.random.default_rng(4909).normal(size=(900, 3))
        times = (20.06 + np.arange(49))[None, :]
        linear, direct = m.units(d, 10 * times)
        for j in (0, 1):
            t = times[0, j:j+48]
            np.testing.assert_allclose(linear[0, j:j+48].mean(0), m.base.vector(d, t)[0])
            np.testing.assert_allclose(direct[0, j:j+48].mean(0),
                                       m.base.vector(d, np.round(t, 1))[0])
        with self.assertRaises(ValueError):
            m.units(d, np.array([[0.]]))

    def test_same_draw_for_both_training_choices(self):
        x = np.arange(99.)[:, None, None, None, None]
        d = m.changes(x)
        self.assertEqual(d.shape, (1, 2, 2, 1, 16, 1, 1))
        np.testing.assert_array_equal(d[0, 0, 0, 0, :, 0, 0], -2 - 6*np.arange(16))
        np.testing.assert_array_equal(d[0, 1, 1], -2)

    def test_pool_occurrences_before_division(self):
        mask = np.array([[1, 1, 0], [0, 0, 0]], dtype=bool)
        moved = mask[None]
        values = np.array([[1., 4., 0.], [2., 2., 2.]])
        delta = np.broadcast_to(values, (2, 1, 1, 1, 2, 3))
        expected = m.windows(delta).mean(-1)
        row = m.measure(delta, expected, mask, moved)
        np.testing.assert_allclose(row["per mark"], [3, 1.6, 1.4])
        np.testing.assert_allclose(row["once"][:2], [5/6, 1.])
        np.testing.assert_array_equal(row["interior"], 0)
        with self.assertRaises(AssertionError):
            m.measure(delta, expected + 1, mask, moved)

    def test_restore_direction_reverses_only_changed_b(self):
        o = np.array([[1, 1, 0, 0]], dtype=bool)
        g = np.array([[[1, 0, 1, 0]]], dtype=bool)
        values = np.array([[[[[1., 6., -4., 3.]]]]])
        count, parts, aligned = m.directions(values, o, g)
        np.testing.assert_array_equal(count, 1)
        np.testing.assert_array_equal(parts, [.25, 1.5, -1, .75])
        np.testing.assert_array_equal(aligned, [6, 4, 2])

    def test_unrelated_control_and_negative_total(self):
        pos = np.tile([2., 1., 3., 1.], (32, 1))
        net = np.ones(32)
        self.assertEqual(m.decide(pos, net, True), "O larger, positive gain")
        self.assertEqual(m.decide(pos, -net, True), "inconclusive")
        self.assertEqual(m.decide(-pos, -net, True), "B larger only")
        self.assertEqual(m.decide(pos, net, False), "inconclusive")
        self.assertEqual(m.decide(np.zeros_like(pos), net, True), "unresolved")

    def test_first_example_and_zero(self):
        x = np.array([[0., -1.], [1., 2.]])
        self.assertEqual(m.first(x < 0), [0, 1])
        self.assertEqual(m.first(x > 0), [1, 0])
        self.assertEqual(m.first(x < -1), [])
        np.testing.assert_array_equal(m.signs(x), [2, 1, 1])


if __name__ == "__main__":
    unittest.main()
