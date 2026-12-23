"""Run directly with Python -IB. Synthetic data only."""
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import overdue_beat as m
import overdue_beat_audit as audit


def row(line, role, *marks):
    return m.Row(line, role, tuple(map(F, marks)))


def sample(a_suffix, b_suffix, extra=(), disputes=()):
    a = row(2, 1, 0, 100, 200, *a_suffix)
    b = row(3, 2, 160, 260, *b_suffix)
    rows = [a, b, *extra]
    cases = list(m.cases('sw061b_1', rows, set(disputes), Counter(), []))
    return [r for r in cases if (r['a'], r['k']) == (2, 3)]


class Deadlines(unittest.TestCase):
    def test_band_limits(self):
        self.assertTrue(m.regular(30, 36))
        self.assertFalse(m.regular(30, 37))
        self.assertTrue(m.regular(250, 300))
        self.assertFalse(m.regular(300, 301))
        self.assertTrue(m.doubled(175, 100))
        self.assertTrue(m.doubled(225, 100))
        self.assertFalse(m.doubled(226, 100))

    def test_no_lookahead(self):
        end = sample([], [340])[0]
        late = sample([400, 500], [340, 444])[0]
        self.assertTrue(end['overdue'] and late['overdue'])
        self.assertEqual(late['kind'], 'double_normal')
        for key in ['deadline', 'own', 'guesses', 'j', 'k', 'overdue']:
            self.assertEqual(end[key], late[key])
        self.assertEqual(end['own'], 360)
        self.assertEqual(end['guesses']['beat'], 370)

    def test_missing_outcome_is_not_replaced(self):
        trial = sample([310], [], [row(4, 2, 350, 450)])[0]
        self.assertIsNone(trial['y'])
        self.assertFalse(trial['overdue'])

    def test_boundary_and_early(self):
        self.assertFalse(sample([275], [370])[0]['overdue'])
        self.assertFalse(sample([325], [370])[0]['overdue'])
        self.assertTrue(sample([326], [370])[0]['overdue'])
        self.assertFalse(sample([274], [370]))
        self.assertFalse(sample([280, 325], [370]))

    def test_blockers(self):
        self.assertFalse(sample([], [370], [row(4, 3, 252)]))
        self.assertFalse(sample([], [370], [row(4, 1, 325)]))
        self.assertFalse(sample([], [370], disputes=[2]))
        self.assertFalse(sample([], [370], disputes=[3]))
        self.assertFalse(sample([], [370], [row(4, 2, 260)]))

    def test_use_last_b_before_deadline(self):
        self.assertFalse(sample([], [295, 335]))
        trial = sample([], [321, 335])[0]
        self.assertEqual((trial['j'], trial['y']), (3, 335))
        self.assertFalse(sample([], [325, 335], [row(4, 2, 325)]))

    def test_no_duplicate_target(self):
        rows = [row(2, 1, 0, 50, 100, 150, 200), row(3, 2, 0, 140, 290)]
        c = Counter()
        cases = list(m.cases('sw061b_1', rows, set(), c, []))
        self.assertEqual(len(cases), 1)
        self.assertEqual(cases[0]['k'], 3)
        self.assertGreaterEqual(c['repeat'], 1)

    def test_earlier_tied_grid_point(self):
        self.assertEqual(m.nearest(F(0), F(100), F(350)), 300)
        self.assertEqual(m.nearest(F(0), F(100), F(351)), 400)

    def test_equal_dates(self):
        a = sample([], [360])[0]
        b = dict(sample([300], [370])[0], day='another day')
        stats = m.stats([a, a, a, b])
        self.assertEqual(stats['equal']['phase_gain'], 0)
        self.assertEqual(stats['pooled']['phase_gain'], -5)
        self.assertEqual(m.flips([1, 1, 0])['tail'], 0.25)

    def test_boundary_recovery_and_ambiguity(self):
        rows = [row(2, 1, 0, 100, 200), row(3, 1, 400, 500)]
        def check():
            return audit.boundaries({'r': rows}, set())['counts']
        self.assertEqual(check()['across_normal'], 1)
        rows.append(row(4, 1, 400, 500))
        self.assertEqual(check()['next_ambiguous'], 1)

    def test_directional_derivative(self):
        self.assertEqual(audit.slope(1, 1, -4), 4)
        self.assertEqual(audit.slope(2, 1, -4), -4)
        self.assertEqual(audit.slope(1, 2, -4), 4)

    def test_empty_or_overlapping_train(self):
        mask = np.array([True, False])
        for train in (mask, mask & ~mask):
            with self.assertRaises(ValueError):
                audit.fold([None]*5, train, mask)

    def test_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp)/'input.csv'
            file.write_text('wrong')
            with self.assertRaises(ValueError):
                m.load(file, m.S01, 30)


if __name__ == '__main__':
    unittest.main()
