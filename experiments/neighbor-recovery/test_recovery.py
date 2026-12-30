"""Check raw support, frozen backgrounds and the decision before simulation."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recovery as r


class Recovery(unittest.TestCase):
    def setUp(self):
        self.t = np.array([[30.01, 30.32, 30.64, 30.99, 47.01, 47.32]])
        self.noise = np.random.default_rng(42).standard_normal((1000, 3))

    def test_explicit_replanting(self):
        for rate in r.RATES:
            raw = r.base.plant(self.noise, [self.t], rate)
            for k in r.STEPS:
                ix, _ = r.windows(self.t, rate, k)
                variants = list(r.interventions(raw, self.noise, ix, k))
                for j in range(self.t.size):
                    neighbor = j + (1 if k > 0 else -1)
                    all_marks = set(range(self.t.size))
                    for got, keep in zip(variants, (all_marks, all_marks - {neighbor},
                                                   {j, neighbor} & all_marks, {j}), strict=True):
                        separate = r.base.plant(self.noise, [self.t[:, sorted(keep)]], rate)
                        np.testing.assert_array_equal(got[0, j], separate[ix[0, j]])

    def test_second_neighbor_survives(self):
        raw = r.base.plant(self.noise, [self.t], 10)
        for k, mark in ((5, 0), (-5, 2)):
            ix, _ = r.windows(self.t, 10, k)
            full, drop, pair, focal = r.interventions(raw, self.noise, ix, k)
            np.testing.assert_array_equal(focal, self.noise[ix])
            self.assertFalse(np.array_equal(drop[0, mark], focal[0, mark]))
            self.assertFalse(np.array_equal(full[0, mark], pair[0, mark]))

    def test_unchanged_background(self):
        from unittest.mock import patch
        raw = r.base.plant(self.noise, [self.t], 12.5)
        with patch.object(r.base, "template", side_effect=lambda v: v):
            variants = list(r.train(raw, self.noise, self.t, 12.5, 5, "D2"))
        self.assertEqual(len(variants), 4)
        for other in variants[1:]:
            np.testing.assert_array_equal(other[:, 1:], variants[0][:, 1:])
        self.assertFalse(np.array_equal(variants[0][:, 0], variants[1][:, 0]))

    def test_original_reader(self):
        for rate in r.RATES:
            for k in (0, *r.STEPS):
                for op in r.OPS:
                    raw = r.base.plant(self.noise, [self.t], rate)
                    d = np.diff(raw, 2, axis=0) if op == "D2" else raw[1:-1]
                    for j, offset in enumerate((0, -17, 17)):
                        ix, u = r.windows(self.t + offset, rate, k)
                        observed = r.vectors(r.read(raw, ix), u, op)
                        expected = r.base.vector(np.roll(d, -k, axis=0), self.t[0], rate)[j]
                        np.testing.assert_allclose(observed[0], expected, atol=1e-14, rtol=0)

    def test_invalid_read(self):
        for ix in (-1, len(self.noise)):
            with self.assertRaises(IndexError):
                r.read(self.noise, np.array([ix]))

    def test_guards(self):
        p = np.array([[50., 55.], [50., 50.], [50., 50.], [50., 50.], [50., 45.], [50., 55.]])
        signs, lower = np.ones(2), np.ones(3)
        self.assertEqual(r.verdict(p, signs, lower), "supported")
        self.assertEqual(r.verdict(p, np.array([0, 10]), lower), "unsupported")
        self.assertEqual(r.verdict(p, signs, np.array([1, 0, 1])), "unsupported")
        for arm, col, value in ((0, 0, 51), (1, 1, 51), (0, 1, 54)):
            change = p.copy()
            change[arm, col] = value
            self.assertEqual(r.verdict(change, signs, lower), "unsupported")
        p[4, 1] = 44.9
        self.assertEqual(r.verdict(p, signs, lower), "inconclusive")


if __name__ == "__main__":
    unittest.main()
