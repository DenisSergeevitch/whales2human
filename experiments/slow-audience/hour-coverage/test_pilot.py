"""Checks for the public T-2122 pilot replay. No audio or external dependencies."""
import io
import sys
import unittest
from collections import Counter
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pilot


class Scoring(unittest.TestCase):
    def test_strict_wrap_and_every_caller(self):
        # Both +/-60 at the wrap and the second caller's own bearing are excluded.
        result = pilot.measure([[119, -121, 118, -120, 0], [], []], [(0, "before", [179, 0])])
        self.assertEqual(result["sum_b"], 2)
        for c, expected in [(59.9, 0), (60, 0), (60.1, 1)]:
            row = pilot.measure([[0], [], []], [(0, "after", [c])])
            self.assertEqual(row["sum_a"], expected)

    def test_shared_hour(self):
        uses = [(1, "before", [0]), (2, "before", [100]), (-1, "after", [-100])]
        row = pilot.measure([[], [0, 100], [-100]], uses)
        self.assertEqual(pilot.role(uses), "both")
        self.assertEqual((row["eligible"], row["first"], row["positive"], row["reused"]),
                         (1, 0, 3, 9))
        self.assertEqual((row["sum_b"], row["sum_a"], row["sum_ba"]), (4, 2, 8))

    def test_blank_unresolved_and_duplicates(self):
        key = ("2023", "after-single")
        sample = {key: {1: [(0, "after", [0])]}}
        header = "season,epoch_hour,order,status,bearings\n"
        rows = [f"2023,1,{i},scored,\n" for i in [1, 2, 3]]

        def recount(records):
            return pilot.recount(io.StringIO(header + "".join(records)), sample, sample)

        self.assertEqual(recount(rows)[key]["listed"], 0)
        for bad in (rows[:2], rows + rows[:1], rows[:2] + ["2023,1,3,failed,\n"],
                    rows[:2] + ["2023,1,3,scored,180\n"]):
            with self.assertRaises(ValueError):
                recount(bad)

    def test_covariance_and_finite_population(self):
        # Two sampled hours (b, a) = (1, 2), (3, 4). Differences are constant.
        row = dict(N=4, n=2, sum_b=4, sum_a=6, sum_bb=10, sum_ba=14, sum_aa=20, eligible=2)
        base = dict(calls=2, before=2, after=1, missing_before=4, missing_after=4)
        result = pilot.estimate([row], base)
        self.assertEqual(result["added_before"], (8, 8))
        self.assertEqual(result["missing_difference"], (F(1, 3), 0))
        self.assertEqual(result["full_percent"], (F(600, 23), 8 * F(1200, 529)**2))
        self.assertTrue(all(v == 0 for _, v in pilot.estimate([dict(row, N=2)], base).values()))


class Pilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        groups, cls.selected, cls.base = pilot.frame()
        cls.totals = pilot.read_totals(groups, cls.selected)

    def test_frame(self):
        self.assertEqual(len(self.selected), 10)
        links = [(y, f, side) for (y, _), hours in self.selected.items()
                 for uses in hours.values() for f, side, _ in uses]
        self.assertEqual(len({h//24 for hours in self.selected.values() for h in hours}), 74)
        self.assertEqual(len({(y, f) for y, f, _ in links}), 117)
        self.assertEqual(len({(y, f//168) for y, f, _ in links}), 38)
        self.assertEqual(Counter(s for _, _, s in links), dict(before=69, after=73))
        self.assertEqual(sum(self.base.values(), Counter()), dict(
            calls=428, weeks=56, before=3193, after=3105, missing_before=687, missing_after=689))

    def test_sample(self):
        raw = sum(map(Counter, self.totals.values()), Counter())
        self.assertEqual([raw[k] for k in pilot.FIELDS[:-3]],
                         [1005, 96, 216, 484, 73, 88, 77, 772, 108, 75, 224, 188])

    def test_weighted_results(self):
        estimates = pilot.estimate(self.totals.values(), sum(self.base.values(), Counter()))
        for key, point, se in [
            ("missing_before", 0.956488, 0.117717), ("missing_after", 0.874879, 0.095539),
            ("missing_difference", -0.081609, 0.141382), ("full_percent", -4.98023, 5.75785),
            ("eligible_percent", 74.52262, 4.63274),
        ]:
            value, var = estimates[key]
            self.assertAlmostEqual(float(value), point, places=5)
            self.assertAlmostEqual(float(var)**.5, se, places=5)


if __name__ == "__main__":
    unittest.main()
