"""Synthetic checks for the review-window role replay."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from review_window_roles import Call, deduplicate, role_audit


S = 10_000_000


def call(row, role, start, duration=4):
    times = tuple(start + i * S for i in range(5))
    assert times[-1] - times[0] == duration * S
    return Call(row, "test", role, times)


class ReviewWindowRoles(unittest.TestCase):
    def test_half_open_coverage_and_role_strata(self):
        # The role-2 prefix ends exactly at the window's exclusive end.
        calls = [call(1, 1, 0), call(2, 2, 6 * S)]
        result = role_audit(calls, [(0, 10 * S)], 20 * S)
        self.assertEqual(result["all"]["full"], 1)
        self.assertEqual(result["wearer"]["full"], 1)
        self.assertEqual(result["other"]["full"], 0)
        self.assertEqual(result["all"]["available"], 2)
        self.assertAlmostEqual(result["wearer"]["expected"], 0.3)
        self.assertAlmostEqual(result["other"]["expected"], 0.3)

    def test_conflicting_onset_count_groups_are_not_role_assigned(self):
        calls = [call(1, 1, 0), call(2, 2, 0), call(3, 2, 20 * S)]
        unique, conflicts = deduplicate(calls)
        self.assertEqual(len(unique), 2)
        self.assertEqual(conflicts, 1)
        self.assertEqual([c.role for c in unique], [1, 2])


if __name__ == "__main__":
    unittest.main()
