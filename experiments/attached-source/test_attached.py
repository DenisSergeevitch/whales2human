"""Small constructed examples. No field inputs needed."""
import unittest
from fractions import Fraction as F
from random import Random

from bounds import certificate
from sample import B, C, Q
from verify import attached, bezier, enclosure, ranges, spacing_certified


class Attached(unittest.TestCase):
    def test_switch(self):
        # X(-1)=10, velocity 2. Acceleration -4 to time 1/2, +4
        # thereafter. X at times 0,1,3/2 is 10,7,13/2. The norm
        # kernel switches sign at the acceleration switch.
        data = tuple(map(F, [1, 1, 10, 7, 10, 2]))
        for fixed in (F(0), F(2)):
            ends = certificate(data, F(1, 2), F(3, 2), F(1), 8, fixed)
            self.assertGreaterEqual(ends[1], F(13, 2))
            self.assertLess(ends[1], F(13, 2)+F(1, 10**8))

    def test_vector_paths(self):
        # Fixed d and 80 exact paths with acceleration in both axes.
        rng = Random(3495)
        for _ in range(80):
            x, y = rng.randint(-5, 5), rng.randint(-5, 5)
            a, b = rng.randint(-2, 2), rng.randint(-2, 2)

            def sq(t, d=0):
                return (9+x*t+a*t*t/2-d)**2+(5+y*t+b*t*t/2)**2

            u = F(rng.randint(1, 10), 12)
            p = F(rng.randint(0, 60), 10)
            c = F(rng.randint(-9, 9), 10)
            extra = F(2), F(3)+enclosure(sq(F(3), 3))[1], F(-2, 5), F(1, 3)
            data = (F(1), F(1), F(3)+enclosure(sq(F(-1), 3))[1],
                    F(3)+enclosure(sq(F(1), 3))[1], enclosure(F(106))[0], F(3))
            for later in (None, extra):
                limit = max(certificate(data, u, p, c, 10, F(3), later))
                self.assertGreaterEqual(limit, 0)
                self.assertGreaterEqual(limit**2, sq(1+u))

    def test_spacing(self):
        # A straight pass can meet the floor at each end and fail in between.
        for y, expected in ((3, False), (5, True)):
            rows = [(x, y, 0) for x in (15, 5, -5, -15)]
            self.assertEqual(spacing_certified(bezier(rows), 4*6), expected)

    def test_echo(self):
        a, b = (0, 0, -5000), (0, 0, 5000)
        lo, hi, slack = ranges(a, b, F(-4))
        self.assertEqual((lo, slack), (8000, 4000))
        self.assertTrue(lo < hi < lo+F(1, 1000))
        with self.assertRaisesRegex(AssertionError, 'above water'):
            ranges(a, b, F(4))

    def test_translation(self):
        class Uniform:
            d = F(5000)

            def at(self, t, side):
                return 2*t+8000*side, F(0), F(1000)

        # After emission A moves toward the emitted wave and B moves away.
        a, b = F(100)+F(5000, C+2), F(100)+F(3000, C-2)
        pair = ((a, 1, 0), ((b-B)/Q, 2, 0))
        w = Uniform()
        t, slack = attached(pair, w, F(1, 10**6))
        self.assertEqual(t, 100)
        self.assertGreater(slack, 0)
        w.d += 1
        with self.assertRaisesRegex(AssertionError, 'arrival signs'):
            attached(pair, w, F(1, 10**6))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    unittest.main()
