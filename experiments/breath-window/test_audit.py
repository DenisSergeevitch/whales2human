"""Small checks for shared shifts, identity and the final incomplete period."""
from pathlib import Path
import runpy
import unittest

audit = runpy.run_path(str(Path(__file__).with_name("audit.py")))
sweep = audit["sweep"]


class OverlapTests(unittest.TestCase):
    def test_incompatible_offsets(self):
        self.assertEqual(sweep([(1, 21, -6, -1), (2, 22, 1, 6)], 5, 0),
                         (0, 1, [1, 2], []))

    def test_a_window_can_keep_changing_marks(self):
        self.assertEqual(sweep([(1, 21, -6, 0), (1, 22, 0, 6)], 5, 0),
                         (1, 1, [1], []))

    def test_single_point_and_empty_interior(self):
        bands = [(1, 21, -5, 1), (2, 22, 1, 5)]
        self.assertEqual(sweep(bands, 5, 0)[:2], (1, 2))
        self.assertEqual(sweep(bands, 5, -4), (0, 0, [], []))
        self.assertEqual(sweep(bands, 5, 6)[3], [(1, 21), (2, 22)])

    def test_dip_and_missing_return(self):
        depths = [0, 200, 22.5, 100, 0, 300, 0, 0, 200]
        self.assertEqual(list(audit["periods"](list(enumerate(depths)))), [(2, 4), (6, 7)])
        self.assertEqual(list(audit["periods"]([(0, 300), (4, 0), (5, 10)])), [(4, 5)])


if __name__ == "__main__":
    unittest.main()
