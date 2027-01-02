import unittest
from dataclasses import replace
from math import sqrt

from audit import Row, changes, earlier, grouped, panel, stress, weights


def row(y=400, **kw):
    return replace(
        Row(
            "rec",
            "file",
            3,
            1,
            "2",
            "day",
            400,
            350,
            350,
            y,
            300.0,
            400.0,
            300.0,
            400.0,
        ),
        **kw,
    )


class CreditTest(unittest.TestCase):
    def test_tie_and_direction_after_selection(self):
        a = row(350)
        b = row()
        self.assertEqual(changes(a), (0, 0, 0, 0, 0, 0))
        self.assertEqual(changes(b), (0, 10000, 10000, -10000, -10000, 10000))
        self.assertEqual(changes(row(300))[2], -10000)
        self.assertEqual(changes(row(P=300)), (0, 0, 0, 0, 0, 0))
        self.assertEqual(changes(row(300, E=400, Q=300), "EQ")[2], 10000)
        self.assertAlmostEqual(panel([a, b, row(None), row(x=None)])[0], 80)

    def test_weight_not_row_count(self):
        rows = [row(), row(350), row(300, file="other")]
        self.assertEqual(weights(rows), [0.25, 0.25, 0.5])
        self.assertEqual(len(grouped(rows)), 1)
        self.assertEqual(panel(rows)[0], -80)

    def test_only_past_identical_group_and_no_target_required(self):
        r = row(m=5)
        donor = row(None, A=20)
        candidates = [
            donor,
            row(m=4),
            row(m=7),
            row(B=2),
            row(peers="2 3"),
            row(file="x"),
            row(rec="z"),
        ]
        self.assertEqual(earlier(r, candidates), [20])
        self.assertEqual(earlier(r, candidates[1:]), [])

    def test_missing_budget_inherits_all_file_weights(self):
        rows = [row(), row(None), row(None, file="b", P=300)]
        mass, center, rms, slope = stress(rows)
        self.assertEqual(mass, 0.75)
        self.assertAlmostEqual(center, 2500)
        self.assertAlmostEqual(rms, 50)
        self.assertAlmostEqual(slope, 2 * 0.75 * 100 / sqrt(3))
        self.assertAlmostEqual(center - slope * 50, 2500 - 0.25 * 200 * 50 * sqrt(3))
