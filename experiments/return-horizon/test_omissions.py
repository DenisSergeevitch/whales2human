"""Local contracts for post-review score deletions. Synthetic data only."""

import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ceiling import tables
from forecast import B, T
from omissions import clock_grid, exclusions, realized, subtract


class PostReview(unittest.TestCase):
    def setUp(self):
        self.c = SimpleNamespace(
            panels=np.array([-1, 0, 0, 1, 1, 2, 2, 3, 3, 3]),
            clip=["history", "c", "d", "e", "f", "a", "b", "sw143a_Coda_7", "x", "x"],
            date=np.array(
                [
                    "old",
                    "early1",
                    "early2",
                    "late",
                    "late",
                    "May20",
                    "May20",
                    "May23",
                    "May23",
                    "May23",
                ]
            ),
            first=np.array([0, 1, 2, 3, 0, 1, 0, 0, 0, 1]),
            last=np.array([2, 2, 2, 2, 2, 2, 2, 2, 2, 0]),
            points=[0, 1, 2 * T // 10],
        )
        self.p = np.zeros((5, 10, 3), dtype=np.int32)
        self.p[1:, :, :] = B // 2

    def test_deletion_is_evaluation_only(self):
        cases = exclusions(self.c)
        self.assertEqual(
            set(cases),
            {"early1", "early2", "late", "2016-01", "2016-02", "a", "b", "sw143a_Coda_7", "x"},
        )
        self.assertEqual(cases["2016-02"].tolist(), [4])
        full = tables(self.c, self.p)
        ids = cases["sw143a_Coda_7"]
        got = subtract(self.c, self.p, full, ids)
        panels = self.c.panels.copy()
        panels[ids] = -1
        changed = SimpleNamespace(**dict(vars(self.c), panels=panels))
        np.testing.assert_array_equal(got, tables(changed, self.p))
        np.testing.assert_array_equal(full, tables(self.c, self.p))
        self.assertEqual(got[:, 3, 0].tolist(), [2, 1, 1])
        self.assertEqual(self.c.panels[7], 3)
        with self.assertRaises(ValueError):
            subtract(self.c, self.p, full, np.array([3, 4]))
        with self.assertRaises(ValueError):
            subtract(self.c, self.p, full, np.array([1, 3]))
        for rows in [[], [1, 1], [-1], [0], [len(self.c.panels)]]:
            with self.subTest(ids=rows), self.assertRaises(ValueError):
                subtract(self.c, self.p, full, np.array(rows))

    def test_restore_uses_frozen_action(self):
        # Evaluate the same action before and after restoring a positive.
        self.p[2, 7, 0] = B
        rule = {"ref": 0, "feasible": [{"mass": "1", "state": 0, "blend": [0, 0, 10**9, 0, 0]}]}
        ids = np.array([7])
        dropped = realized(self.c, self.p, rule, ids)
        restored = realized(self.c, self.p, rule, [])
        self.assertEqual(dropped[1], [[2, 2, 2, 2]])
        self.assertEqual(restored[1], [[2, 2, 2, 3]])
        self.assertEqual(dropped[0][:3], restored[0][:3])
        self.assertEqual(dropped[0][3], 0.25)
        self.assertEqual(restored[0][3], 0.5)

    def test_grid_excludes_the_right_hand_state_at_a_boundary(self):
        times = [0, 1, 2 * T // 10, 2 * T // 10 + 1, 30 * T]
        grid = clock_grid(times)
        self.assertEqual([int(grid[j]) for j in (0, 1, 2, 150)], [0, 2, 3, 4])


if __name__ == "__main__":
    unittest.main()
