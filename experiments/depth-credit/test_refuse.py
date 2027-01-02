import unittest

from refuse import assess, free_sizes, score
from test_audit import row


class Robust(unittest.TestCase):
    def test_adverse_counting(self):
        rows = [row(x=None, y=400), row(x=None, y=300)]
        self.assertEqual(score(rows, [400, 300]), (5000, 10000))

    def test_one_step_endpoint_and_one_missing(self):
        rows = [row(x=400, y=410), row(x=None, y=390)]
        actual, fixed, free = assess(rows)
        self.assertAlmostEqual(free, fixed)
        self.assertAlmostEqual(fixed, 1 - (100 + 8100) / (8100 + 8100))
        self.assertLess(fixed, actual)

    def test_adversary_can_reassign_magnitude(self):
        rows = [row(x=400, y=400), row(x=400, y=412, P=300)]
        _, fixed, free = assess(rows)
        self.assertLess(free, fixed)
        self.assertIsNone(free_sizes([row(x=290, y=295)]))
