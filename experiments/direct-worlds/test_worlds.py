"""Small geometric examples with exact arrival times. No field inputs."""
import unittest
from fractions import Fraction as F
import json
from pathlib import Path

from sample import Sample, conflicts, overlaps
from proof import Track, direct_rules, identity, paths, squared, verify_world

CLOCK = ((F(0), F(1)), (F(0), F(1)))


def planted():
    # Receiver A at (0,0,1), B at (3,0,1), all units in metres.
    # Sources at (60,0,1) and (-60,0,1), lag changes by 4 ms.
    marks = [((F(100), 1, 0), (F(98), 3, 0)), ((F(125), 2, 0), (F(127), 4, 0))]
    p = Sample(1, marks, [(0, [1000]*3)]*2, (2, 2), 2)
    w = dict(step_ms=500, limit_m=20, controls_tenth_um=[[[x*1000, 0, 10000000] for _ in range(4)] for x in (0, 30000)])
    return p, w


class Test(unittest.TestCase):
    def test_example(self):
        p, w = planted()
        rec, err, d2 = paths(p, w, CLOCK)
        self.assertEqual((err, d2), (0, 3000**2))
        self.assertEqual(len(list(conflicts(p, F(1, 2), F(1)))), 1)
        src = [(60000, 0, 1000), (-60000, 0, 1000)]
        out = verify_world(p, rec, src, {1: 0, 2: 1}, clock=CLOCK)
        self.assertLess(out[0], F(1, 10**6))
        self.assertEqual(out[3], 25)
        with self.assertRaisesRegex(AssertionError, 'timing'):
            verify_world(p, rec, src, {1: 1, 2: 0}, clock=CLOCK)

    def test_motion(self):
        p, w = planted()
        w['controls_tenth_um'][0][0][0] = 26000000
        with self.assertRaisesRegex(AssertionError, 'motion'):
            paths(p, w, CLOCK)
        w['controls_tenth_um'][0][0][0] = 5100000
        with self.assertRaisesRegex(AssertionError, 'motion'):
            paths(p, w, CLOCK)
        w['controls_tenth_um'][0] = [[-180000000, 0, 10000000]]*4
        with self.assertRaises(AssertionError):
            paths(p, w, CLOCK)

    def test_overlap(self):
        p, w = planted()
        p.marks.insert(1, ((F(130), 1, 1), (F(128), 3, 1)))
        p.marks.append(((F(150), 2, 1), (F(152), 4, 1)))
        self.assertEqual(list(overlaps(p)), [(1, 2)])
        p.marks.append(((F(200), 5, 0), (F(202), 6, 0)))
        with self.assertRaisesRegex(AssertionError, 'row overlap'):
            direct_rules(p, {1: 1, 2: 1, 5: 0}, [100, 130, 125, 150, 200])
        p.marks.pop(3)
        self.assertFalse(list(overlaps(p)))
        with self.assertRaisesRegex(AssertionError, 'interleaving'):
            direct_rules(p, {1: 1, 2: 1, 5: 0}, [100, 130, 125, 200])

    def test_mirror(self):
        # Both tags at (0,0,1). Source at (1.5,0,1).
        rec = [Track([[0, 0, 10000]]*4, 500, 0)]*2
        p = Sample(1, [((F(100), 1, 0), (F(100)+F(2, 3), 2, 0))], [], (), 1)
        out = verify_world(p, rec, [(1500, 0, 1000)], mirrors=[[], [0]], clock=CLOCK)
        self.assertLess(out[0], F(1, 10**6))
        self.assertLessEqual(out[1], 1500)
        self.assertGreaterEqual(out[2], 2500)
        with self.assertRaisesRegex(AssertionError, 'timing'):
            verify_world(p, rec, [(1500, 0, 1000)], mirrors=[[0], []], clock=CLOCK)

    def test_boundary(self):
        # r = 301/299. The envelopes touch before the second interval
        # increases by a billionth of a millisecond.
        for sign in (-1, 1):
            for delta, count in [(0, 0), (F(1, 10**9), 1)]:
                p, _ = planted()
                p.marks = [((F(0), 1, 0), (F(0), 3, 0)),
                           ((sign*F(299**2-1), 2, 0), (sign*(301**2+1+delta), 4, 0))]
                self.assertEqual(len(list(conflicts(p, F(1, 2), F(1)))), count)

    def test_three_sources(self):
        src = [(-60000, 0, 1000), (0, -60000, 1000), (60000, 0, 1000)]
        receivers = [Track([[0, 0, z]]*4, 500, 0) for z in (10000, 20000)]
        pairs = [((F(t), i, 0), (F(t), i+3, 0)) for i, t in enumerate([100, 125, 150])]
        p = Sample(1, pairs, [], (), 3)
        two = verify_world(p, receivers, src[:2], {0: 0, 1: 1, 2: 0}, clock=CLOCK)
        three = verify_world(p, receivers, src, {0: 0, 1: 1, 2: 2}, clock=CLOCK)
        self.assertEqual(two[:4], three[:4])
        for rec in receivers:
            self.assertTrue(identity(rec, 100, 150, src[0], src[2]))
        shifted = Track([[0, 0, 10000]]*3+[[1, 0, 10000]], 500, 0)
        self.assertFalse(identity(shifted, 100, 150, src[0], src[2]))

    def test_extra_receiver(self):
        # Illustrative post hoc test using only the proposed source positions.
        w = json.loads(Path(__file__).with_name('2173-third.json').read_text())
        probe = (0, 20000, 10000)
        a, c = [squared(probe, x) for x in (w['direct_mm'][0], w['third_mm'])]
        self.assertEqual(a-c, 12030*10**6)
        self.assertTrue(max(a, c) < 1200000**2)
        self.assertGreater(F(a-c, 2400000*1500), F(334, 100))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    unittest.main()
