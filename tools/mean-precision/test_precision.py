"""Checks for precision.py against pinned summaries and constructed inputs."""
import argparse
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
import tempfile
from pathlib import Path
import runpy
import unittest

api = runpy.run_path(str(Path(__file__).with_name("precision.py")))
root = None


class Model(unittest.TestCase):
    def test_singleton(self):
        c = api["coefficients"]([("day", "whale", "block")])
        self.assertEqual(api["equivalent"](c, (0, F(1, 2), F(1, 2))), 1)

    def test_balanced(self):
        rows = [(day, tag, 0) for day in "ab" for tag in "xy"]
        a, b = (api["coefficients"](rows, flag) for flag in (False, True))
        self.assertEqual(a, b)
        self.assertIsNone(api["crossing"](a, b))

    def test_bad_design(self):
        for shares in [(1, 1), (F(-1, 4), 0), (0,)]:
            with self.assertRaises(ValueError):
                api["equivalent"]((F(1, 3), 1, 1), shares)
        for weights in [(0, 0), (-1, 2), (1,)]:
            with self.assertRaises(ValueError):
                api["squares"]("ab", weights)

    def test_changed_input(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / next(iter(api["PINS"]))
            p.parent.mkdir(parents=True)
            p.write_bytes(b"changed")
            with self.assertRaises(ValueError):
                api["snapshot"](Path(d))


class Published(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = api["snapshot"](root)
        cls.rows = api["w02"](cls.files)
        cls.out = api["run"](cls.files)

    def test_links(self):
        counts = Counter(tuple(i == j for i, j in zip(a, b))
                         for a, b in combinations(self.rows, 2))
        self.assertEqual(counts, {(1, 1, 1):128, (1, 0, 1):45, (0, 1, 1):69,
                                  (0, 0, 1):205, (0, 0, 0):543})

    def test_covariance_direct(self):
        # Directly form each unordered pair's contribution, including all
        # applicable shared effects. Each diagonal contributes its weight squared.
        for key in ("per_trip", "per_date"):
            days = Counter(x[0] for x in self.rows)
            weights = [F(1, 45 if key == "per_trip" else 7 * days[r[0]]) for r in self.rows]
            for case in self.out["w02"]:
                d, w, b = (F(case[k]) for k in ("date", "wearer", "group"))
                v = sum(x*x for x in weights)
                for i, j in combinations(range(45), 2):
                    a, z = self.rows[i], self.rows[j]
                    cov = d*(a[0] == z[0]) + w*(a[1] == z[1]) + b*(a[2] == z[2])
                    v += 2*weights[i]*weights[j]*cov
                self.assertAlmostEqual(float(1/v), case[key], places=11)

    def test_crossover(self):
        d = F(self.out["day_only_crossing"])
        self.assertEqual(d, F(38655, 178207))
        a, b = (api["coefficients"](self.rows, flag) for flag in (False, True))
        self.assertEqual(api["equivalent"](a, (d, 0, 0)), api["equivalent"](b, (d, 0, 0)))
        self.assertLess(a[0], b[0])
        self.assertGreater(a[1], b[1])

    def test_caribbean(self):
        for key, n, src, days in [("original", 162, 12548, 8974), ("screened", 155, 11441, 8119)]:
            for kind, total in (("source", src), ("date", days)):
                counts = self.out["w01"][key][kind]
                self.assertEqual(counts["equivalent"]["0"], n)
                for q, value in counts["equivalent"].items():
                    self.assertAlmostEqual(value, n*n / (n + float(F(q))*(total-n)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path)
    opts, extra = parser.parse_known_args()
    root = opts.snapshot
    unittest.main(argv=[__file__, *extra])
