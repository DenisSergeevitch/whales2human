"""Synthetic cases only. python3 -I -m unittest discover -s ."""

import runpy
import unittest
from itertools import product
from pathlib import Path

p = Path(__file__).with_name("run.py")
r = runpy.run_path(str(p)) if p.exists() else {}


class Test(unittest.TestCase):
    def test_gate_and_late(self):
        self.assertIn("screen", r.keys())
        b = (0, 300000, 600000, 780000, 940000)
        a = (320000, 513000, 693000)
        for tail in [(), (1100000,)]:
            self.assertEqual(r["screen"](b + tail, [a]), "E")
            self.assertEqual(r["screen"](b + tail, [(970000, 1150000)]), "U")
            self.assertEqual(r["screen"](b + tail, [a + (1100000,)]), "E")
        self.assertEqual(r["screen"](b, [(150000, 440000)]), "busy")
        self.assertEqual(r["screen"](b, [(319999, 513000)]), "margin")
        self.assertEqual(r["screen"](b, [(450000, 602999)]), "collision")
        self.assertEqual(r["screen"](b, [(450000, 603000)]), "E")
        self.assertEqual(r["screen"](b, [(400000, 940001)]), "short")
        self.assertEqual(r["screen"](b, [(350000, 650000, 950000)]), "E")
        self.assertEqual(r["screen"](b, [(200000, 500000, 800000)]), "echo")
        self.assertEqual(r["screen"](b, [(825000, 921000)]), "late")
        self.assertEqual(r["screen"](b, [(0, 111000)]), "start")

    def test_edge(self):
        f = r["distance"]
        a = (0, 100000, 200000, 300000, 400000)

        def other(delta, gap):
            return tuple(delta + j * gap for j in range(5))

        self.assertIsNotNone(f(a, other(2000000, 120000)))
        self.assertIsNotNone(f(a, other(120000000, 120000)))
        self.assertIsNone(f(a, other(120000001, 120000)))
        self.assertIsNone(f(a, other(2000000, 120001)))
        self.assertIsNone(f(a, other(1999999, 100000)))

    def test_future(self):
        f = r["arms"]
        b = (0, 300000, 600000, 780000, 940000)
        x = {1: b, 2: (950000, 1095000)}
        y = {1: b + (1100000,), 2: x[2]}
        self.assertEqual(f(x, "main")[0], f(y, "main")[0])
        self.assertEqual(f(y, "main")[0], {1: "U"})
        self.assertEqual(f(x, "main")[1]["move"], 0)
        self.assertEqual(f(y, "main")[1]["move"], 1)
        a = {1: b + (1095000,), 2: x[2]}
        self.assertEqual(f(a, "six")[0], {})

    def test_candidate(self):
        f = r["lead"]
        self.assertFalse(f(19, 4, 10, [5], 0))
        self.assertFalse(f(20, 3, 5, [0], 1))
        self.assertTrue(f(20, 3, 5, [1], 4.9))
        self.assertFalse(f(20, 3, 5, [1], 5))
        self.assertFalse(f(20, 3, 5, [None], 0))

    def test_assignment(self):
        self.assertIn("solve", r.keys())
        # Check all 2x2 graphs and all outcomes by brute force, including ties.
        for flags in product(range(2), repeat=4):
            costs = {(i // 2, i % 2): i + 1 for i, ok in enumerate(flags) if ok}
            for y in product(range(2), repeat=4):
                options = []
                for picks in product(range(3), repeat=2):
                    edges = [(i, j) for i, j in enumerate(picks) if j < 2]
                    if len({j for i, j in edges}) != len(edges) or any(
                        e not in costs for e in edges
                    ):
                        continue
                    options.append(
                        (
                            len(edges),
                            sum(y[i] - y[2 + j] for i, j in edges),
                            sum(costs[e] for e in edges),
                        )
                    )
                k = max(o[0] for o in options)
                keep = [x for n, x, c in options if n == k]
                for mode, want in [
                    ("lo", min(keep)),
                    ("hi", max(keep)),
                    ("near", min(c for n, v, c in options if n == k)),
                ]:
                    pairs = r["solve"](costs, y[:2], y[2:], mode)
                    self.assertEqual(len(pairs), k)
                    self.assertEqual(
                        sum(
                            costs[i, j] if mode == "near" else y[i] - y[2 + j]
                            for i, j in pairs
                        ),
                        want,
                    )


if __name__ == "__main__":
    unittest.main()
