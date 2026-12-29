"""Checks for peers.py against pinned summaries and constructed inputs."""
import argparse
import csv
from fractions import Fraction as F
from io import StringIO
from itertools import combinations, product
from pathlib import Path
import runpy
import unittest

api = runpy.run_path(str(Path(__file__).with_name("peers.py")))
root = None


class Synthetic(unittest.TestCase):
    def test_one_role(self):
        g = {1:(1, {2:0}), 2:(3, {1:2, 3:4})}
        # Peer 2 drops out, but its own forecast remains. A single case is left.
        result = api["score"](g, {2})
        self.assertEqual((result["n"],result["excess"]), (1,"-1/2"))
        with self.assertRaisesRegex(ValueError, "No forecasts"):
            api["score"](g, {1,2,3})

    def test_small_histograms(self):
        # Enumerate degree vectors directly. No state merging or optimization.
        for f, p, m in [(3,6,2), (4,8,2), (1,3,1)]:
            raw = {}
            for n in range(m,p+1):
                for counts in product(range(1,f+1),repeat=n):
                    if sum(counts) != p:
                        continue
                    key = counts.count(1), n-counts.count(1), False
                    raw.setdefault(key, set()).add(sum(x*x for x in counts))
            expected = {k:(min(v),max(v)) for k,v in raw.items()}
            self.assertEqual({(s,r,h):(a,b) for s,r,h,a,b in api["degrees"](f,p,m)}, expected)

    def test_peak_and_margins(self):
        self.assertEqual(api["limits"]([(15,18,3)], 3, 1), (228,228))
        with self.assertRaisesRegex(ValueError, "feasible"):
            api["limits"]([(14,18,3)], 3, 1)
        with self.assertRaises(ValueError):
            api["peer_mass"](14,24)

    def test_possible_mass(self):
        values = [sum(F(1,k) for k in sub) for degrees in product((1,2,3),repeat=6)
                  if sum(degrees)==12 for sub in combinations(degrees,4)]
        self.assertEqual(api["peer_mass"](6,12,4), (min(values),max(values)))


class Pinned(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = api["snapshot"](root)
        cls.result = api["run"](cls.files)
        cls.panels = cls.result["dominica"]
        cls.csv = cls.files["experiments/retagged-closing-cases.csv"]

    def test_corrupt_peer(self):
        with self.assertRaisesRegex(ValueError, "Invalid T-78"):
            api["t78"](self.csv.replace("3316;3310", "3316;3316", 1))

    def test_all_t78_deletions(self):
        # Compute the change from printed expectations and a local formula.
        # If the peer leaves an empty list, remove the original contribution.
        rows = [r for r in csv.DictReader(StringIO(self.csv)) if r["control_rows"]]
        for key, check in self.panels["S19A_old"]["by_control"].items():
            delta, n, mass = F(0), len(rows), F(0)
            for r in rows:
                ids = r["control_rows"].split(";")
                mean = F(int(r["expected_numerator"]), int(r["expected_denominator"]))
                change = int(r["hit"]) - mean
                if str(key) in ids:
                    mass += F(1,len(ids))
                    if len(ids) == 1:
                        n -= 1
                        continue
                    left = int(r["control_remaining"].split(";")[ids.index(str(key))])
                    change += ((left <= 2) - mean) / (len(ids)-1)
                delta += change
            self.assertEqual((str(mass), n, str(delta)),
                             (check["weight"],check["omitted"]["n"],check["omitted"]["excess"]))

    def test_historical(self):
        v = self.panels["S19A_old"]
        self.assertEqual((v["peers"], v["reused"], v["both_roles"], v["candidates"]), (39,21,19,131))
        self.assertEqual(v["base"]["expected"], "187/6")
        self.assertAlmostEqual(v["equal_forecasts"], 23409/1868)
        self.assertEqual(v["by_control"][129]["weight"], "10")
        self.assertEqual(v["by_control"][52]["weight"], "22/3")
        self.assertEqual(v["mixed_outcomes"], 7)

    def test_row_52(self):
        check = self.panels["S19A_old"]["by_control"][52]
        self.assertEqual(check["contexts"], {"miss_others_2_of_2":11, "hit_others_1_of_1":5,
                                            "miss_others_0_of_2":2, "miss_others_1_of_1":1})
        self.assertEqual(F(check["omitted"]["expected"])-F(187,6), F(11,3)+F(1,2))

    def test_multiple_lists(self):
        for name, row in self.panels.items():
            self.assertEqual(row["most_uses"], [129])
            self.assertEqual(row["minimum_after_omission"], 52)
            self.assertEqual(row["maximum_after_omission"], 124)
            self.assertEqual(row["omit_both"]["n"], row["rematched_both"]["n"])
            self.assertGreater(row["rematched_both"]["gain_points"], 0)
            self.assertEqual(row["base"]["n"] - row["omit_both"]["n"], 7)

    def test_ordinary_and_rebuilt(self):
        text = self.files["experiments/w01-single-use/audit.txt"]
        for line in text.splitlines():
            if not line.startswith(("total S01 ", "total S19A ")):
                continue
            _, panel, mask, policy, _, _, _, hits, n, expected, *_ = line.split()
            if mask in ("base", "lost"):
                case = self.panels[panel+"_"+policy]["base" if mask == "base" else "rematched_both"]
                self.assertEqual((case["n"],case["hits"],case["expected"]),
                                 (int(n),int(hits),expected))

    def test_pacific(self):
        pac = self.result["pacific"]
        self.assertEqual(pac["edge_weight_square_bounds"], [1111,2031])
        self.assertEqual(pac["distinct_rows"], 191)
        for k,n,s in [("forecasts",129,1753), ("edges",249,8197), ("single_use",71,365)]:
            self.assertAlmostEqual(pac["date_index"][k], n*n/s)
        self.assertEqual(pac["peer15_mass_by_possible_date"]["2000-08-05"], ["5","13"])
        self.assertEqual(len(pac["peer15_mass_by_possible_date"]),3)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path)
    opts, extra = parser.parse_known_args()
    root = opts.snapshot
    unittest.main(argv=[__file__, *extra])
