"""Check the certificate and the look-ahead controls on artificial rows."""

import runpy
import unittest
from pathlib import Path

p = Path(__file__).with_name("check.py")
c = runpy.run_path(str(p)) if p.exists() else {}


class Check(unittest.TestCase):
    def test_rank(self):
        self.assertIn("rank", c)
        self.assertEqual(c["rank"]([(1, 3), (1, 4), (2, 3)]), 2)
        self.assertEqual(c["rank"]([(1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]), 2)
        self.assertEqual(c["rank"]([]), 0)

    def test_keep_wins(self):
        self.assertIn("fill", c.keys())
        # One win blocks two ties, but a third tie can still be retained.
        y = {1: 1, 2: 0, 3: 0, 4: 0, 5: 1, 6: 0}
        self.assertEqual(c["fill"]({(1, 4), (1, 5), (2, 4), (3, 6), (3, 5)}, y), (1, 1))

    def test_leak(self):
        self.assertIn("first_positive", c)
        self.assertEqual(c["first_positive"](0, 2, 2, 4), 2)
        self.assertIsNone(c["first_positive"](0, 2, 0, 4))
        self.assertEqual(c["first_positive"](1, 2, 1, 4), 0)
        b = (0, 300000, 600000, 780000, 940000, 1200000)
        for a, ok in [
            ((1050000, 1190000), True),
            ((1050001, 1190000), False),
            ((1050000, 1200001), False),
            ((1050000, 1050001), False),
        ]:
            self.assertEqual(c["label"](b[:5], {2: a}, b[4]), "U")
            self.assertEqual(c["label"](b[:5], {2: a}, b[-1]) == "E", ok)
