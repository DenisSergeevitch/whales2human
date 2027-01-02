"""Small falsification and boundary tests, no field input."""

import copy
from fractions import Fraction as F
from itertools import combinations, product
import json
from math import ceil
from pathlib import Path
import random
import sys
import unittest
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bands
import clocks
from budget import savings
from certificate import verify_clock
from deadlines import credits
from deletions import solve
from dense import grouped, online
from forecast import fit_past, sample_at
from kinematic import Fit, root_interval, line_witness
from movement import Window, reward
from observations import Start, Series, candidates, chain, TICKS, vote
from offline import verify
from order import restrictions, optimal, SCALE
from rivals import robust_prefix
from transfer import disjoint


class IntervalTest(unittest.TestCase):
    def test_closed_conflict(self):
        # Required lower bound at 0 equals the reachable upper at 1.
        a = clocks.Row(1, 0, 2, -4)
        b = clocks.Row(2, 1, 4, 1)
        self.assertEqual(clocks.implication_graph([a, b], 8)[0][0], 0)
        c = clocks.Row(2, 1, 4, 0)
        self.assertEqual(clocks.implication_graph([a, c], 8)[0][0], 2)
        self.assertRaises(ValueError, clocks.envelope, [a, c], 8, 1)

    def test_gap_not_convexified(self):
        pts = [clocks.Row(1, -2, 5, -5), clocks.Row(2, 0, 4, -4)]
        self.assertEqual(
            clocks.scores(pts, 8, lambda i, s: (0, int(s == (1 if i == 1 else -1)))), {(0, 1)}
        )
        self.assertIsNone(clocks.closure(pts, 3))
        self.assertEqual(clocks.query(pts, 3, 2), clocks.EMPTY)

    def test_one_wrong_anchor(self):
        cells = [clocks.Row(1, 0, 0, -5), clocks.Row(2, 0, 3, -2)]
        self.assertEqual(clocks.query(cells, 4, 2), 1)
        self.assertEqual(clocks.query(cells, 4, 2, True), 0)
        self.assertEqual(clocks.query(cells, 4, 1, True), 1)

    def test_disconnected_bands(self):
        self.assertEqual(
            clocks.union([(1, 1), (2, 2), (3, 4), (4, 6), (10, 8)]), [(1, 1), (2, 2), (3, 6)]
        )

    def test_score_against_every_naming(self):
        rng = random.Random(1338)
        for n in range(1, 8):
            for _ in range(10):
                rows = [
                    clocks.Row(i, i - 3, rng.randrange(-8, 9), rng.randrange(-8, 9))
                    for i in range(n)
                ]
                valid = []
                for b in range(1 << n):
                    try:
                        clocks.envelope(rows, 3, b)
                        valid.append(b)
                    except ValueError:
                        pass
                joint = clocks.scores(rows, 3, lambda k, s: (int(s == 1), int(s == -1) * (k - 3)))
                self.assertEqual(
                    joint,
                    {
                        (p.bit_count(), sum(i - 3 for i in range(n) if not p >> i & 1))
                        for p in valid
                    },
                )
                for i in range(n):
                    names = {p >> i & 1 for p in valid}
                    self.assertEqual(
                        clocks.query(rows, 3, i),
                        {(): 2, (0,): -1, (1,): 1, (0, 1): 0}[tuple(sorted(names))],
                    )

    def test_closure_flow_matches_brute_force(self):
        r = random.Random(4581)
        for depth, ref in product((True, False), repeat=2):
            for j in range(15):
                obs = [
                    Start(
                        i,
                        F(43200 + i * 20),
                        F(43200 + i * 20) + F(r.randrange(-100, 101), 80),
                        F(r.randrange(600)),
                    )
                    for i in range(6)
                ]
                table = {i: (F(r.randrange(50), 100), F(r.randrange(80), 100)) for i in range(6)}
                sys1 = restrictions(obs, depth, ref)
                ans = optimal(sys1, 50, table, ref)
                trial = []
                for roles in product((0, 1), repeat=6):
                    lower = []
                    u = []
                    for (k, t, lo, hi), role in zip(sys1[0], roles):
                        (lower if role == 0 else u).append((t, lo if role == 0 else hi))
                    if ref:
                        lower.append((F(43200), -1))
                        u.append((F(43200), 1))
                    if all(a <= b + abs(t - v) / 20000 for t, a in lower for v, b in u):
                        trial.append(sum(ceil(SCALE * table[i][s]) for i, s in enumerate(roles)))
                self.assertEqual(ans[0] if ans else None, max(trial, default=None))

    def test_disjoint_is_weaker(self):
        # Test the matching dual separately on a realizable star.
        obs = [Start(1, F(0), F(-1), F(0)), Start(2, F(2), F(3), F(0)), Start(3, F(4), F(5), F(0))]
        system = restrictions(obs, False, False)
        v = {1: (F(4, 10), 0), 2: (0, F(2, 10)), 3: (0, F(2, 10))}
        r = disjoint(v, system)
        self.assertEqual((r["separate_net"], r["shared_net"]), (600000000, 400000000))


class GeometryTest(unittest.TestCase):
    def test_alternative_clock_must_reach_the_same_bound(self):
        from unittest.mock import patch
        from kinematic import realize
        ev = [Start(1, F(43200), F(43201), F(0), F(0), F(0))]
        w = {1: (1, 0)}
        winning = 1, {1: 1}, {1: F(0)}
        with patch("kinematic.line_witness", side_effect=[None, [(0, 1500)]]) as test:
            self.assertTrue(realize(ev, w, 3, False, winning, 1))
            self.assertEqual(test.call_count, 2)
        with patch("kinematic.line_witness", return_value=None) as test:
            self.assertFalse(realize(ev, w, 3, True, winning, 1))
            self.assertEqual(test.call_count, 1)
            self.assertRaises(ValueError, realize, ev, w, 3, False, (2, {}, {}), 1)

    def test_half_unit_extrema(self):
        # x+y=4, x−y=2 is one point, including both interval ends.
        self.assertEqual(bands.tight((-12, 12, -12, 12, 4, 4, 2, 2)), (3, 3, 1, 1, 4, 4, 2, 2))
        self.assertIsNone(bands.tight((-4, 2, -4, 4, 4, 4, 2, 2)))
        self.assertRaises(ValueError, bands.tight, (-4, 4, -4, 4, 0, 1, 0, 4))

    def test_projection_oracle(self):
        # All facets are axis parallel or at 45 degrees, with even diagonal
        # intercepts. Every vertex is integral in these units.
        rng = random.Random(3315)
        for _ in range(150):
            a, b = sorted(rng.choices(range(-6, 7), k=2))
            c, d = sorted(rng.choices(range(-6, 7), k=2))
            p, q = sorted(rng.choices(range(-12, 13, 2), k=2))
            m, n = sorted(rng.choices(range(-12, 13, 2), k=2))
            pts = [
                (x, y, x + y, x - y)
                for x in range(a, b + 1)
                for y in range(c, d + 1)
                if p <= x + y <= q and m <= x - y <= n
            ]
            exact = tuple(v for f in zip(*pts) for v in (min(f), max(f))) if pts else None
            self.assertEqual(bands.tight((a, b, c, d, p, q, m, n)), exact)

    def test_clock_motion_and_unordered(self):
        a = Start(1, F(0), F(1), F(0))
        b = Start(2, F(1), F(0), F(0))
        self.assertRaises(ValueError, bands.extrema, [a, b], {})
        b = Start(2, F(1), F(2), F(0))
        verify_clock([a, b], {1: F(0), 2: F(0)})
        self.assertRaises(ValueError, verify_clock, [a, b], {1: F(0), 2: F(1, 100)})

    def test_kinematics_against_solver(self):
        rng = random.Random(2050)
        for _ in range(13):
            obs = [
                Start(
                    i,
                    F(43200 + 25 * i),
                    F(43200 + 25 * i) + F(rng.randint(-8, 8), 10),
                    F(rng.randint(0, 80)),
                )
                for i in range(1, 6)
            ]
            obj = {k: (rng.randint(-3, 3), rng.randint(-3, 3)) for k in range(1, 6)}
            f = Fit(obs)
            a = bands.extrema(obs, {"gain": obj})
            self.assertEqual(a is not None, f.possible())
            if a:
                self.assertEqual(a["role"], f.forcing())
                self.assertEqual(a["gain"], [x[0] for x in f.span(obj)])

    def test_speed_can_kill_a_depth_only_clock(self):
        ev = [Start(1, F(43199), F(43200), F(1000)), Start(2, F(43201), F(43201), F(0))]
        self.assertIsNotNone(bands.extrema(ev, {}, bands.Limits(v=None, ppm=0, offset=0)))
        self.assertIsNone(bands.extrema(ev, {}, bands.Limits(ppm=0, offset=0)))

    def test_line_and_vertical(self):
        obs = [Start(i, F(100 * i), F(100 * i + 1), F(0), F(0), F(0)) for i in range(2)]
        shifts = {0: F(0), 1: F(0)}
        self.assertIsNotNone(line_witness(obs, {0: 1, 1: 1}, shifts, 3))
        obs[1] = Start(1, F(100), F(101), F(0), F(400), F(400))
        self.assertIsNone(line_witness(obs, {0: 1, 1: 1}, shifts, 3))
        self.assertLess(root_interval(F(2)) ** 2, 2)
        self.assertGreater(root_interval(F(2), True) ** 2, 2)
        self.assertEqual(root_interval(F(9)), 3)

    def test_whole_group_removal(self):
        ev = [Start(i, F(40 * i + 43000), F(40 * i + 43001), F(80)) for i in range(1, 7)]
        links = {i: (i + 1) // 2 for i in range(1, 7)}
        w = {1: (1, 2), 3: (-4, 3), 5: (2, 1)}
        by_loss = solve(ev, links, w, 2)
        for n in range(3):
            ideal = min(
                grouped([e for e in ev if links[e.key] not in omit], links, bands.Limits(), w)[0][0]
                for omit in combinations((1, 2, 3), n)
            )
            self.assertEqual(by_loss[n][0], ideal)
        expected = online(ev, links, bands.Limits())
        got = robust_prefix(ev, links)
        self.assertEqual(expected, {k: v[:2] for k, v in got.items()})


class TimingAndScoreTest(unittest.TestCase):
    def test_strict_gap(self):
        t = np.arange(5) * TICKS
        altered = t.copy()
        altered[-1] += TICKS // 500
        self.assertEqual(candidates(t, altered, TICKS), [])
        altered[-1] -= 1
        self.assertEqual(candidates(t, altered, TICKS), [(0, 0)])
        self.assertEqual(candidates(t, t + TICKS * 3, TICKS), [])
        self.assertEqual(candidates(t, t - TICKS * 3, TICKS), [(0, 0)])

    def test_prefix_cut(self):
        t = np.arange(14, dtype=float)
        seeds = [(i, i) for i in range(10)]
        self.assertEqual(chain(t, t, seeds, cut=10.99), [])
        self.assertEqual(len(chain(t, t, seeds, cut=11)[0]), 12)
        future = t.copy()
        future[-2:] += 5
        self.assertEqual(chain(future, future, seeds, cut=11), chain(t, t, seeds, cut=11))

    def test_symmetric_votes(self):
        a = np.arange(7, dtype=float)
        b = np.array([0.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0])
        self.assertEqual(vote(a, b, (1, 1), "start"), 1)
        self.assertEqual(vote(b, a, (1, 1), "start"), -1)
        self.assertEqual(vote(a, a, (1, 1), "start"), 0)

    def test_no_target_or_future_in_features(self):
        def seq(shift):
            return Series(
                1000.4 + 60 * np.arange(10) + shift,
                np.arange(10.0),
                np.arange(10),
                np.zeros(10),
                np.zeros(10),
                np.arange(10),
            )

        series = seq(0), seq(25)
        t = series[0].times[6]
        marks = [np.array([t - 125, t - 65, t - 5, t]), np.array([t - 5, t])]
        r = sample_at(series, marks, 0, 6, origin=0)
        self.assertEqual(r.features[-4:], (0.01, 0.01, 0, 0))
        self.assertEqual(r.companion, 4)
        series[0].strokes[6:] = 0
        series[0].depth[6:] += 10
        series[1].strokes[5:] = 55
        series[1].depth[5:] += 7
        r2 = sample_at(series, marks, 0, 6, origin=0)
        self.assertNotEqual(r.y, r2.y)
        self.assertEqual(r.features, r2.features)

    def test_prefix_logistic(self):
        x = np.array([[1.0, i / 10] for i in range(14)])
        y = np.array([0, 1] * 7)
        fit = fit_past(x, y)
        y[8:] = 1 - y[8:]
        new = fit_past(x, y)
        self.assertEqual(fit[0], 0.5)
        np.testing.assert_allclose(fit[:9], new[:9], atol=0, rtol=0)
        self.assertNotEqual(fit[9], new[9])

    def test_role_switch_changes_target(self):
        a = Window(0, (2, 3, 4, 1), (2, 3, 4, 3), True, False, 1, 0)
        b = Window(25, (1, 2, 3, 5), (0, 0, 1, 1), False, True, 1, 0)
        self.assertEqual(reward([a, b], -1)["R-S"], 2)
        self.assertEqual(reward([a, b], 1)["R-S"], -2)

    def test_double_count(self):
        possible = list(credits([(1, (0, 1)), (2, (0, 2))], [F(5), F(1), F(2)]))
        self.assertEqual(len(possible), 2)
        for w, n in possible:
            self.assertEqual(n, 1)
            self.assertEqual(sum(a + b for a, b in w.values()), 8)

    def test_upper_gain(self):
        self.assertEqual(savings(0.5, 1)["double"], F(5, 36))
        self.assertEqual(savings(0.5, 0)["rise_only"], 0)
        self.assertEqual(savings(0.5, 0)["perfect"], F(1, 4))

    def test_offline_negative_controls(self):
        d = json.loads((HERE / "order-certificate.json").read_text())
        verify(d)
        for typ in ("under", "clock", "amount", "claim", "conflict", "self", "row"):
            trial = copy.deepcopy(d)
            arc = trial["conflicts"][0]
            if typ == "clock":
                arc[3] = 50000
            elif typ == "under":
                trial["choices"][arc[0]][1] = trial["choices"][arc[0]][0] - 1
            elif typ == "amount":
                arc[2] += 1
            elif typ == "claim":
                trial["ceiling_numerator"] -= 1
            elif typ == "conflict":
                trial["choices"][arc[0]][2] = trial["choices"][arc[1]][2] = 0
            elif typ == "self":
                arc[1] = arc[0]
            else:
                trial["choices"].pop()
            with self.assertRaises(ValueError, msg=typ):
                verify(trial)


if __name__ == "__main__":
    unittest.main()
