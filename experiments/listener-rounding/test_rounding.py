"""Synthetic checks with no field data or compiler required."""
from fractions import Fraction
from itertools import product
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from diagnostics import decisive
from release import CUTS, Record, UNIT, preimage, rounded
from search import bands, partition, score
from verify import check_file, gap_bounds, words
from weekly import State, change, extreme, quantile, strata
from tails import enclosure, rates, tail


def file(t, z=0, optional=(), splits=(12,)):
    t = np.asarray(t, float)
    z = np.broadcast_to(z, t.shape)
    flags = np.zeros(len(t), int)
    flags[list(optional)] = 1
    i = np.argsort(t)
    return Record("synthetic", 0, splits, (), t[i], np.rint(z[i]*UNIT).astype("i8"), flags[i])


def tested(f):
    leaves = list(partition(f))
    check_file(f, leaves, True)
    return leaves


class Detector(unittest.TestCase):
    def test_decimal_boundaries(self):
        for (c, d), width in zip(CUTS, (104859, 335546)):
            a, b = preimage(c, d)
            self.assertEqual(int(b.view("u4")) - int(a.view("u4")) + 1, width)
            self.assertEqual(rounded(c, d), c)
            self.assertTrue(a < c < b)
            self.assertEqual(rounded(np.nextafter(c, b), d), c)

    def test_minimum_and_angular_edges(self):
        self.assertFalse(tested(file([]))[0].roster)
        f = file(np.arange(30) / 2, optional=[29])
        self.assertEqual(set(bands(f)), set(range(-5, 6)))
        a, b = tested(f)
        self.assertFalse(a.roster)
        self.assertEqual(b.roster[0][0], -5)
        moved = file(np.arange(30) / 2, z=-0.000001)
        self.assertEqual(tested(moved)[0].roster[0][0], -6)
        wrap = file(np.arange(30) / 2, z=179)
        self.assertEqual(tested(wrap)[0].roster[0][0], -180)

    def test_gap_boundaries_and_splitting_a_gap(self):
        for end in (0.25, 1.6):
            self.assertEqual(gap_bounds(np.array([0., end]), np.ones(2, bool)), (0, 0))
        t = np.r_[np.arange(21)/2, 10 + 2*np.arange(1, 10), .25]
        a, b = tested(file(t, optional=[30]))
        self.assertEqual(len(a.roster), 1)
        self.assertFalse(b.roster)

    def test_failed_winner_suppresses_only_below_thirteen(self):
        t = np.r_[np.arange(31)/10, 60+np.arange(30)/2]
        for c in (12, 13):
            z = np.repeat([-5, 5, c-5, c+5], [16, 15, 14, 16])
            row = tested(file(t, z))[0].roster
            self.assertEqual([j for j, _ in row], [] if c == 12 else [13])

    def test_left_closed_bins(self):
        t = np.array([0, 4.999, 5, 59.99, 60, 60.1, 119.99, 120])
        self.assertEqual(words(t, [12]), (1 + (1 << 12),))

    def test_optional_pair_neither_works_alone(self):
        f = file(np.r_[np.arange(30)/2, 35, 60, 60.5], optional=[30, 31, 32])
        p = tested(f)
        self.assertEqual(set(decisive(f, p, False)), {2, 4})
        values = [next(score(q.roster, f.splits)[1] for q in p if m & ~q.free == q.on)
                  for m in range(8)]
        self.assertEqual(values[:-2], [-3]*6)
        self.assertEqual(values[-2:], [-2, -2])

    def test_one_bit_shared_by_two_starts(self):
        f = file(np.r_[np.arange(30)/2, 100.125, 100.25], optional=[31], splits=(12, 31))
        leaves = tested(f)
        self.assertEqual([score(r.roster, f.splits) for r in leaves], [(2, -3), (2, -3)])
        self.assertEqual(set(decisive(f, leaves, False)), set())
        self.assertEqual(set(decisive(f, leaves, True)), {1})

    def test_mixed_suppression_and_overlapping_starts(self):
        rng = np.random.default_rng(344)
        for _ in range(32):
            t = 40 + np.cumsum(rng.choice([.125, .25, .5, .625, 1.75], 130))
            z = (rng.normal(0, 4, 130) + rng.choice([-12, 0, 12], 130)) % 360 - 180
            tested(file(t, z, rng.choice(130, 6, replace=False), (12, 31)))


class Ratios(unittest.TestCase):
    def test_week_can_vanish(self):
        table = {0: [State(4, -2, ()), State(5, 3, ())],
                 1: [State(0, 0, ()), State(2, 1, ())],
                 2: [State(7, -3, ()), State(6, -2, ())]}
        self.assertEqual(len(list(strata(table))), 2)
        for panel in strata(table):
            live = [row for row in panel if row[0].n]
            weights = np.array([x for x in product(range(3), repeat=len(live)) if sum(x)])
            for sign in (-1, 1):
                n, d, _ = extreme(panel, weights, sign)
                for i, w in enumerate(weights.tolist()):
                    candidates = [Fraction(sum(x*s.d for x, s in zip(w, state)),
                                           sum(x*s.n for x, s in zip(w, state)))
                                  for state in product(*live)]
                    best = (max if sign > 0 else min)(candidates)
                    self.assertEqual(change(d[i], n[i]), best*Fraction(25, 3))

    def test_integer_law_and_probability_enclosure(self):
        for m in ([0], [1, -1], [-2, 0, 2], [-3, -3, 4, 5, 0], [7, 5], [-9, 2, 3, 8]):
            k = len(m)
            p = Fraction(sum(sum(s) <= 0 for s in product(m, repeat=k)), k**k)
            self.assertEqual(tail(m), p)
            a, b = enclosure(m)
            self.assertLessEqual(a, p)
            self.assertGreaterEqual(b, p)
        # More than one limb. For a symmetric two-point law exact ties count.
        from math import comb
        m = [-1, 1] * 27
        self.assertEqual(tail(m), Fraction(2**54 + comb(54, 27), 2**55))

    def test_weekly_tail_extrema(self):
        panel = [[State(n, d, ()) for n, d in options]
                 for options in [[(2, 1), (3, -5)], [(5, 0), (4, 4)], [(3, -3), (2, 2)]]]
        for sign, both in zip((1, -1), rates(panel)):
            brute = [tail([12*s.n + sign*25*s.d for s in group]) for group in product(*panel)]
            self.assertEqual(both, (min(brute), max(brute)))

    def test_percentile_interpolation(self):
        d = np.arange(-2000, 2000)
        n = np.arange(3000, 7000)
        for q in (1, 39):
            target = np.percentile(100*d/(12*n), q*2.5, method="linear")
            self.assertAlmostEqual(float(quantile(d, n, q)), target, places=12)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    unittest.main()
