"""Synthetic checks for the T-1268 whole-sequence comparison."""
import math
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pause_phase import consistent, sample, shifted, space
from test_pause_floor import marks


class TestPausePhase(unittest.TestCase):
    def test_fixing_both_ends_can_remove_all_freedom(self):
        run = marks("AAAB", [0, 2, 4, 6])
        self.assertEqual(space(run, True)[2], {5: (1, 1)})
        self.assertEqual(space(run, False)[2], {5: (0, 9)})

    def test_individually_legal_shifts_can_overlap(self):
        gaps, box, _ = space(marks("ABCA", [0, 2, 4, 6]), True)
        self.assertEqual(box, {"A": (0, 0), "B": (-1, 2), "C": (-2, 1)})
        rng = Mock()
        rng.uniform.side_effect = [2, -2, .5, .25]
        self.assertEqual(sample(gaps, box, rng), [1.5, .75, .75])

    def test_one_shift_updates_the_next_history_too(self):
        gaps, box, _ = space(marks("AAABBA", [0, 2, 4, 6, 8, 10]), True)
        rows = [dict(line=i, p=1, x=[math.log1p(1)]) for i in (5, 6, 7)]
        first, repeat, last = shifted(rows, [(gaps, box)], 42)
        self.assertNotEqual(first["p"], 1)
        self.assertEqual(repeat["p"], 1)
        self.assertEqual(first["p"] + last["p"], 2)
        self.assertEqual(repeat["x"][-1], math.log1p(first["p"]))
        self.assertEqual(rows[1]["x"][-1], math.log1p(1))

    def test_two_thirds_wins_still_need_positive_deletions(self):
        self.assertTrue(consistent(dict(enumerate([1, 1, 1, 1, -1, -1]))))
        self.assertFalse(consistent(dict(enumerate([1, 1, 1, 1, -2, -1]))))
        self.assertFalse(consistent(dict(enumerate([3, 3, 3, 0, 0, 0]))))


if __name__ == "__main__":
    unittest.main()
