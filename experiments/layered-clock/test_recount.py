"""Tests for the anonymous, standard-library-only measurement replay."""

import io
import json
from contextlib import redirect_stdout
from decimal import Decimal
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from recount import ARMS, DAYS, HEADER, SHIFTS, TABLE, parse, report, supported, tally


def sample():
    header = "\t".join(HEADER)
    return [header] + [
        f"D1\toriginal\tP001\t{i}\t{shift}\t3.00000\t3.00000\t0.00000\t0.55000\t0.00000\t0.00000"
        for i in range(1, 9)
        for shift in SHIFTS
    ]


class MarkRecount(unittest.TestCase):
    def test_edge_must_have_both_levels_and_positive_correlation(self):
        for values, expected in [
            ("3 3 0 .55 0 0", True),
            ("3 3 2.99999 .54999 .95 .95", False),
            ("3 3 0 -.99 0 0", False),
            ("3 0 3 0 .55 0", True),
            ("0 3 3 0 0 .55", True),
        ]:
            self.assertEqual(supported(tuple(map(Decimal, values.split()))), expected)

    def test_one_failure_breaks_only_its_own_control(self):
        rows = sample()
        rows[-1] = rows[-1].replace("0.55000", "0.54999")
        pairs = parse([rows[0], *reversed(rows[1:])])
        totals, passed, marks = tally(pairs)
        self.assertEqual(totals["D1", "original"], 1)
        self.assertEqual([passed["D1", "original", s] for s in SHIFTS], [1, 1, 0])
        self.assertEqual(marks["original", 137], 7)

    def test_missing_or_duplicated_slot(self):
        rows = sample()
        for bad in (rows[:-1], rows + [rows[1]], rows[:-1] + [rows[1]]):
            with self.assertRaises(ValueError):
                parse(bad)

    def test_corrupt_labels_values_or_extra_field(self):
        for a, b in [
            ("original", "other"),
            ("D1", "D2"),
            ("P001", "P002"),
            ("137", "12"),
            ("0.55000", "1.00001"),
            ("0.55000", "NaN"),
            ("0.55000", "inf"),
            ("3.00000", "-3.00000"),
            ("3.00000", "3.00000\textra"),
        ]:
            rows = sample()
            rows[-1] = rows[-1].replace(a, b)
            with self.assertRaises(ValueError):
                parse(rows)

    def test_incomplete_panel(self):
        with self.assertRaises(ValueError):
            report(parse(sample()))

    def test_reproduces_previous_daily_counts_and_both_shifts(self):
        with TABLE.open(encoding="ascii", newline="") as f:
            pairs = parse(f)
        old = json.loads((TABLE.parent / "expected/outside.json").read_bytes())["all"]
        totals, passed, marks = tally(pairs)
        for arm in ARMS:
            self.assertEqual([totals[d, arm] for d in DAYS], old[arm]["total_by_day"])
            for tag, shift in [("early", -137), ("sides", 0), ("late", 137)]:
                self.assertEqual([passed[d, arm, shift] for d in DAYS], old[arm][tag]["dates"])
        self.assertEqual([marks["original", s] for s in SHIFTS], [28, 277, 18])
        self.assertEqual([marks["other", s] for s in SHIFTS], [28, 757, 38])
        with redirect_stdout(io.StringIO()) as out:
            report(pairs)
        for phrase in ("original 8/47", "other 46/111", "other 1/111", "-29.428571 pp"):
            self.assertIn(phrase, out.getvalue())


if __name__ == "__main__":
    unittest.main()
