"""Independent brute force over complete groups, never a score-based sort."""
from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import audit, pair


def gain(rows, keep, equal):
    values = [[r.gain for r in rows if r.group == k] for k in keep]
    if equal:
        return sum(sum(v)/len(v) for v in values)/len(values)
    return sum(map(sum, values))/sum(map(len, values))


class Remove(unittest.TestCase):
    def test_every_subset(self):
        # One, two and three observations per group. 64 sign arrangements.
        groups = ('a', 'b', 'c')
        for signs, margin in product(product('01', repeat=6), [Q(0), Q(1, 3), Q(1)]):
            rows = [pair(str(i), 'abbccc'[i], str(1-int(s)), s, 'hits')
                    for i, s in enumerate(signs)]
            result = audit(rows, margin)
            for equal, label in enumerate(('per_case', 'per_group')):
                report = result[label]
                self.assertEqual(report['gain'], gain(rows, groups, equal))
                feasible = []
                for n in range(3):
                    for removal in combinations(groups, n):
                        keep = set(groups).difference(removal)
                        value = gain(rows, keep, equal)
                        if n == 1:
                            omitted = report['omit'][removal[0]]
                            self.assertEqual(omitted['gain'], value)
                            self.assertEqual(omitted['shift'], value-report['gain'])
                        if value <= margin:
                            feasible.append(removal)
                if not feasible:
                    self.assertIsNone(report['erase'])
                else:
                    self.assertEqual(len(report['erase']), len(feasible[0]))
                    self.assertIn(tuple(sorted(report['erase'])), feasible)

    def test_weight_order_depends_on_margin(self):
        # A high sum of gains on a large date can have smaller excess.
        rows = [pair(str(i), 'a', '0.4', '0', 'loss') for i in range(5)]
        rows += [pair('u', 'b', '1', '0', 'loss'), pair('v', 'c', '0', '.1', 'loss')]
        report = audit(rows, Q(7, 20))['per_case']
        self.assertEqual(report['erase'], ['b'])

    def test_invalid_margin(self):
        for invalid in [-1, 0.5]:
            with self.assertRaisesRegex(ValueError, 'margin'):
                audit([], invalid)


if __name__ == '__main__':
    unittest.main()
