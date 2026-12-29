import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import challenge as c


class Shadow(unittest.TestCase):
    def test_round_before_difference(self):
        self.assertEqual(c.center(250), 0)
        self.assertEqual(c.center(-750), -1000)
        self.assertEqual(c.center(1250), 1000)

    def test_transfer(self):
        self.assertEqual(c.shadow(3500, 80000, 77500), True)
        self.assertEqual(c.shadow(-3500, -80000, -77500), True)
        self.assertEqual(c.shadow(3500, 80000, 78000), False)
        self.assertIsNone(c.shadow(3500, 80000, None))

    def test_worst_case(self):
        # First target missing, second present and close; 1/4 known shadow hits, 1/4 missing.
        cases = [
            c.View(None, 0, (True, None), False),
            c.View(True, 0, (False, False), False),
        ]
        self.assertEqual(c.bounds(cases), (0, 75))


if __name__ == "__main__":
    unittest.main()
