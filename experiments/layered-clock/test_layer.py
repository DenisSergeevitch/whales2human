"""Checks on invented positions and independent sound paths."""

import math
from pathlib import Path
import random
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from layer import Model, bound, veto, measurements, project


SYMMETRIC = [(-300000, 0, 15000), (300000, 0, 15000), (0, -200000, 15000), (0, 200000, 15000)]
CROSS = SYMMETRIC[:2] + [(-300000, 300000, 15000), (300000, -300000, 15000)]
A, B = (-850000, 0, 20000), (850000, 0, 20000)
ZERO = [0] * 4


def straight(x, p, speed=1469.1):
    return 1000 * math.dist(x, p) / speed


def layered(x, p, split=80000, low=1450, high=1500):
    """One crossing. Minimize time by bisection of the derivative."""
    r = math.dist(x[:2], p[:2])
    a, b = x[2] - split, split - p[2]
    assert a > 0 and b > 0
    start, end = 0, r
    for _ in range(64):
        t = (start + end) / 2
        if t / math.hypot(t, a) / low < (r - t) / math.hypot(r - t, b) / high:
            start = t
        else:
            end = t
    return 1000 * (math.hypot(t, a) / low + math.hypot(r - t, b) / high)


def pair(x, y, points, delay, travel=straight):
    return [
        [round(send + travel(origin, p)) for p in points] for origin, send in ((x, 0), (y, delay))
    ]


def causal_trials(count):
    rng = random.Random(44004535)
    for i in range(count):

        def point(lo, hi):
            return (rng.randint(-900000, 900000), rng.randint(-900000, 900000), rng.randint(lo, hi))

        stations = [point(5000, 45000) for _ in range(4)]
        first, second = point(81000, 300000), point(81000, 300000)
        speed = [1450, 1469.1, 1500][i % 3]

        def medium(x, p):
            if i % 2:
                return layered(
                    x, p, low=1450 if i % 4 == 1 else 1500, high=1500 if i % 4 == 1 else 1450
                )
            return straight(x, p, speed)

        delay = straight(first, second, 1450 if i % 2 else speed)
        if i % 5 == 1:
            delay += 10000
        marks = pair(first, second, stations, delay, medium)
        if i % 3:
            for row in marks:
                for j in range(4):
                    row[j] += rng.choice([-1000, 1000])
        nominal = [(p[0] + rng.choice([-1900, 1900]), p[1], p[2]) for p in stations]
        yield nominal, marks


class Checks(unittest.TestCase):
    def test_admissible(self):
        for points, times in causal_trials(64):
            self.assertEqual(bound(points, ZERO, times)[0], "open")
            self.assertEqual(bound(points, ZERO, times[::-1])[1], "open")

    def test_nonresponse(self):
        t = pair(A, B, CROSS, 435000)
        self.assertTrue(all(x < y for x, y in zip(*t)))
        flags = bound(CROSS, ZERO, t)
        self.assertTrue(veto(flags), flags)
        self.assertTrue(flags[0].startswith("layers-"))
        self.assertEqual(flags[1], "order")
        self.assertEqual(flags[::-1], bound(CROSS, ZERO, t[::-1]))

    def test_documented_miss(self):
        # A known impossible response in this generating geometry remains unresolved.
        for depth, travel in ((20000, straight), (95000, layered)):
            marks = pair((*A[:2], depth), (*B[:2], depth), SYMMETRIC, 435000, travel)
            self.assertEqual(bound(SYMMETRIC, ZERO, marks), ("open", "order"))
            self.assertGreater(math.dist(A, B) / 1500, 435)

    def test_layers(self):
        a, b = ((-850000, 0, 95000), (850000, 0, 95000))
        t = pair(a, b, CROSS, 435000, layered)
        self.assertTrue(veto(bound(CROSS, ZERO, t)))

    def test_ties(self):
        for points in (CROSS, [CROSS[0]] * 4):
            t = pair(A, A, points, 0)
            self.assertEqual(bound(points, ZERO, t), ("open", "open"))
            self.assertEqual(bound(points, ZERO, t, Model(sorted_marks=True)), ("skip", "skip"))

    def test_clock(self):
        t = pair(A, B, CROSS, 435000)
        self.assertEqual(
            bound(CROSS, ZERO, t), bound(CROSS, ZERO, [[z + 10**12 for z in row] for row in t])
        )

    def test_cap(self):
        self.assertEqual(project(100, -100, 100, 1, 10, 9, 10), (-10, 10))
        self.assertEqual(project(100, 0, 0, 0, 10, 9, 10), (0, 10))

    def test_mark_order(self):
        t = pair(A, B, CROSS, 435000)
        t[0][3], t[1][3] = t[1][3], t[0][3]
        flags = bound(CROSS, ZERO, t, Model(sorted_marks=True))
        self.assertTrue(veto(flags))

    def test_loose_latency(self):
        t = pair(A, B, CROSS, 435000)
        self.assertFalse(veto(bound(CROSS, ZERO, t, Model(earlier_us=2000000))))

    def test_discard_short_gaps(self):
        m = Model(surface=True, sorted_marks=True)
        times = [[0] * 4, [500, 2000, 10000, 500000]]
        self.assertEqual(measurements(m, CROSS, ZERO, times, tuple(range(4)))[-1], (3,))
        self.assertEqual(bound(CROSS, ZERO, times, m), ("skip", "skip"))

    def test_invalid(self):
        for kwargs in [dict(u=0), dict(w=1400), dict(position=-1), dict(pick=0.3), dict(bins=0)]:
            with self.assertRaises(ValueError):
                Model(**kwargs)
        with self.assertRaises(ValueError):
            bound(CROSS, ZERO, [[0] * 4] * 2, keep=(0, 0))


if __name__ == "__main__":
    unittest.main()
