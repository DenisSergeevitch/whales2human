"""Small exhaustive controls for the joint-path replay. No recording required."""

from itertools import combinations, permutations
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import joint


class Joint(unittest.TestCase):
    def test_longest_matches_subsets(self):
        rng = np.random.default_rng(4400)
        for n in range(2, 9):
            for _ in range(16):
                shape = (3, n)
                times = joint.FS * np.arange(n)
                h = rng.integers(1, 25, shape)
                b = np.hypot(np.array([5, 50, 500])[:, None], h)
                low, high, u, v = rng.integers(-2, 3, (4, *shape))
                best = 0
                for r in range(len(h)):
                    emitted = times / joint.FS - b[r] / joint.C
                    for k in range(1, n + 1):
                        for path in combinations(range(n), k):
                            j = path[-1]
                            left = max(u[r, j], max(low[r, i] for i in path))
                            right = min(v[r, j], min(high[r, i] for i in path))
                            if left <= right and all(
                                abs(h[r, q] - h[r, p]) <= 5 * (emitted[q] - emitted[p])
                                for p, q in zip(path, path[1:])
                            ):
                                best = max(best, k)
                found = joint.longest(times, h, b, low, high, (u, v), 5)
                self.assertEqual(0 if found is None else len(found[2]), best)

    def test_slant_changes_emission_interval(self):
        # Moving up exactly 5 m in one arrival second is too fast at emission.
        h = np.array([[100.0, 105.0]])
        b = np.hypot(100, h)
        a = np.zeros_like(h)
        t = np.array([0, joint.FS])
        for step, expected in ((1, 1), (-1, 2)):
            path = joint.longest(t, h[:, ::step], b[:, ::step], a, a, (a, a), 5)
            self.assertEqual(len(path[2]), expected)

    def test_order_count_matches_permutations(self):
        rng = np.random.default_rng(199)
        for n in range(3, 9):
            gaps = rng.integers(1, 5, n - 1)
            for _ in range(8):
                cost = rng.integers(0, 5, (n, n))
                orders = [(0, *p, n - 1) for p in permutations(range(1, n - 1))]
                count = sum(
                    all(cost[i, j] <= dt for i, j, dt in zip(p, p[1:], gaps)) for p in orders
                )
                self.assertEqual(joint.count_orders(cost, gaps), count)

    def test_caps_and_scalar_rejection(self):
        # Bearings straddle north. Equal lags imply equal heights.
        rays = [(359, 10), (1, 10), (0, 10)]
        mirror = [(0, 30)] * 3
        radius = 1736 / (np.tan(np.radians(10)) + np.tan(np.radians(30)))
        lag = round(
            radius
            * (1 / np.cos(np.radians(30)) - 1 / np.cos(np.radians(10)))
            * joint.FS
            / joint.C
        )
        example = dict(b=rays, anchors=[(i * joint.FS, lag, rays, mirror) for i in range(4)])
        path = joint.longest(*joint.geometry(example, 868), 5)
        self.assertEqual(len(path[2]), 4)
        joint.verify_path(example, 868, 5, path)
        with self.assertRaises(AssertionError):
            joint.verify_path(example, 868, 5, (path[0], path[1] + np.pi, path[2]))


if __name__ == "__main__":
    unittest.main()
