"""Brute force every deletion subset and every clock cell on tiny point sets."""

import sys
from pathlib import Path
from itertools import product, combinations
import unittest
import random

sys.path.insert(0, str(Path(__file__).resolve().parent))
from windows import cost, free_hits, combine, INF
from audit_windows import witnesses, achievable


def brute(x, v, L):
    # Times are integral. Also test the midpoint of each open cell.
    masks = []
    for a, b in v:
        masks.append(
            set(
                sum(1 << i for i, p in enumerate(x) if t - 2 * L < 2 * p <= t)
                for t in range(2 * a, 2 * b + 1)
            )
        )
    out = [len(x)] * (len(v) + 1)
    for deletion in range(1 << len(x)):
        k = sum(any((m & deletion) == m for m in opts) for opts in masks)
        for q in range(k + 1):
            out[q] = min(out[q], deletion.bit_count())
    return out


class Loss(unittest.TestCase):
    def case(self, x, v, L):
        target = brute(x, v, L)
        halves = cost(x, v, L)
        self.assertEqual([q[0] for q in halves], target)
        self.assertEqual(witnesses(x, v, L), target)
        for k, (_, proof) in enumerate(halves):
            self.assertGreaterEqual(achievable(x, v, L, proof), k)
        return target

    def test_edges(self):
        self.assertEqual(self.case([0, 1, 2], [(q, q) for q in (-1, 1, 2, 4)], 2), [0, 0, 0, 2, 3])
        self.assertEqual(self.case([0, 1, 2], [(2, 2)], 2), [0, 2])
        self.assertEqual(self.case([], [], 3), [0])
        self.assertEqual(self.case([0], [(0, 0), (0, 0)], 1), [0, 1, 1])
        with self.assertRaises(AssertionError):
            cost([1, 2], [(0, 5), (1, 2)], 2)

    def test_free(self):
        tables = [[0, 0, 4], [0, 0, 0, 7], [0, INF], [0]]
        prices = [v for v, _ in combine(tables)]
        self.assertEqual([free_hits(r) for r in tables], [1, 2, 0, 0])
        self.assertEqual(prices, [0, 0, 0, 0, 4, 11, INF])
        self.assertEqual(free_hits(prices), 3)
        self.assertEqual(prices.count(0), 4)

    def test_lattice(self):
        slots = [(j, k) for j in range(3) for k in range(j, 3)]
        for n in range(4):
            for x in combinations(range(3), n):
                for L, v in product([1, 2], product(slots, repeat=2)):
                    if v[0][0] <= v[1][0] and v[0][1] <= v[1][1]:
                        self.case(list(x), v, L)

    def test_random(self):
        rng = random.Random(131525)
        for i in range(1000):
            n = rng.randint(1, 7)
            a = sorted(rng.randint(-5, 10) for j in range(n))
            b = sorted(u + rng.randint(0, 9) for u in a)
            points = sorted(rng.sample(range(-5, 14), rng.randint(0, 8)))
            self.case(points, list(zip(a, b)), rng.randint(1, 10))


if __name__ == "__main__":
    unittest.main(verbosity=2)
