"""Small constructed edge cases. No archives required."""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cases
import score
from bound import gain_bound
from read_inputs import MIN, Minute, Track

T = 600000


def example(delay=7000, age=35000, arc=25, tags=("182a", "182b")):
    def minute(t, h):
        return Minute(t, True, True, False, 200, 0, h, 1)

    a, b = tags
    e = T-age
    r = e+delay
    empty = np.array([], dtype=int)
    rows = [minute(j*MIN, 359) for j in range(10)]
    A = Track(rows, [(e-2000, e)], [(r, r+3000)], np.array([r, r+500, r+1000]), None)
    B = Track(rows + [minute(T, (359+arc) % 360)], [], [], empty, None)
    return cases.Screen({a: A, b: B}, [a, b])


def ask(screen):
    return cases.issue(screen, *screen.tags, T)


class Edges(unittest.TestCase):
    def test_return_and_window(self):
        self.assertEqual(ask(example(7000)).early, 1)
        self.assertEqual(ask(example(7001)).early, 0)
        self.assertEqual(ask(example(17000)).early, 0)
        self.assertEqual(ask(example(17001)), "no sustained RC")
        for age in (34999, 95000):
            self.assertEqual(ask(example(age=age)), "no index buzz")
        self.assertEqual(ask(example(age=94999)).early, 1)

    def test_no_retry_and_no_short_fragment(self):
        s = example()
        a = s.db[s.tags[0]]
        e = a.buzz[0][1]
        a.rc.insert(0, (e, e+50))
        self.assertEqual(ask(s).early, 1)
        a.rc.insert(1, (e+1000, e+4000))
        self.assertEqual(ask(s), "no triplet early")

    def test_marks_and_copies(self):
        self.assertFalse(cases.triplets(np.array([0, 250, 600]), 0))
        self.assertFalse(cases.triplets(np.array([0, 1000, 3000]), 0))
        triples = cases.triplets(np.array([0, 251, 2251]), 0)
        self.assertEqual(len(triples), 1)
        b = np.array([15000, 15261, 17241])
        self.assertEqual(cases.copied(triples, b, 17241), "match")
        self.assertEqual(cases.copied(triples, b, 17240), "clear")
        self.assertEqual(cases.copied(triples, b+1, 20000), "clear")

    def test_only_the_followup_sees_target(self):
        s = example(arc=2)
        q = ask(s)
        self.assertAlmostEqual(cases.followup(s, q).y, 2)
        rows = s.db[s.tags[1]].minutes
        rows[-1] = rows[-1]._replace(sonar=True)
        s = cases.Screen(s.db, s.tags)
        self.assertEqual(ask(s), q)
        self.assertEqual(cases.followup(s, q), "exposure")
        rows.pop()
        s = cases.Screen(s.db, s.tags)
        self.assertEqual(ask(s), q)
        self.assertEqual(cases.followup(s, q), "missing")

    def test_planted_step(self):
        # Identical shared histories and total RC time, different return timing.
        sample = []
        for tag in ("199", "182", "186", "244", "255", "259"):
            for lag, angle in [(7000, 25), (7001, 15)]:
                s = example(delay=lag, arc=angle, tags=(tag+"a", tag+"b"))
                sample.append(cases.followup(s, ask(s)))
        mse = score.losses(score.forecast(sample))
        self.assertAlmostEqual(mse[3], 25)
        self.assertAlmostEqual(mse[4], 0)

    def test_clipped_loss(self):
        h = np.array([179., 5., 30.])
        w = np.array([0.25, 0.25, 0.5])
        d = np.array([1., -1., 0.5])
        self.assertAlmostEqual(gain_bound(np.array([180., 0., 35.]), h, d, w), 100)
        self.assertAlmostEqual(gain_bound(h-d, h, d, w), 0)


if __name__ == "__main__":
    unittest.main()
