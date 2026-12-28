"""Small independent checks. Does not need whale recordings."""

import random
import sys
import unittest
from dataclasses import replace
from fractions import Fraction as F
from itertools import product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ceiling import PAIRS, R, bracket, numerator, parse, psd
from may import UNIT, choice_ratio, proof, solve_pair
from pilot import scale, shifted
from roster import Call, T, examples, features, plan, windows


class Contracts(unittest.TestCase):
    def test_equal_both(self):
        goal = UNIT // 200
        for pairs, expected in [
            ([(2, 0), (0, 2)], "mixture"),
            ([(1, 0), (0, 1)], "blocked"),
            ([(1, 1), (0, 0)], "single"),
            ([(1, 0), (2, 0)], "blocked"),
        ]:
            a, b = np.array(pairs, dtype=np.int64).T
            n = np.ones(len(a), dtype=np.int64)
            args = (a * goal, n, b * goal, n)
            reply = solve_pair(*args)
            self.assertEqual(reply[0], expected)
            proof(*args, reply)

    def test_variable_denominators(self):
        rng = random.Random(114)
        for repeat in range(64):
            blocks = []
            for j in range(3):
                lim = 10**17 if repeat % 2 else 99
                block = [(rng.randint(-lim, lim), rng.randint(12, 52)) for _ in range(4)]
                blocks.append(block)
            arrays = [np.array(z, dtype=np.int64) for z in blocks]
            a, b = choice_ratio([(q[:, 0, None], q[:, 1, None]) for q in arrays])
            exact = max(F(sum(k for k, n in z), sum(n for k, n in z)) for z in product(*blocks))
            self.assertEqual(exact, F(int(a[0]), int(b[0])))

    def test_deliberate_overflow_guard(self):
        with self.assertRaises(OverflowError):
            choice_ratio([(np.array([[1]]), np.array([[300]]))])
        with self.assertRaises(ValueError):
            choice_ratio([(np.array([[0]]), np.array([[0]]))])

    def test_psd_singular_and_bad(self):
        self.assertTrue(psd([[1, 1], [1, 1]]))
        self.assertTrue(psd([[0, 0], [0, 9]]))
        self.assertFalse(psd([[0, 1], [1, 1]]))
        self.assertFalse(psd([[1, 3], [3, 1]]))

    def test_tangent_dominates_every_other_blend(self):
        rng = random.Random(3814)
        for _ in range(64):
            p = [rng.randrange(0, 101) for j in range(5)]
            y = rng.choice([0, 100])
            cell = parse([1, *[(v - y) ** 2 for v in p], *[(p[i] - p[j]) ** 2 for i, j in PAIRS]])

            def weights():
                splits = sorted([0, R] + [rng.randrange(R) for j in range(4)])
                return [b - a for a, b in zip(splits, splits[1:])]

            x, z = weights(), weights()
            plane = numerator(cell, 0, x, True)
            actual = numerator(cell, 0, z, False)
            a = sum(t * v for t, v in zip(z, p))
            b = sum(t * v for t, v in zip(x, p))
            self.assertEqual(actual, (R * (p[0] - y)) ** 2 - (a - R * y) ** 2)
            self.assertEqual(sum(t * v for t, v in zip(z, plane)) - R * actual, R * (a - b) ** 2)

    def test_bad_witnesses(self):
        point = [R, 0, 0, 0, 0]
        cell = parse([1] + [0] * 15)
        rows = [[cell] * 4]
        witness = dict(
            ref=0,
            group=["1", "0", "0", "0"],
            feasible=[dict(mass="1", state=0, blend=point)],
            tangents=[point],
        )
        self.assertEqual(bracket(rows, witness)["low"], 0.0)
        for override in [
            dict(group=["2", "-1", "0", "0"]),
            dict(tangents=[]),
            dict(tangents=[[R + 1, -1, 0, 0, 0]]),
            dict(feasible=[dict(mass="1", state=1, blend=point)]),
        ]:
            with self.assertRaises(ValueError):
                bracket(rows, {**witness, **override})

    def test_polynomial_maps(self):
        def at(q, t):
            return sum(u * t**i for i, u in enumerate(q))

        q = [1, -3, 5, 9, 7]
        x = F(2, 3)
        for k in range(7):
            self.assertEqual(at(shifted(q), k), at(q, k + 1))
            self.assertEqual(at(scale(q, x), k), x.denominator**4 * at(q, k * x))
            self.assertEqual(at(shifted(q[::-1]), k), (1 + k) ** 4 * at(q, F(1, 1 + k)))

    def test_prefix_and_cutoff(self):
        def call(i, t, v):
            return Call(i, "R", v, t, (T // 8, T // 4), (t, t + T // 8, t + 3 * T // 8))

        old = call(1, 0, 2)
        w = call(2, 4 * T, 1)
        j = call(3, 4 * T + T // 2, 2)
        cue = replace(j, clicks=(j.t, j.t + T // 6, j.t + 3 * T // 8), gaps=(T // 6, 5 * T // 24))
        hist = [old, w, cue]
        self.assertEqual(plan(w, hist), (5 * T, 1))
        self.assertIsNone(plan(w, [old, w, j]))
        self.assertEqual(plan(w, [old, w]), (5 * T, 0))
        self.assertEqual(
            features(hist, 1, 5 * T),
            features([old, w, replace(cue, clicks=cue.clicks + (8 * T,))], 1, 5 * T),
        )
        self.assertIsNone(features([old, w, replace(cue, clicks=cue.clicks[:2])], 1, 5 * T))

        def pairs(delta, role):
            data = {"test": [*hist, call(4, 5 * T + T // 5 + delta, role)]}
            ws = windows(data, ["test"])
            return [r for r in examples(data, ws, ["test"])[0] if r.opener == w.i]

        self.assertEqual(pairs(0, 2), [])
        self.assertEqual(pairs(0, 1), [])
        self.assertEqual(pairs(1, 2)[0].x, pairs(1, 1)[0].x)
        self.assertEqual(pairs(2 * T, 1)[0].w2, 1)
        self.assertEqual(pairs(2 * T + 1, 1)[0].w2, 0)


if __name__ == "__main__":
    unittest.main()
