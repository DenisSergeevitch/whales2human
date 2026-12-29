"""Checks for deletions.py against pinned summaries and constructed inputs."""
import argparse
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from math import comb
from pathlib import Path
import runpy
import unittest

api = runpy.run_path(str(Path(__file__).with_name("deletions.py")))
root = None


class Simple(unittest.TestCase):
    def test_all_ties(self):
        r = api["count"]({"d1":0, "d2":0})
        self.assertEqual(r["first"]["nonpositive"]["removed"], 0)
        self.assertIsNone(r["first"]["negative"])
        self.assertEqual(len(r["by_number_removed"]), 2)

    def test_never_drop_all(self):
        r = api["count"]({"d1":1, "d2":2})
        self.assertIsNone(r["first"]["nonpositive"])

    def test_invalid_day(self):
        text = "== R: x ==\n    2016-01-01: forecasts 1, pairs 1, max set 1, +1 to +0"
        with self.assertRaises(ValueError):
            api["extract"](text, "R")


class Pinned(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = api["snapshot"](root)
        cls.out = api["run"](cls.files)

    def test_all_removal_counts(self):
        # Independent calculation: choose every subset of the informative
        # dates directly and count ways of dropping zero dates analytically.
        score = self.files["experiments/recheck-closing-disjoint/score.txt"]
        for key, section in (("original","R"), ("recent_gap","B1")):
            days = api["extract"](score, section)
            for kind in ("pooled", "equal_dates"):
                for side, index in (("lower",3), ("upper",4)):
                    vals = [F(r[index], 1 if kind == "pooled" else r[2]) for r in days.values()
                            if r[index]]
                    zero = len(days)-len(vals)
                    counters = [Counter() for _ in days]
                    for n in range(len(vals)+1):
                        for retained in combinations(vals, n):
                            v = sum(retained)
                            name = "negative" if v < 0 else "positive" if v > 0 else "zero"
                            for z in range(zero+1):
                                if n+z:
                                    counters[len(days)-n-z][name] += comb(zero,z)
                    self.assertEqual(counters, self.out["pacific"][key][kind][side]["by_number_removed"])

    def test_thresholds(self):
        for k, mode, expected in [
                ("original","pooled",[(6,7),(7,1),(8,7),(9,1)]),
                ("original","equal_dates",[(4,7),(4,5),(6,3),(6,3)]),
                ("recent_gap","pooled",[(1,2),(2,1),(2,3),(3,1)]),
                ("recent_gap","equal_dates",[(1,2),(2,1),(2,3),(2,1)])]:
            seq = [self.out["pacific"][k][mode][s]["first"][t]
                   for s in ("lower","upper") for t in ("nonpositive","negative")]
            self.assertEqual([(v["removed"],v["subsets"]) for v in seq], expected)

    def test_two_dates(self):
        days = api["extract"](self.files["experiments/recheck-closing-disjoint/score.txt"],"B1")
        for day in ("1985-04-16","2013-02-16"):
            self.assertEqual(days[day][-3:], (1,1,1))
            days.pop(day)
        self.assertEqual(tuple(map(sum,zip(*days.values())))[-3:], (39,-1,0))
        days.pop("1989-05-02")
        self.assertEqual(tuple(map(sum,zip(*days.values())))[-3:], (37,-1,-1))

    def test_same_dates(self):
        subset = self.out["pacific"]["common_dates"]
        self.assertEqual((subset["forecasts"],subset["pairs"],subset["extra_hits"]), (112,58,[3,4]))
        self.assertEqual(subset["pooled"]["lower"]["first"]["nonpositive"]["removed"],3)

    def test_caribbean(self):
        for k,n in (("original",132), ("screened",127)):
            r = self.out["caribbean_"+k]
            self.assertEqual(r["forecasts"], n)
            self.assertEqual(r["tied_dates"], ["2015-03-19"])
            self.assertEqual(r["first"]["nonpositive"]["removed"], 7)
            self.assertIsNone(r["first"]["negative"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path)
    opts, extra = parser.parse_known_args()
    root = opts.snapshot
    unittest.main(argv=[__file__, *extra])
