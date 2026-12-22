"""Synthetic checks for the T-1268 bound. No recordings required."""
import sys
import unittest
from decimal import Decimal as D
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pause_floor import CUT, Mark, analyze, runs


def marks(labels, times):
    return [Mark(i, label, D(t), D(1), label != "?")
            for i, (label, t) in enumerate(zip(labels, times, strict=True), 2)]


class TestPauseFloor(unittest.TestCase):
    def test_two_gaps_share_one_budget(self):
        # The last A starts 'total' seconds after the durations of A and B.
        for total, fixed, joint in [("2.4999", 2, 2), ("2.5", 0, 1),
                                    ("4.9999", 0, 1), ("5", 0, 0)]:
            with self.subTest(total=total):
                run = marks("AAABA", [0, 2, 4, 6, 6 + D(total)])
                rows = list(analyze(run))
                self.assertEqual(sum(hi < CUT for _, _, hi, *_ in rows), fixed)
                self.assertEqual(sum(row[-1] < CUT for row in rows), joint)
                self.assertEqual(sum(row[-1] for row in rows), D(total))

    def test_later_calls_can_change_the_bound(self):
        run = marks("AAABA", [0, 2, 4, 6, 8])
        _, _, hi, four, prefix, _ = next(analyze(run))
        self.assertEqual(hi, 2)
        self.assertEqual(four, prefix)
        self.assertGreaterEqual(prefix, CUT)

    def test_exactly_five_seconds_leaves_no_room_for_a_margin(self):
        run = marks("AAABA", [0, 2, 4, 6, 11])
        with self.assertRaises(ArithmeticError):
            list(analyze(run, margin=D("0.001")))
        run = marks("AAABA", [0, 2, 4, 6, "11.002"])
        self.assertEqual([r[-1] for r in analyze(run, margin=D("0.001"))], [D("2.501")] * 2)

    def test_four_roles_close_a_loop(self):
        rows = list(analyze(marks("ABCDA", [0, 2, 4, 6, 8])))
        self.assertEqual([r[2] for r in rows], [4, 4])
        self.assertEqual(sum(row[-1] < CUT for row in rows), 1)

    def test_same_label_never_moves_relative_to_itself(self):
        run = marks("AAAA", [0, 1, 2, 12])
        self.assertEqual(list(runs(run, False)), [run])
        self.assertEqual(next(analyze(run))[1:], (9, 9, 9, 9, 9))
        self.assertFalse(list(runs(marks("AAAA", [0, 1, 2, "12.0001"]), False)))

    def test_breaks(self):
        gap = marks("AA?AA", [0, 2, 4, 6, 8])
        self.assertEqual(len(list(runs(gap, False))), 1)
        self.assertFalse(list(runs(gap, True)))
        self.assertFalse(list(runs(marks("ABCDE", [0, 2, 4, 6, "6.01"]), False)))
        overlap = marks("ABCDE", [0, "0.9", 2, 4, 6])
        self.assertEqual(list(runs(overlap, False)), [overlap[1:]])


if __name__ == "__main__":
    unittest.main()
