"""Checks for dates.py against pinned summaries and constructed inputs."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as F
from io import StringIO
from itertools import combinations
from pathlib import Path
import runpy
import unittest

api = runpy.run_path(str(Path(__file__).with_name("dates.py")))
root = None


class Small(unittest.TestCase):
    def test_balanced(self):
        self.assertEqual(api["profile"]({"x":3, "y":3})["balanced_groups"], 2)
        with self.assertRaises(ValueError):
            api["profile"]({"x":0})

    def test_zero_and_opposite(self):
        x = {"a":F(1), "b":F(-1), "c":F(0)}
        self.assertEqual(api["flips"](x, ())["at_least"], 6)
        self.assertEqual(api["flips"](x, {"a","b"})["at_least"], 4)

    def test_equal_ids_not_a_join(self):
        trips = [dict(date="a", tag="x", dialogue_row=99)]
        calls = [dict(date="b", tag="y", source_row=99)]
        self.assertEqual(api["common"](trips, calls)["date"]["trips"], 0)


class Pinned(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = api["snapshot"](root)
        cls.out = api["run"](cls.files)

    def test_dates(self):
        for key,n,top,sq in (("all",162,124,8974), ("all_screened",155,119,8119),
                             ("matched",132,112,7180), ("matched_screened",127,109,6705)):
            p = self.out["caribbean"][key]
            self.assertEqual((p["n"], p["top_two"], p["groups"]), (n,top,8))
            self.assertAlmostEqual(p["balanced_groups"], n*n/sq)

    def test_dominica(self):
        for k,expected in (("t78",[8,38,4,10,10]), ("t78_matched",[5,34,1,4,7]),
                           ("w02",[2,3,2,9,7,10,12])):
            c = self.out[k]["date"]["counts"]
            self.assertEqual([c[d] for d in sorted(c)], expected)
        for k,n in (("overlap",37), ("overlap_matched",35)):
            self.assertEqual(self.out[k]["date"]["trips"], 40)
            self.assertEqual(self.out[k]["tag"]["trips"], n)

    def test_wearers(self):
        p = self.out["w02"]
        self.assertEqual([p[k]["groups"] for k in ("tag","wearer_of_tag","date","date_block")],
                         [12,10,7,5])
        self.assertEqual(p["wearer_of_tag"]["counts"]["FORK"], 16)
        self.assertEqual(p["date_block"]["without_largest"], 16)

    def test_exchange_by_placements(self):
        # Reassign all possible subsets of fast labels on each tag directly.
        trips = list(csv.DictReader(StringIO(self.files["experiments/dive-events.csv"])))
        diff = Counter()
        for tag in {t["tag"] for t in trips}:
            rows = [r for r in trips if r["tag"] == tag]
            target = {i for i,r in enumerate(rows) if r["away"] == "1"}
            fast = {i for i,r in enumerate(rows) if r["fast"] == "1"}
            wrong = [len(set(v) ^ target) for v in combinations(range(len(rows)), len(fast))]
            diff[rows[0]["date"]] += F(sum(wrong),len(wrong)) - len(fast ^ target)
        sizes = Counter(t["date"] for t in trips)
        self.assertEqual({d:str(v/sizes[d]) for d,v in diff.items()}, self.out["gains"])

    def test_sign_counts(self):
        for key, units, positive in (("separate",7,5), ("joined",5,3)):
            row = self.out[key]
            self.assertEqual(row["mean"], "56207/198450")
            # All nonzero contributions are positive. Only zero signs may vary.
            self.assertEqual(row["arrangements"], 2**units)
            self.assertEqual(row["at_least"], 2**(units-positive))
            self.assertEqual(row["nonzero"], positive)
        self.assertEqual(self.out["sensitivity"], dict(linked_share="35907/56207",
                         other_dates_mean="29/162", other_dates_sound_minus_motion="-1/36"))

    def test_guard_report(self):
        damaged = {**self.files, "discoveries/dive-equal-date.md":""}
        with self.assertRaisesRegex(ValueError, "published date"):
            api["run"](damaged)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path)
    opts, extra = parser.parse_known_args()
    root = opts.snapshot
    unittest.main(argv=[__file__, *extra])
