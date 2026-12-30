"""Constructed checks of support bounds; never pooled with S62R."""

import runpy
import unittest
from pathlib import Path

P = Path(__file__).with_name("remote_check.py")
C = runpy.run_path(str(P)) if P.exists() else {}


class Test(unittest.TestCase):
    def test_bound(self):
        self.assertIn("loose", C)
        rows = {
            1: (0, 100, 200, 300, 400),
            2: (200, 500),
            3: (190, 335),
            4: (210, 399),
            5: (210, 399),
        }
        self.assertEqual(C["loose"](rows), (1, 2))
        self.assertEqual(C["loose"]({1: rows[1], 2: rows[2]}), (0, 0))

    def test_maximum(self):
        self.assertIn("maximum", C)
        self.assertEqual(C["maximum"]({("a", 1), ("b", 1), ("a", 2)}), 2)
        self.assertEqual(C["maximum"]({("a", 1), ("b", 1)}), 1)
        self.assertEqual(C["maximum"](set()), 0)

    def test_position(self):
        self.assertIn("slot", C)
        b = (0, 300, 600, 780, 940)
        self.assertEqual(C["slot"](b, (320, 457, 581)), 2)
        self.assertEqual(C["slot"](b, (319, 456, 580)), 0)
        self.assertEqual(C["slot"](b, (650, 787, 911)), 3)
        self.assertEqual(C["slot"](b, (350, 650, 950, 1130, 1290)), 0)
        self.assertEqual(C["slot"](b, (400, 598)), 0)


if __name__ == "__main__":
    unittest.main()
