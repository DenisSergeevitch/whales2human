"""Exhaust every choice of trustworthy marks, including the rightmost cutoff."""

from pathlib import Path
import sys
import random
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from protect import protect, price
from audit_protect import pack, solve


class Bounds(unittest.TestCase):
    def test_touch(self):
        self.assertEqual(price([0, 30], 0, 59, 30), (0, 1))
        self.assertIsNone(price([0, 30], 0, 60, 30))
        self.assertIsNone(price([0, 31], 0, 31, 30))
        self.assertIsNone(price([0], 30, 30, 30))
        self.assertEqual(price([0], 0, 0, 30), (0,))

    def test_random(self):
        rnd = random.Random(881204)
        for it in range(1000):
            x = sorted(rnd.sample(range(-5, 12), rnd.randrange(9)))
            n = rnd.randrange(1, 7)
            L = rnd.randrange(1, 8)
            left = sorted(rnd.randrange(-5, 10) for _ in range(n))
            right = sorted(t + rnd.randrange(8) for t in left)
            w = list(zip(left, right))
            feasible = {}
            masks = []
            for a, b in w:
                masks.append(
                    {
                        sum(1 << i for i, p in enumerate(x) if 2 * p <= q < 2 * (p + L))
                        for q in range(2 * a, 2 * b + 1)
                    }
                )
            for bits in range(2 ** len(x)):
                h = sum(all(bits & m for m in r) for r in masks)
                for k in range(h + 1):
                    feasible[k] = min(feasible.get(k, n + len(x)), bits.bit_count())
            path, table = protect(x, w, L)
            for j, row in enumerate(table):
                for i, v in enumerate(row):
                    self.assertEqual(v, pack(x, left[i], right[j], L))
            prices = [c for c, p in path]
            self.assertEqual(prices, solve(table))
            self.assertEqual(prices, [feasible[i] for i in range(len(feasible))])


if __name__ == "__main__":
    unittest.main(verbosity=2)
