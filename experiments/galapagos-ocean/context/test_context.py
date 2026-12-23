"""Offline release checks. No external data or third-party packages required."""

import csv
import hashlib
import unittest
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"


def read(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


class Context(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.days = {r["date"]: r for r in read(HERE / "daily.csv")}
        cls.pairs = read(HERE / "social_pairs.csv")
        cls.optics = read(HERE / "optics.csv")

    def test_hashes(self):
        names = set()
        for line in (HERE / "outputs.sha256").read_text().splitlines():
            sha, name = line.split()
            self.assertEqual(hashlib.sha256((HERE / name).read_bytes()).hexdigest(), sha)
            names.add(name)
        self.assertEqual(names, {"daily.csv", "social_pairs.csv", "optics.csv", "coverage.csv"})
        self.assertEqual(len((HERE / "inputs.sha256").read_text().splitlines()), 170)

    def test_population(self):
        c = read(DATA / "codas.csv")
        o = read(DATA / "ocean.csv")
        self.assertEqual(len(self.days), 103)
        self.assertEqual(len(read(HERE / "daily.csv")), 103)
        self.assertEqual(self.days.keys(), {r["date"] for r in c})
        self.assertEqual(sum(int(r["codas"]) for r in self.days.values()), 10598)
        self.assertEqual(
            sum(int(r["codas"]) for r in self.days.values() if r["primary"] == "1"), 7927
        )
        for row in c:
            t = self.days[row["date"]]
            self.assertEqual((row["n"], row["clan"]), (t["codas"], t["clan"]))
        for row in o:
            t = self.days[row["date"]]
            self.assertEqual((row["same_day"], row["prior3_c"]), (t["anom_c"], t["anom_prior3_c"]))
        self.assertFalse(
            {"latitude", "longitude", "lat", "lon", "caller", "receiver"}
            & set(c[0].keys() | next(iter(self.days.values())).keys())
        )

    def test_photo_history(self):
        rows = list(self.days.values())
        self.assertEqual(sum(r["photo_match"] == "1" for r in rows), 75)
        self.assertEqual(sum(r["primary"] == r["photo_match"] == "1" for r in rows), 58)
        self.assertEqual(sum(bool(r["unit_labels"]) for r in rows), 28)
        self.assertEqual(sum(r["unit_n"] == "2" for r in rows), 3)
        for r in rows:
            if r["photo_match"] == "0":
                self.assertFalse(
                    any(r[k] for k in ("photo_n", "ppi_history", "photo_days_prior7", "unit_n"))
                )
            else:
                self.assertAlmostEqual(
                    int(r["photo_q13_n"]) / int(r["photo_n"]), float(r["photo_q13_frac"]), places=5
                )
                self.assertTrue(0 <= float(r["ppi_history"]) <= 1)
                self.assertTrue(0 <= int(r["photo_days_prior7"]) <= 7)
            if r["unit_labels"]:
                self.assertEqual(bool(int(r["unit_prior_days"])), bool(r["unit_gap_days"]))
                self.assertEqual(int(r["unit_n"]), len(r["unit_labels"].split("|")))

    def test_pairs_with_unknowns(self):
        source = read(DATA / "pairs.csv")
        self.assertEqual(len(self.pairs), 338)
        self.assertEqual(len({(p["date_a"], p["date_b"]) for p in self.pairs}), 338)
        self.assertEqual(sum(int(r["both_photo"]) for r in self.pairs), 274)
        self.assertEqual(Counter(p["shared_unit"] for p in self.pairs), {"": 241, "0": 24, "1": 73})
        self.assertEqual({p["year"] for p in self.pairs if p["shared_unit"] == "0"}, {"1987"})
        for p, row in zip(self.pairs, source, strict=True):
            for k in ("year", "clan", "date_a", "date_b"):
                self.assertEqual(p[k], row[k])
            a, b = (self.days[p["date_" + s]] for s in "ab")
            self.assertTrue(a["primary"] == b["primary"] == "1")
            present = a["unit_labels"] and b["unit_labels"]
            self.assertEqual(p["both_unit"], str(int(bool(present))))
            if present:
                common = set(a["unit_labels"].split("|")).intersection(b["unit_labels"].split("|"))
                self.assertEqual(int(p["shared_unit"]), int(bool(common)))
            else:
                self.assertEqual(p["shared_unit"] + p["either_lt3_photos"], "")

    def test_1999_example(self):
        march, april = (self.days[d] for d in ["1999-03-13", "1999-04-06"])
        self.assertEqual((march["unit_labels"], april["unit_labels"]), ("T", "T"))
        self.assertEqual((march["photo_n"], april["photo_n"]), ("25", "2"))
        self.assertEqual(april["unit_day_lt3_photos"], "1")
        self.assertEqual(sum(p["either_lt3_photos"] == "1" for p in self.pairs), 9)
        self.assertEqual(self.days["1995-05-28"]["unit_labels"], "AB")
        self.assertEqual(self.days["1987-01-06"]["unit_labels"], "A|B")

    def test_temperatures_and_depth(self):
        for r in self.days.values():
            self.assertTrue(15 < float(r["sst_c"]) < 35)
            self.assertTrue(0 < float(r["sst_error_c"]) < 2)
            self.assertTrue(0 < float(r["mon_theta_949m_c"]) < 12)
            self.assertTrue(30 < float(r["mon_salt_105m_gkg"]) < 40)
            self.assertTrue(0 < float(r["local_level_limit_m"]) < float(r["bottom_m"]))
            self.assertEqual(bool(r["slope_m_km"]), r["wet_nodes"] == "9")
            self.assertTrue(0 <= float(r["moon_lit_frac"]) <= 1)
            self.assertTrue(float(r["wind_ms"]) <= float(r["wind_max_ms"]))
        self.assertEqual(sum(float(r["bottom_m"]) <= 1193 for r in self.days.values()), 8)

    def test_satellite_support(self):
        covered = {d for d, q in self.days.items() if q["chl_status"] != "pre_sensor"}
        self.assertEqual(len(covered), 38)
        self.assertEqual(len(self.optics), 38)
        self.assertEqual(covered, {r["date"] for r in self.optics})
        self.assertEqual(sum(bool(r["chl_mgm3"]) for r in self.days.values()), 18)
        self.assertEqual(sum(bool(r["chl_prior7_mgm3"]) for r in self.days.values()), 36)
        for d, r in self.days.items():
            if d not in covered:
                self.assertFalse(
                    any(v for k, v in r.items() if k.startswith("chl_") and k != "chl_status")
                )
        for rows, prefix, unit in [(self.days.values(), "chl", "mgm3")] + [
            (self.optics, p, "per_m") for p in ("kd_490", "bbp_443", "adg_443", "aph_443")
        ]:
            for r in rows:
                if r["date"] in covered:
                    valid = int(r[prefix + "_pixels"]) >= 5
                    self.assertEqual(r[prefix + "_status"] == "usable", valid)
                    self.assertEqual(bool(r[prefix + "_" + unit]), valid)
                    self.assertEqual(
                        bool(r[prefix + "_prior7_" + unit]), int(r[prefix + "_prior7_days"]) >= 2
                    )

    def test_coverage(self):
        rows = read(HERE / "coverage.csv")
        for k, v in {
            "days": 103,
            "primary_days": 75,
            "codas": 10598,
            "pairs": 338,
            "unit_days": 28,
            "both_unit": 97,
            "shared": 73,
            "no_shared_label": 24,
            "range_days": 43,
        }.items():
            self.assertEqual(sum(int(r[k]) for r in rows), v)
        for r in rows:
            self.assertEqual(int(r["both_unit"]), int(r["shared"]) + int(r["no_shared_label"]))


if __name__ == "__main__":
    unittest.main()
