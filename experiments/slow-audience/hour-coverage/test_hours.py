"""Synthetic cases and a second count of the three point estimates with exact fractions."""
import csv
import sys
import unittest
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit_hours as audit


class HoursTest(unittest.TestCase):
    def test_blank_recording_is_observed_but_missing_hour_is_not(self):
        rows = {-1: [()], 1: [(90,)], 2: [(90,), ()]}
        p = {k: audit.score_hour(rows.get(k), [0]) for k in audit.LAGS}
        self.assertEqual(p[-1], 0)
        self.assertIsNone(p[-2])
        self.assertEqual(p[2], 0.5)
        self.assertEqual(audit.sides(p, "original"), (0, 0.5, 3))
        self.assertIsNone(audit.sides(p, "six"))
        self.assertEqual(audit.sides(p, "matched"), (0, 1, 1))
        p[-1] = None
        self.assertIsNone(audit.sides(p, "matched"))

    def test_strict_circular_distance_from_every_caller(self):
        # Wraparound, exactly 60 degrees, and the second caller all exclude bearings.
        self.assertEqual(audit.score_hour([(-179, 119, -40, 90)], [179, 0]), 1)

    def test_matching_precedes_averaging_over_calls(self):
        one = dict.fromkeys(audit.LAGS)
        one[-1], one[1] = 0, 2
        three = dict.fromkeys(audit.LAGS, 1)
        weeks = audit.by_week({("2023", 1): one, ("2023", 2): three}, "matched")
        self.assertEqual(audit.estimate(weeks.values()), (2, 4, .5, 1.5, 1, 100))

    def test_points_from_original_recording_names(self):
        # Independent of the scoring functions above. Work in exact fractions and
        # test the unwrapped separation directly, using the [-180, 180] inputs.
        root = Path(__file__).resolve().parents[2]
        totals = defaultdict(list)
        missing = Counter()
        for year in ("2023", "2024"):
            rows = defaultdict(list)
            calls = defaultdict(list)
            for directory, table in [("slow-listeners", "bouts"), ("slow-audience", "around")]:
                with (root / directory / f"{year}-{table}.csv").open(encoding="utf-8") as f:
                    for r in csv.DictReader(f):
                        t = datetime.strptime(r["recording"].split(".")[1], "%Y%m%dT%H%M%SZ")
                        h = t.replace(minute=0, second=0)
                        if table == "bouts":
                            calls[h].append(Fraction(r["bearing"]))
                        else:
                            rows[h].append(list(map(int, r["bearings"].split())))
            for h, callers in calls.items():
                scores = {}
                for lag in (-3, -2, -1, 1, 2, 3):
                    recs = rows.get(h + timedelta(hours=lag))
                    if recs is None:
                        missing[lag] += 1
                        continue
                    count = sum(all(60 < abs(b - c) < 300 for c in callers)
                                for rec in recs for b in rec)
                    scores[lag] = Fraction(count, len(recs))
                matched = [k for k in (1, 2, 3) if k in scores and -k in scores]
                for rule, lags in [("original", [1, 2, 3]), ("matched", matched), ("six", matched)]:
                    if not lags or (rule == "six" and len(scores) != 6):
                        continue
                    sides = [sum(scores.get(sign*k, Fraction(0)) for k in lags) / len(lags)
                             for sign in (-1, 1)]
                    totals[rule].append(sides)
        self.assertEqual(missing, {-3: 234, -2: 232, -1: 221, 1: 222, 2: 232, 3: 235})
        for rule, n, expected in [("original", 428, -2.794538), ("six", 26, 4.207120),
                                  ("matched", 216, -2.514159)]:
            self.assertEqual(len(totals[rule]), n)
            before, after = map(sum, zip(*totals[rule]))
            pct = 200 * (after - before) / (before + after)
            self.assertEqual(round(float(pct), 6), expected)


if __name__ == "__main__":
    unittest.main()
