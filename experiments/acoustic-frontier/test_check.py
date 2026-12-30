import sys
import unittest
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check


class Check(unittest.TestCase):
    def test_dp(self):
        times = [0, 0, 500, 15000, 24500, 49000, 73500, 98000, 200000, 201000]
        for jitter in (0, 1001, 6000):

            def valid(xs, jitter=jitter):
                return all(
                    v - u + 2 * jitter >= (j - i) * 25000
                    for i, u in enumerate(xs)
                    for j, v in enumerate(xs)
                    if j > i
                )

            best = max(
                k
                for k in range(len(times) + 1)
                if any(valid(xs) for xs in combinations(times, k))
            )
            self.assertEqual(check.remove(times, jitter), len(times) - best)

    def test_gain_bounds(self):
        self.assertEqual(check.gain([120, -8, None], 120), (2, -10, 10))
        self.assertEqual(check.gain([120], 120), (1, 30, 30))
        self.assertEqual(check.gain([120], -120), (1, -30, -30))


if __name__ == "__main__":
    unittest.main()
