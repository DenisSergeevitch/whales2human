"""Synthetic checks: no tag files needed."""
import runpy
import unittest
from fractions import Fraction as F
from pathlib import Path
from types import SimpleNamespace

s = runpy.run_path(str(Path(__file__).with_name('score.py')))
best = s['best']


class Curves(unittest.TestCase):
    def test_reject_bad_inputs_before_parsing(self):
        here = Path(__file__)
        with self.assertRaisesRegex(ValueError, 'pinned'):
            list(s['samples'](here, here))

    def test_strictly_other_groups_and_ties(self):
        def case(e, i):
            return SimpleNamespace(exp=e, tag=str(e), b=i, features=(0,)*13,
                                   target=int(i <= 10), cue=int(i <= 5))
        train = [case(3, i) for i in range(26, 0, -1)]
        current = case(1, 100)
        self.assertEqual(s['fit'](train[2:] + [current]), [])
        [(_, p, f, peers)] = s['fit'](train + [current])
        self.assertEqual((p, f, peers), (F(2, 5), F(1, 5), tuple(range(1, 26))))
        current.target = 1
        current.cue = 1
        self.assertEqual(s['fit'](train + [current])[0][1:], (p, f, peers))

    def test_rotations_singleton_and_pair_weighting(self):
        rows = [(SimpleNamespace(exp=g, tag=t, b=i, target=y, cue=c), F(1, 2),
                 F(1, 2), ()) for i, (g, t, y, c) in enumerate([
                     (1, 'a', 1, 1), (1, 'a', 0, 0), (1, 'b', 0, 1), (2, 'c', 1, 1)])]
        pieces = s['components'](rows)
        L, K, T, J = s['average'](pieces)[1:5]
        self.assertEqual((L, K, T, J), (F(1, 3), F(1, 4), F(1, 3), 0))
        self.assertEqual(pieces[2][3:5], (0, 0))

    def test_missing_group_has_no_panel(self):
        self.assertEqual([label for label, ix in s['panels']([1, 1, 8, 9])],
                         ['1', '8', '9'])
        self.assertEqual(len(list(s['panels']([1, 3, 8, 9]))), 9)

    def test_reporting_keeps_full_denominators(self):
        rows = [(SimpleNamespace(exp=1, tag='a', b=i, target=y, cue=c), F(1, 2),
                 F(1, 2), ()) for i, (y, c) in enumerate([(1, 1), (0, 0)])]
        [result] = s['summaries']('toy', rows)
        self.assertEqual(result['history'], '0.250000000')
        self.assertEqual(result['actual'], '0.202500000')
        self.assertEqual(result['shifted'], '0.302500000')
        self.assertEqual(result['marked_gain'], '0.023750000')
        self.assertEqual(result['unmarked_gain'], '0.023750000')
        self.assertEqual(result['max_gain'], '0.047500000')

    def test_strict_rotation_and_threshold(self):
        passes = s['passes']
        # gain = w/50 - w²*1/10 reaches .001 at .10 only.
        self.assertTrue(passes(F(1, 50), F(1, 10), 1, 0))
        self.assertFalse(passes(F(1, 50), F(1, 10), F(1, 10), 1))
        self.assertFalse(passes(1, 1, 0, 0))
        self.assertTrue(passes(1, 1, -1, -20))  # later weights win
        self.assertFalse(passes(-1, 1, 1, 0))

    def test_saturated_or_wrong_direction(self):
        terms = s['terms']
        self.assertEqual(terms(F(1, 2), 1, F(1, 2), 1), (F(1, 2), F(1, 4)))
        self.assertEqual(terms(F(1, 2), 0, F(1, 2), 1), (-F(1, 2), F(1, 4)))
        with self.assertRaises(ValueError):
            terms(F(24, 25), 1, F(1, 5), 1)
        with self.assertRaises(ValueError):
            terms(F(1, 25), 1, F(4, 5), 0)

    def test_interior_best_and_negative_direction(self):
        # A prediction that overshoots a 1/20 residual on average.
        self.assertEqual(best(0, F(1, 10), -1, 0, F(1, 10)),
                         (F(1, 400), F(1, 20)))
        self.assertEqual(best(0, -1, -1, 0, F(1, 10)), (0, 0))


if __name__ == '__main__':
    unittest.main()
