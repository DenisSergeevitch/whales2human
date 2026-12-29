"""T-3921. Exhaustive small matchings and independently generated image paths."""
from itertools import combinations, product
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reflection import capacity, image, position, separation
from surface import case, excluded, first_gap, partners, shortage, unit, witness


def brute(bins, pairs, first=False):
    """Enumerate pair sets and survivor choices, separately from the assignment solver."""
    def dropped(edges, used, lost):
        if not edges:
            yield lost
            return
        a, b = edges[0]
        yield from dropped(edges[1:], used, lost)
        if a not in used and b not in used:
            for delete in ((b,) if first else (a, b)):
                yield from dropped(edges[1:], used | {a, b}, lost | {delete})

    def score(gone):
        active = {i for i, rows in enumerate(bins) if len(set(rows) - gone) >= 2}
        return sum(1 if i >= 12 else -1 for i in active), active

    d, before = score(set())
    lo = hi = d
    possible, cost, top = set(), 99, 0
    for gone in dropped(pairs, set(), set()):
        new, kept = score(gone)
        lo, hi = min(lo, new), max(hi, new)
        possible |= before - kept
        if d*new < 0:
            cost = min(cost, len(gone))
        top = max(top, len(gone))
    return (d, lo, hi, possible, cost if cost < 99 else None), top


def tilt(u, x, degrees):
    a = np.deg2rad(degrees)
    return u*np.cos(a) + unit(np.cross(u, x))*np.sin(a)


class Returns(unittest.TestCase):
    def test_outside_and_competing(self):
        bins = [[] for _ in range(24)]
        bins[12] = [0, 1, 2]
        edges = [(0, 1), (1, 2)]
        self.assertEqual(case(bins, partners(edges))[:3], (1, 1, 1))
        self.assertEqual(case(bins, partners(edges+[(2, 3)]))[:3], (1, 0, 1))
        self.assertIsNone(witness([1, 2], {1: [0], 2: [0]}))
        self.assertEqual(witness([1, 2], {1: [0, 3], 2: [0]}), ((1, 3), (2, 0)))

    def test_inclusive_first_gap(self):
        bins = [[] for _ in range(24)]
        bins[11], bins[12], bins[13] = [0, 1], [2, 3, 4], [5, 6]
        ticks = {0: 0, 1: 500, 2: 9000, 3: 9200, 4: 9400, 5: 88000, 6: 88128, -1: 9800}
        # One outside partner is needed for the triple. The closest is 400 away.
        limit, (cost, _, _) = first_gap(bins, ticks, 1)
        self.assertEqual((limit, cost), (400, 3))
        self.assertEqual(shortage(bins[12], ticks, 399), (3, []))
        self.assertIsNone(shortage(bins[12], ticks, 400))
        ticks[-1] -= 1
        self.assertEqual(first_gap(bins, ticks, 1)[0], 399)

    def test_every_matching(self):
        rng = np.random.default_rng(894)
        reversals = 0
        for _ in range(240):
            edges = [(a, b) for a, b in combinations(range(8), 2)
                     if b-a <= 3 and rng.random() < .46]
            bins = [[] for _ in range(24)]
            for i, place in enumerate(rng.choice([10, 11, 12, 13, -1], 8)):
                if place >= 0:
                    bins[place].append(i)
            for early in (False, True):
                expected, count = brute(bins, edges, early)
                d, lo, hi, off, win = case(bins, partners(edges, early))
                self.assertEqual((d, lo, hi, off, win[0] if win else None), expected)
                self.assertEqual(capacity(8, edges), count)
                reversals += int(win is not None)
        self.assertGreater(reversals, 0)

    def test_perturbed_images(self):
        rng = np.random.default_rng(201)
        k = np.array([0., 0., 1.])
        n = 0
        # Choose sources, not angles or target lags. Compute both path lengths directly.
        for _ in range(2000):
            depth = rng.choice((239, 244))
            real = depth + rng.uniform(-5, 5)
            x = np.array([rng.uniform(60, 8500), rng.uniform(-500, 500), rng.uniform(-60, real)])
            y = x.copy()
            y[2] = 2*real-x[2]
            lag = ((np.linalg.norm(y)-np.linalg.norm(x))/rng.uniform(1450, 1550)
                   + rng.uniform(-.002, .002))
            if not .008 <= lag < .025:
                continue
            error = rng.choice((0, 1, 2, 4))
            u, v = [tilt(unit(q), rng.normal(size=3), rng.uniform(0, error)) for q in (x, y)]
            up = tilt(k, rng.normal(size=3), rng.uniform(0, 15))
            flags = excluded(u[None], v[None], up, np.array([lag]), depth, error)
            self.assertFalse(flags[0])
            if error <= 2:
                self.assertLessEqual(separation(u, v, up, lag, depth), 1e-10)
            n += 1
        self.assertGreater(n, 300)

    def test_bisector_midpoint(self):
        k = unit(np.array([.3, -.2, .7]))
        y = unit(np.cross(k, [0, 1, 0]))
        for depth, tick, mu in product((239, 244), (128, 130, 160.5, 399), (.09, .25, .95)):
            s = np.sqrt(1-mu*mu)*y + mu*k
            x = position(k, s, tick/16000, depth)
            a, b, lag, z, ran = image(x, k, depth)
            self.assertAlmostEqual(lag*16000, tick, places=8)
            np.testing.assert_allclose(unit(a+b), s, atol=1e-12)
            self.assertTrue(0 < z < depth and ran > 0)

    def test_reversed_and_vertical(self):
        k = np.array([0., 0., 1.])
        u, v, dt, _, _ = image(np.array([1300., 0., 165.]), k, 244)
        self.assertLessEqual(separation(u, v, k, dt, 244), 1e-10)
        self.assertGreater(separation(v, u, k, dt, 244), .01)
        mask = excluded(k[None], k[None], k, np.array([.01]), 244, 0)
        self.assertFalse(mask[0])


if __name__ == "__main__":
    unittest.main()
