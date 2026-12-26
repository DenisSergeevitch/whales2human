"""No field records. Run these before the field score."""
import unittest
from fractions import Fraction as F

from calibration import ORIGIN, S, SHIFTS, best, estimate, select
from checks import Receiver, emissions, motion, position, separation, signed
from sample import Sample
from bounds import intervals, intersect


def fixture():
    # 20 evenly spaced events per block. Offset and reference slope known exactly.
    b, q = F(ORIGIN+90), 1-F(6, 10**6)
    t = [i*30000-ORIGIN+3200+700*j for i in (60, 100, 150, 200) for j in range(20)]
    return [[int((b+q*x)*S) for x in t], [x*S for x in t]], (b, q)


class Clock(unittest.TestCase):
    def test_recovery(self):
        times, truth = fixture()
        votes, n = select(times, ORIGIN)
        self.assertEqual(n, 4)
        self.assertEqual(len(votes), 4)
        self.assertEqual(estimate(votes)[:2], truth)
        for delta in SHIFTS:
            self.assertEqual(select(times, ORIGIN+delta*1000)[0], [])

    def test_boundaries(self):
        # Each point matches both endpoints of the inclusive 6 ms window.
        self.assertEqual(len(best([0, 100*S], [3*S, 97*S], 0)[0]), 2)
        self.assertEqual(best([0], [-100*S, 100*S], 0)[1], -97)
        self.assertEqual(best([0, 1], [0], 0)[1], -3)
        self.assertEqual(select([[], []], ORIGIN), ([], 0))
        times, _ = fixture()
        self.assertEqual(select([x+x for x in times], ORIGIN), select(times, ORIGIN))

    def test_no_span(self):
        votes = [(F(i), F(3), 12) for i in range(10)]
        self.assertIsNone(estimate(votes))
        votes[-1] = (F(3600000), F(3), 12)
        self.assertEqual(estimate(votes), (3, 1, 1))


def example(rad=1500):
    # At radius 1.5 m, physical arrivals are 1 and 5/3 ms after emission.
    z = F(1000)+F(2, 3)
    pair = ((F(1000), 1, 0), (z, 2, 0))
    p = Sample(1, [pair], [(9, [1000]*3)]*2, (1, 1), 1)
    w = dict(step_ms=500, source_mm=1000, returns=[[], [0]],
             controls_tenth_mm=[[[10*rad, 10000]]*5]*2)
    q = 1-F(6, 10**6)
    return [Receiver(p, w, j, (z*(1-q), q)) for j in range(2)]


class Paths(unittest.TestCase):
    def test_two_paths(self):
        rec = example()
        u, = emissions(rec)
        self.assertEqual(u, 1500*999)
        for r, d in zip(rec, (1500, 2500)):
            err, lo, hi = r.arrival(0, u)
            self.assertTrue(lo <= d <= hi and err < F(1, 10**6))
        self.assertEqual([signed(x, 9) for x in (-4, 2, 3, 4)], [-1, -1, 0, 1])
        self.assertEqual(separation(rec, 1)[0], 2*1500**2)
        with self.assertRaises(AssertionError):
            separation(example(21000), 1)

    def test_joint_knots(self):
        r = example()[1]
        r.points = [(F(4*i), F(i*i+1)) for i in range(5)]
        t = r.origin+1000*r.rate
        x, v = r.jet(t)
        self.assertEqual(x, position(r.points, 0, F(1)))
        self.assertEqual(v, (4/(500*r.rate), 4/(500*r.rate)))
        points = [(F(x), F(4)) for x in (1, 2501, 4501, 6001)]
        self.assertEqual(motion(points, F(500), 5, 2), (25, 4))
        with self.assertRaises(AssertionError):
            motion(points, 500*r.rate, 5, 2)

    def test_screen(self):
        info = [((1, 0, 7, 8), F(0), 0), ((2, 0, 9, 10), F(3), 0)]
        a, b, _, _ = intersect(intervals(info, 1, 100))
        self.assertGreater(a, b)
        a, b, _, _ = intersect(intervals(info, 1, 1000))
        self.assertLess(a, b)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    unittest.main()
