"""Synthetic checks. Run python3 -I experiments/prior-orientation/test_prior.py"""
from pathlib import Path
import sys
import unittest

import numpy as np
from scipy.spatial.transform import Rotation

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prior import Prior  # noqa: E402


def plant(fs, angles=(0, 5, 31)):
    """Exact blockwise ascent signal and a known turn for each dive."""
    s = round(5 * fs)
    depth = np.zeros(260 * len(angles))
    R = np.tile(np.eye(3), (len(depth), 1, 1))
    for j, angle in enumerate(angles):
        i = j * 260 + 30
        depth[i:i+200] = 20 + 400 * np.sin(np.linspace(0, np.pi, 200)) ** 2
        R[i:i+200] = Rotation.from_euler("z", angle, degrees=True).as_matrix()
    x = np.clip(-np.gradient(depth) * fs / (4 * s), -.9, .9)
    roll = np.sin(np.arange(len(x)) / 9)
    flat = np.sqrt(1 - x**2)
    g = np.column_stack([x, np.sin(roll)*flat, np.cos(roll)*flat])
    A = np.einsum("nij,nj->ni", R, g)
    return np.repeat(A, s, axis=0), np.repeat(depth, s)


class Prefix(unittest.TestCase):
    def test_release(self):
        for fs in (10, 12.5):
            A, p = plant(fs)
            pri = Prior(A, p, fs)
            self.assertEqual(len(pri.readable), 3)
            # Last whole block ends at 230*s, gradient needs the next.
            release = 231 * round(5 * fs)
            self.assertEqual(pri.readable[0].release, release)
            for cut in (release - pri.s, release - pri.s + 1, release - 1):
                self.assertIsNone(pri.at(cut)[0])
                self.assertFalse(Prior(A[:cut], p[:cut], fs).readable)
            self.assertIsNotNone(pri.at(release)[1])
            np.testing.assert_allclose(Prior(A[:release], p[:release], fs).at(release)[0].mean,
                                       [1, 0, 0], atol=1e-10)
            for e, want in zip(pri.readable, (0, 2.5, 31)):
                self.assertAlmostEqual(np.rad2deg(np.arctan2(e.mean[1], e.mean[0])), want)

    def test_missing(self):
        A, p = plant(10, (0,))
        p[5000] = np.nan
        self.assertFalse(Prior(A, p, 10).readable)
        A, p = plant(10, (0,))
        p[5000] = 2100
        self.assertFalse(Prior(A, p, 10).readable)
        A, p = plant(10, (0,))
        A[:] = 0
        self.assertFalse(Prior(A, p, 10).readable)

    def test_common_prefix(self):
        A, p = plant(10)
        prior = Prior(A, p, 10)
        # Halfway through the second dive, change its ending and all
        # later calm acceleration. No revised estimate at this cutoff.
        cut = 390 * prior.s
        first, up = prior.at(cut)
        A[cut:] = [0, 1, 0]
        p[cut:] = 0
        changed, up2 = Prior(A, p, 10).at(cut)
        np.testing.assert_array_equal(first.mean, changed.mean)
        np.testing.assert_array_equal(up, up2)


if __name__ == "__main__":
    unittest.main()
