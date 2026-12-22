"""Small exhaustive checks for T-334. No field data."""
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gulf_layer as g
from trio_choice import sample_gulf


def brute_force(z, columns):
    """Move each column separately, rebuild counts and errors from scratch."""
    points = [(j, x) for j in range(3) for x in columns[j]]
    records = []
    for offsets in product((-1, 0, 1), repeat=len(points)):
        times = [{660 + ((x + v - 249) * 240) // 717
                  for (k, x), v in zip(points, offsets) if j == k} for j in range(3)]
        gains = []
        counts = [0, 0, 0]
        for j in range(3):
            a, b = [k for k in range(3) if j != k]
            for u in times[a] ^ times[b]:
                t = u + 2
                if t + 2 not in z[j] or u not in z[j] or z[j][t] < 50:
                    continue
                motion = max(0, (3 * z[j][t] - z[j][u]) / 2)
                x, y = [sorted([motion - 10, motion + 10, (z[k][u] + z[k][u+1]) / 2])[1]
                        for k in (a, b)]
                if abs(x - y) >= 10:
                    target = z[j][t + 2]
                    gains.append(abs((x+y) / 2 - target) - abs((x if u in times[a] else y) - target))
                    counts[j] += 1
        records.append((len(gains), counts, sum(gains)))
    n = [k for k, _, _ in records]
    means = [(total/k, k) for k, _, total in records if k]
    return ((min(n), max(n)), tuple(map(min, zip(*(v for _, v, _ in records)))),
            min(means, default=None), max(means, default=None))


class Check(unittest.TestCase):
    def test_grid(self):
        # A mark exactly at 11:00 starts a new bin. Delaying the grid by
        # 20 seconds moves that mark back one bin and samples the next column.
        pixels = [("top", {249: 20, 250: 24}, np.array([249]))]
        _, rows, _, minutes = next(sample_gulf(pixels))
        self.assertEqual(minutes, {660})
        self.assertEqual(rows[660*60], (20, 1, 660))
        _, rows, _, minutes = next(sample_gulf(pixels, 20))
        self.assertEqual(minutes, {659})
        self.assertEqual(rows[660*60+20], (24, 0, 660))

    def test_fractional_origin(self):
        pixels = [("top", {249: 20, 250: 24, 251: 28}, np.array([250]))]
        # Both depth ties at x=249.5 and 250.5 go to the even column.
        for numerator in (2400, 4800, 7200):
            s = Fraction(numerator, 239)
            _, rows, _, minutes = next(sample_gulf(pixels, s))
            self.assertEqual(rows[660*60+s][0], 24)
            self.assertEqual(minutes, {660} if numerator <= 4800 else {659})

    def test_timing(self):
        z = [{t: 100 + 20*j + (t*13 + j*7) % 35 for t in range(656, 669)}
             for j in range(3)]
        trials, _ = g.opportunities(z)
        for cols in [([], [], []), ([249], [], []), ([249, 250, 252], [251], [254]),
                     ([249, 252], [249, 255], [252, 254])]:
            self.assertEqual(g.bounds(trials, cols), brute_force(z, cols))

    def test_timing_guard_and_eligibility(self):
        z = [{t: h for t in range(10, 15)} for h in (100, 40, 180)]
        # At 12, use only the flag and edge depths from [10, 11).
        # A conflicting flag at 11 and an intervening change do not enter.
        def trial():
            by_time, counts = g.opportunities(z)
            rows = g.select(by_time, counts, Counter({10: 2, 11: 4}))
            return next(r for r in rows if r.trial.b == 0)
        self.assertEqual(trial().forecasts(), (100, 100, 90, 110))
        z[0][14] = 80
        z[1][12] = 500
        self.assertEqual(trial().forecasts(), (100, 100, 90, 110))
        self.assertEqual(trial().gain, 10)
        self.assertIsNone(trial().trial.choose(6))
        z[1][11] = float("nan")
        with self.assertRaises(StopIteration):
            trial()

    def test_exact_contrast_and_clock_shifts(self):
        z = [{t: h for t in range(8, 17)} for h in (100, 100, 110)]
        for shift in (-1, 0, 1):
            pool, _ = g.opportunities(z, shift)
            q = next(q for q in pool[10] if q.b == 0)
            self.assertEqual(q.t, 12 + shift)
            self.assertTrue(q.informative)
            self.assertEqual(q.choose(2).gain, 5)
        z[2][11] = 108
        pool, _ = g.opportunities(z)
        self.assertFalse(next(q for q in pool[10] if q.b == 0).informative)


if __name__ == "__main__":
    unittest.main()
