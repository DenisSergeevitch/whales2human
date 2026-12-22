"""Integrity checks only. Run with python3 -I experiments/galapagos-ocean/test_data.py."""
from collections import Counter, defaultdict
from datetime import date
import csv
from itertools import combinations
from pathlib import Path
import unittest


def read(name):
    with (Path(__file__).parent / "data" / name).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


class CheckTables(unittest.TestCase):
    def test_links(self):
        calls, ocean = read("codas.csv"), read("ocean.csv")
        self.assertEqual(len(calls), 103)
        self.assertEqual(len(ocean), 103)
        self.assertEqual(len({r["date"] for r in calls}), 103)
        self.assertEqual({r["date"] for r in calls}, {r["date"] for r in ocean})
        self.assertEqual(sum(int(r["n"]) for r in calls), 10598)
        for r in calls:
            bins = [k for k in r if k.startswith("n") and k != "n"]
            self.assertEqual(len(bins), 9)
            self.assertEqual(sum(int(r[k]) for k in bins), int(r["n"]))
            for k in bins:
                self.assertTrue(0 <= int(r["unique"+k[1:]]) <= int(r[k]))
        for r in ocean:
            self.assertGreater(int(r["cells"]), 0)
            self.assertAlmostEqual(sum(float(r["minus"+str(i)]) for i in (1,2,3))/3,
                                   float(r["prior3_c"]), delta=0.000011)

    def test_design(self):
        groups = defaultdict(list)
        for row in read("codas.csv"):
            if int(row["n"]) >= 20:
                groups[row["date"][:4],row["clan"]].append(row["date"])
        expected = {(y,c,a,b) for (y,c),days in groups.items() if len(days) >= 5
                    for a,b in combinations(sorted(days),2)}
        pairs = read("pairs.csv")
        self.assertEqual(len(pairs), 338)
        self.assertEqual(len(expected), len(pairs))
        self.assertEqual(expected,{(r["year"],r["clan"],r["date_a"],r["date_b"]) for r in pairs})
        self.assertEqual(len({(y,c) for y,c,a,b in expected}), 8)
        self.assertEqual(len({d for y,c,a,b in expected for d in (a,b)}), 75)
        self.assertEqual(Counter(y for y,c,a,b in expected),
                         {"1985":91,"1987":102,"1989":21,"1995":15,"1999":45,"2013":28,"2014":36})
        for row in pairs:
            a,b = map(date.fromisoformat, (row["date_a"], row["date_b"]))
            self.assertEqual((b-a).days, int(row["days"]))
            self.assertGreaterEqual(float(row["km"]), 0)


if __name__ == "__main__":
    unittest.main()
