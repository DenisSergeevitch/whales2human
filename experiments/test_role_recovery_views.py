"""Synthetic matching and report checks for T-1262. No recording files needed."""
import unittest
from decimal import Decimal
from types import SimpleNamespace

from role_recovery_views import choose
from role_recovery_views_check import compare


def matched(records, reverse=False):
    """Rows are in priority order, with gaps expressed in milliseconds."""
    rows, gaps = [], {}
    for i, (day, tag, *ms) in enumerate(records, 1):
        x = SimpleNamespace(row=i, count=len(ms) + 1)
        rows.append(SimpleNamespace(day=day, tag=tag, x=x))
        gaps[i] = tuple(Decimal(str(value)) / 1000 for value in ms)
    return choose(rows, gaps, reverse)


class ViewTest(unittest.TestCase):
    def test_requires_another_tag_same_date_and_equal_count(self):
        rows = [(1, "a", 100), (1, "a", 100), (2, "b", 100), (1, "b", 100, 100)]
        self.assertEqual(matched(rows), {})

    def test_every_gap_must_differ_by_strictly_less_than_two_ms(self):
        rows = [(1, "a", 100, 150), (1, "b", 100, 152), (1, "b", 101, 148.0001)]
        self.assertEqual(matched(rows), {3: [1]})

    def test_a_removed_view_cannot_suppress_another_start(self):
        rows = [(1, "a", 100), (1, "b", 101), (1, "c", 102)]
        self.assertEqual(matched(rows), {2: [1]})
        self.assertEqual(matched(rows, reverse=True), {2: [3]})

    def test_reverse_priority_can_change_the_number_retained(self):
        rows = [(1, "a", 100), (1, "a", 103), (1, "b", 101.5)]
        self.assertEqual(matched(rows), {3: [1, 2]})
        self.assertEqual(matched(rows, reverse=True), {1: [3], 2: [3]})

    def test_reverse_changes_only_tag_priority(self):
        rows = [(1, "a", 100), (1, "a", 101), (1, "b", 100), (1, "b", 101)]
        # Check both the order of exclusions and the retained peers for each.
        self.assertEqual(list(matched(rows).items()), [(3, [1, 2]), (4, [1, 2])])
        self.assertEqual(list(matched(rows, reverse=True).items()), [(1, [3, 4]), (2, [3, 4])])


class ReportTest(unittest.TestCase):
    def test_require_one_complete_row(self):
        key = "shift_gains last_advance"
        line = f"{key} +0.00010000 +0.00030000"
        compare([line], key, [.000100004, .0003])
        for lines in ([], [line, line], [f"{key} +0.00010000"]):
            with self.subTest(lines=lines), self.assertRaises(ValueError):
                compare(lines, key, [.0001, .0003])

    def test_swapping_two_shifts_fails_even_with_same_mean_and_tail(self):
        key = "shift_gains first_arrival"
        with self.assertRaisesRegex(ValueError, "value 1"):
            compare([f"{key} +0.00030000 +0.00010000"], key, [.0001, .0003])
