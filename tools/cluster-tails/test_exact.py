"""Check the recurrence against explicit ordered resamples including ties."""
from fractions import Fraction
from itertools import product, combinations_with_replacement
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parent))
from count import nonpositive
from panel import Cluster
from screen import evaluate


class Exhaustive(unittest.TestCase):
    def test_all_small_laws(self):
        for n in range(2, 6):
            for law in combinations_with_replacement((-5, -2, 0, 1, 3), n):
                direct = [sum(draw) for draw in product(law, repeat=n)]
                self.assertEqual(nonpositive(law), (sum(x <= 0 for x in direct),
                                                    direct.count(0)), law)

    def test_variable_sizes(self):
        panel = [Cluster('a', 1, 8), Cluster('b', -2, 3), Cluster('c', 3, 17)]
        ratios = [Fraction(sum(c.net for c in r), sum(c.size for c in r))
                  for r in product(panel, repeat=3)]
        for m in (Fraction(1, 8), Fraction(2, 3), Fraction(1, 25)):
            result = evaluate(panel, m)
            self.assertEqual(result.lower.inclusive, sum(x <= -m for x in ratios))
            self.assertEqual(result.upper.inclusive, sum(x >= m for x in ratios))
            self.assertEqual(result.lower.equal, ratios.count(-m))
            self.assertEqual(result.upper.equal, ratios.count(m))

    def test_strict_budget(self):
        rows = [Cluster('a', 1, 1), Cluster('b', -1, 1)]
        self.assertFalse(evaluate(rows, Fraction(1), Fraction(1, 4)).inside)
        self.assertTrue(evaluate(rows, Fraction(1), Fraction(26, 100)).inside)

    def test_identical(self):
        rows = [Cluster(str(i), 1, 10) for i in range(30)]
        self.assertEqual(evaluate(rows, Fraction(1, 10)).upper.equal, 30**30)

    def test_work_limit(self):
        with self.assertRaisesRegex(ValueError, 'lattice'):
            nonpositive([-10000001, 0, 10000000])


if __name__ == '__main__':
    unittest.main()
