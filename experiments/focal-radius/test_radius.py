"""Artificial examples, independent of the field inputs."""
import io
import unittest
from contextlib import redirect_stdout
from fractions import Fraction as F

from calibrate import S, best, estimate
from geometry import choose
from lower import caps, constraints
from sample import Sample
from verify import ranges, verify

CLOCK = ((F(0), F(1)), (F(0), F(1)))


def panel(gap):
    # Two focal anchors one second from a large intervening lag.
    marks = [((F(t), line, 0), (F(t)+g, line+10, 0))
             for t, line, g in [(0, 1, 0), (1000, 2, gap), (2000, 3, 0)]]
    return Sample(2173, marks, [], (), 0)


class Radius(unittest.TestCase):
    def test_parabola(self):
        # Relative position D(t) = 8000 - .002(t-1000)^2 mm. Its
        # acceleration is -4 m/s^2 and speed never exceeds 4 m/s.
        # L = 8000, G = 0 at both ends. The maximum uses the chord.
        p = panel(-F(8000, 1495))
        a, b, c = constraints(p, {1, 3}, mu=F(0), clock=CLOCK)
        self.assertEqual((a[0], b[0]), (0, 0))
        self.assertEqual(c, (F(6000*1495, 3000), (0, 1, 2)))

    def test_shift(self):
        p = panel(F(-8))
        series = [max(constraints(p, {1, 3}, clock=CLOCK, shift=F(i, 10)))[0]
                  for i in range(-2, 3)]
        self.assertTrue(all(x > y for x, y in zip(series, series[1:])))
        self.assertEqual(caps(F(-5), F(1), F(1, 2)), caps(F(-5), F(1), F(1, 2), True))
        self.assertEqual(caps(F(5), F(1), F(1, 2), True)[0], 0)

    def test_positions(self):
        # Endpoints at equal depth with no horizontal separation
        # cannot give this lag directly. A reflected ray can.
        with self.assertRaisesRegex(AssertionError, 'triangle'):
            ranges((0, 5000), (0, 5000), F(-4))
        lo, hi, slack = ranges((0, -5000), (0, 5000), F(-4))
        self.assertEqual((lo, slack), (8000, 4000))
        self.assertLess(hi-lo, F(1, 1000))
        with self.assertRaisesRegex(AssertionError, 'above water'):
            ranges((0, -5000), (0, 5000), F(4))

    def test_whole_example(self):
        # With sensors at x = ±2 m this coincident pair has a
        # midpoint source and needs a 2 m radius for that source.
        p = Sample(0, [((F(500), 1, 0), (F(500), 11, 0))],
                   [(0, [5000]*11)]*2, (), 0)
        controls = [[2000000, 5000000, 5000000] for _ in range(8)]
        w = dict(step=250, echo=False, adjustment_us=0, controls_um=controls)
        with redirect_stdout(io.StringIO()):
            radius = verify(p, {1}, w, clock=CLOCK)
        self.assertLess(2000, radius)
        self.assertLess(radius, 2007)
        controls[4][0] += 100000
        with self.assertRaisesRegex(AssertionError, 'motion'):
            verify(p, {1}, w, clock=CLOCK)

    def test_clock(self):
        # Equal counts on both sides. The first lag is chosen after
        # ranking by absolute displacement and then signed displacement.
        keep, k = best([0], [-6*S, 6*S], 0)
        self.assertEqual((keep, k), ([(0, 6*S)], -3))
        self.assertIsNone(estimate([(F(0), F(1), 12), (F(3599999), F(2), 12)]))
        self.assertEqual(estimate([(F(0), F(1), 12), (F(3600000), F(2), 12)]),
                         (1, 1+F(1, 3600000), 1))

    def test_timing(self):
        for gap in [F(-3), F(-1, 10), F(0), F(4)]:
            pair = panel(gap).marks[1]
            x, y = choose(pair, set(), F(49, 100), CLOCK)
            self.assertEqual(abs(y-x), max(F(0), abs(gap)-F(98, 100)))
            x, y = choose(pair, {2}, F(49, 100), CLOCK)
            self.assertEqual(y-x, gap+F(98, 100))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    unittest.main()
