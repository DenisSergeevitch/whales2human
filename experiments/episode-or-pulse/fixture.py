"""Synthetic and numerical checks without acoustic archive data."""

import sys
import unittest
from itertools import product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import choose
import verify


def source(perm=(2, 0, 1), same=False):
    """Short signals supported entirely inside the unit-weight part of the window."""
    rng = np.random.default_rng(42)
    pulses = rng.normal(size=(3, 11))
    if same:
        pulses[:] = pulses[0]
    response = rng.normal(size=(2, 4, 9))
    delays = np.array([[-2, 3, 0], [0, -3, 2]])
    gain = np.array([[2, -0.55, 0.9], [-0.6, 0.4, 1.8]])
    z = np.zeros((2, 3, 256, 4))
    for side, i, mic in product(range(2), range(3), range(4)):
        slot = i if not side else perm[i]
        t = 96 - 9 + delays[side, i]
        y = gain[side, i] * np.convolve(pulses[i], response[side, mic])
        z[side, slot, t : t + len(y), mic] = y
    return z


def brute(r):
    n = r.shape[-1]
    h = n // 2
    return max(
        (s * r[0, i] + t * r[1, j] + s * t * r[2, h + j - i]) / 3
        for i, j, s, t in product(range(n), range(n), (-1, 1), (-1, 1))
        if abs(i - j) <= h
    )


class Check(unittest.TestCase):
    def setUp(self):
        self.noise = np.random.default_rng(157).normal(size=(2, 3, 256, 4))

    def test_six_bijections(self):
        for slot, p in enumerate(verify.ORDER):
            v = choose.scores(source(p))
            self.assertEqual(int(v.argmax()), slot)
            self.assertAlmostEqual(v[slot], 1, places=12)
            self.assertTrue(np.all(np.delete(v, slot) < v[slot]))

    def test_unidentifiable(self):
        np.testing.assert_allclose(choose.scores(source(same=True)), 1, atol=1e-12, rtol=0)

    def test_missing(self):
        row = self.noise.copy()
        row[1, 2] = 4
        np.testing.assert_array_equal(choose.scores(row), np.zeros(6))
        row[0, 1, 0, 0] = np.nan
        np.testing.assert_array_equal(choose.scores(row), np.zeros(6))

    def test_explicit_wave_products(self):
        for x in (self.noise, source(), source() + self.noise):
            raw = choose.packets(x)
            ref = verify.reference(x)
            np.testing.assert_allclose(raw, ref, rtol=0, atol=2e-14)
            np.testing.assert_allclose(
                choose.correlations(raw), verify.direct(ref), rtol=0, atol=2e-14
            )
            np.testing.assert_allclose(choose.scores(x), verify.scores(x), rtol=0, atol=2e-14)

    def test_exhaustive(self):
        rng = np.random.default_rng(13)
        for h in (1, 2, 4, 16):
            for _ in range(10):
                r = rng.normal(size=(3, 2 * h + 1))
                self.assertAlmostEqual(choose.maximum(r), brute(r), places=13)
                self.assertAlmostEqual(verify.exhaustive(r), brute(r), places=13)

    def test_gain_sign_baseline_channel(self):
        row = self.noise.copy()
        gain = np.array([[2, -0.1, 0.5], [-0.6, -1.5, 0.2]])
        row *= gain[:, :, None, None]
        row[0] = row[0][..., [3, 2, 0, 1]]
        row[1] = row[1][..., [0, 3, 1, 2]]
        row += 0.55
        np.testing.assert_allclose(
            choose.scores(row), choose.scores(self.noise), rtol=0, atol=2e-14
        )

    def test_independent_shuffles(self):
        a, b = [2, 0, 1], [1, 0, 2]
        row = np.stack((self.noise[0, a], self.noise[1, b]))
        order = [
            verify.ORDER.index(tuple(b[p[a.index(i)]] for i in range(3))) for p in verify.ORDER
        ]
        expected = choose.scores(self.noise)[order]
        np.testing.assert_allclose(choose.scores(row), expected, rtol=0, atol=2e-14)

    def test_reciprocal_permutation(self):
        inverse = [verify.ORDER.index(tuple(np.argsort(p))) for p in verify.ORDER]
        direct = choose.scores(self.noise)
        np.testing.assert_allclose(
            choose.scores(self.noise[::-1]), direct[inverse], rtol=0, atol=2e-14
        )


if __name__ == "__main__":
    unittest.main()
