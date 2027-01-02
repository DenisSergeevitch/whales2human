import unittest
from datetime import UTC, datetime, timedelta
from itertools import product
from math import sqrt

from challenge import envelope, minratio, pieces, windows
from test_audit import row


class Extremes(unittest.TestCase):
    def test_ratio_against_full_enumeration(self):
        rows = [row(358), row(339, P=275), row(380, file="b", H=343)]
        w = [0.25, 0.25, 0.5]

        def value(z):
            h = sum(a * (r.H - b) ** 2 for r, a, b in zip(rows, w, z, strict=True))
            return (
                1
                - sum(a * (r.P - b) ** 2 for r, a, b in zip(rows, w, z, strict=True))
                / h
            )

        choices = [(r.y, 2 * r.x - r.y) for r in rows]
        q, ys = minratio(rows)
        self.assertAlmostEqual(q, min(value(z) for z in product(*choices)))
        self.assertAlmostEqual(q, value(ys))
        with self.assertRaises(ValueError):
            minratio([row(400)])

    def test_kinds_of_budget(self):
        u, v = envelope([0.25, 0.25], [0, -2])
        self.assertAlmostEqual(u, 0.5)
        self.assertAlmostEqual(v, sqrt(0.5))

    def test_windows(self):
        self.assertEqual(windows([list(range(120))]), (1, 60, 119))
        self.assertEqual(windows([list(range(119)), [200]]), (0, 0, 0))
        self.assertEqual(windows([[0] * 119 + [30.0, 60.0]]), (2, 1.5, 60))

    def test_no_bridging_or_extending(self):
        start = datetime(2020, 1, 1, tzinfo=UTC)
        rows = [
            {"time": (start + timedelta(seconds=k)).isoformat(), "depth": d}
            for k, d in ((0, "1"), (1, "2"), (3, "3"), (4, "NaN"), (5, "4"), (6, "5"))
        ]
        self.assertEqual(list(pieces(rows, 5)), [[1.0, 2.0], [3.0], [4.0]])
        rows[1]["time"] = ""
        self.assertEqual(list(pieces(rows, 4)), [[1.0], [3.0]])
