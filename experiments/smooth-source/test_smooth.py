"""Synthetic checks. No external recordings required."""
from fractions import Fraction as F
from unittest import TestCase, main

from audit import deboor
from sample import Sample
from verify import C, Receiver, control, emissions, motion, position, signed


def stationary():
    # Direct distance 1500 mm, reflected 2500 mm. The same emission at 999 ms.
    pair = ((F(1000), 1, 0), (F(1000)+F(2, 3), 2, 0))
    data = Sample(1, [pair], (0, 0), [(9, [1000]*3)]*2, (1, 1), 1)
    w = dict(step_ms=500, source_mm=1000, returns=[[], [0]],
             controls_tenth_mm=[[[15000, 10000]]*5]*2)
    return data, w


class Geometry(TestCase):
    def test_two_paths(self):
        p, w = stationary()
        direct, reflected = (Receiver(p, w, side, 5, 2) for side in (0, 1))
        u, = emissions([direct, reflected])
        self.assertEqual(u, C*999)
        for r, distance in ((direct, 1500), (reflected, 2500)):
            e, a, b = r.arrival(0, u)
            self.assertLess(e, F(1, 10**6))
            self.assertTrue(a <= distance <= b)
            with self.assertRaises(AssertionError):
                r.arrival(0, u+F(C, 2))  # equality at one endpoint is insufficient
        self.assertEqual([signed(x, 9) for x in (-4, 2, 3, 4)], [-1, -1, 0, 1])

    def test_controls(self):
        p = [(F(x), F(5)) for x in (1, 2501, 4501, 6001)]
        self.assertEqual(motion(p, 500, 5, 2), (25, 4))
        for v, a in ((4, 2), (5, 1)):
            with self.assertRaises(AssertionError):
                motion(p, 500, v, a)
        with self.assertRaises(AssertionError):
            motion([(F(0), F(1))]*4, 500, 5, 2)

    def test_internal_knot(self):
        points = [(F(x), F(y)) for x, y in ((1, 2), (8, 5), (2, 4), (3, 9), (6, 7))]
        # Exact cubic one-sided derivatives with h=1/3.
        for k in (0, 1):
            left = [position(points, 0, 1-F(j, 3))[k] for j in range(4)]
            right = [position(points, 1, F(j, 3))[k] for j in range(4)]
            for order, coef in enumerate([(1,), (-11, 18, -9, 2), (2, -5, 4, -1)]):
                lhs = sum(c*a for c, a in zip(coef, left))
                rhs = sum(c*a for c, a in zip(coef, right))
                self.assertEqual(lhs, (-1)**order*rhs)
        for j in range(8):
            numer = deboor(points[:4], j, 7)
            self.assertEqual(position(points, 0, F(j, 7)), tuple(z/(6*7**3) for z in numer))

    def test_bad_pressure_or_missed_return(self):
        p, w = stationary()
        w['returns'] = [[], []]
        p.marks[0] = (p.marks[0][0], (F(1002), 2, 0))
        with self.assertRaises(AssertionError):
            list(emissions([Receiver(p, w, j, 5, 2) for j in (0, 1)]))
        p.pressure[0] = (9, [1000, 2001, 1000])
        with self.assertRaises(AssertionError):
            Receiver(p, w, 0, 5, 2)

    def test_fixed_ray_equality(self):
        for v in (5, 10):
            tie = F(2*(C+v), C-v)
            for delta, count in ((0, 0), (F(1, 10**25), 1)):
                pairs = [((0, 1), (0, 2)), ((0, 3), (tie+delta, 4))]
                self.assertEqual(control(pairs, v)[0], count)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    main()
