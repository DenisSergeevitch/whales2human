"""Synthetic checks for the path audit."""
import sys
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paths


class PathTest(unittest.TestCase):
    def test_short_is_not_no_visit(self):
        for sign in (-1, 1):
            level = 100
            short = level - sign * 20
            edge = level - sign * 10
            past = level + sign * 11
            self.assertFalse(paths.reaches(sign, level, [short, short, short]))
            self.assertTrue(paths.reaches(sign, level, [short, edge, short]))
            self.assertTrue(paths.reaches(sign, level, [short, past, short]))
            self.assertTrue(paths.reaches(sign, level, [edge, short, short]))

    def test_shared_minute_and_speed_budget(self):
        # The same segment [60,120] ends one window and begins the next.
        # Target 100 has edge 90. Going 70 -> 91 -> 80 takes 32 metres.
        earlier = paths.Window('b', 0, 1, 100, (60, 70, 80), 0, 0)
        later = paths.Window('b', 600, 1, 100, (70, 80, 75), 1, 0)
        other = paths.Window('c', 600, 1, 100, (70, 80, 75), 0, 0)
        rows = [earlier, later, other]
        self.assertEqual(paths.construct(rows, 1, 31), ([0, 0, 0], 0))
        self.assertEqual(paths.construct(rows, 1, 32), ([1, 1, 0], 1))
        self.assertEqual(paths.construct(rows[::-1], 1, 32), ([0, 1, 1], 1))
        self.assertEqual(paths.construct(rows, None, 32), ([0, 0, 0], 0))
        mirrored = paths.Window('b', 0, -1, 100, (130, 120, 125), 1, 0)
        past = paths.Window('c', 0, 1, 100, (70, 95, 110), 1, 2)
        self.assertEqual(paths.construct([mirrored, past], 1, 32), ([1, 2], 1))

    def test_weighted_gain_identity(self):
        # Two deployments, unequal B sizes and a fixed pass score.
        rows = [paths.run.Case(g, b, i, i, i, (0.,) * 14, 1, y)
                for i, (g, b, y) in enumerate([('X', 'a', 0), ('X', 'a', 2),
                                              ('X', 'b', 0), ('Y', 'c', 1)])]
        c = np.tile([.25, .25, .5], (4, 1))
        f = np.tile([1/6, 1/3, .5], (4, 1))
        forecasts = np.stack([c, c, f])
        q = np.zeros(4)
        a = paths.score(rows, forecasts, q, [0, 2, 0, 1])
        b = paths.score(rows, forecasts, q, [1, 2, 1, 1])
        self.assertAlmostEqual(b[-1] - a[-1], .375)

    def test_omit_each_pair_uses_equal_remaining_means(self):
        # X has twice as many cases as Y or Z. No bends fit the budget.
        rows = [paths.run.Case(g, g, i * 1200, i, i, (), 0, 0) for i, g in enumerate('XXYZ')]
        windows = [paths.Window(r.b, r.time, 1, 100, (70, 70, 70), 0, 0) for r in rows]
        p = np.exp2(-np.array([[1, 1, 2, 3], [3, 3, 1, 2], [2, 2, 3, 1]]))
        probs = np.stack([p, .75 - p, np.full_like(p, .25)], axis=2)
        with redirect_stdout(StringIO()) as output:
            paths.report_scores(rows, windows, 'XYZ', probs, np.zeros(4), 0)
        lines = [line.split()[2:] for line in output.getvalue().splitlines()
                 if line.startswith('omit each ')]
        expected = {'H': [2.5, 2, 1.5], 'C': [1.5, 2.5, 2],
                    'F': [2, 1.5, 2.5], 'C-F': [-.5, 1, -.5]}
        for metric, values in expected.items():
            self.assertEqual([list(map(float, v)) for m, *v in lines if m == metric], [values] * 4)

    def test_opposite_signs_compare_only_the_two_bends(self):
        # Only the first, marked case has a nonzero gain. Bending the next
        # case also flips it if they share a minute, unlike the linear path.
        c = np.tile([.25, .25, .5], (3, 1))
        f = c.copy()
        f[0] = [1/6, 1/3, .5]
        for t, opposite in [(600, False), (1200, True)]:
            windows = [paths.Window('a', 0, 1, 100, (70, 70, 70), 1, 0),
                       paths.Window('a', t, 1, 100, (70, 70, 70), 0, 0),
                       paths.Window('b', 0, 1, 100, (70, 120, 70), 0, 0)]
            rows = [paths.run.Case(w.b, w.b, w.time, i, i, (), w.mark, 0)
                    for i, w in enumerate(windows)]
            with redirect_stdout(StringIO()) as output:
                paths.report_scores(rows, windows, 'ab', np.stack([c, c, f]), np.zeros(3), 50)
            self.assertIn(f'opposite signs on visits: {opposite}', output.getvalue())

    def test_visible_counts(self):
        rows = [paths.Window('a', i, 1, 100, z, m, y) for i, (z, m, y) in enumerate([
            ((90, 80, 70), 0, 0), ((70, 90, 80), 1, 0), ((70, 110, 80), 1, 0),
            ((80, 110, 110), 1, 2), ((70, 85, 80), 1, 0)])]
        self.assertEqual(paths.counts(rows, 0), (1, 1, 0, 0, 1))
        self.assertEqual(paths.counts(rows, 1), (3, 0, 2, 1, 2))

    def test_independent_counts_detect_errors_with_unchanged_labels(self):
        # Both short cases visit, one at the cut and one at the far edge at 60.
        data = pd.DataFrame([
            ('X', 'a', 1, 2, 0, 100, 90, 80, 0),
            ('Y', 'b', 3, 4, 0, 100, 120, 130, 1),
            ('X', 'a', 5, 6, 1800, 100, 80, 90, 1),
        ], columns=['group', 'name_b', 'recipient_b', 'row_a', 'time_b',
                    'd0_a', 'd0_b', 'later', 'f1_a'])
        table = pd.DataFrame([('sw19_b', 60, 90), ('sw19_a', 240, 110), ('sw19_a', 60, 80)],
                             columns=['ind', 'datetime', 'depth_first'])
        rows = [paths.run.Case('X', 'a', 0, 1, 2, (), 0, 0),
                paths.run.Case('Y', 'b', 0, 3, 4, (), 1, 0),
                paths.run.Case('X', 'a', 1800, 5, 6, (), 1, 1)]
        observed = {('X', 0): (1, 1, 0, 0, 1), ('Y', 1): (1, 0, 1, 1, 1),
                    ('X', 1): (0, 0, 0, 0, 0), ('Y', 0): (0, 0, 0, 0, 0)}
        observed['all', 0], observed['all', 1] = observed['X', 0], observed['Y', 1]
        with patch.object(paths, 'read', return_value=(data, None, None)), \
                patch.object(paths.rdata, 'read_rda', return_value={'mtab': table}), \
                redirect_stdout(StringIO()):
            paths.verify(Path(), rows, [1, 1, 1], observed)
            for key, i in [(('X', 0), 1), (('Y', 1), 2), (('Y', 1), 3), (('all', 1), 3)]:
                wrong = list(observed[key])
                wrong[i] = 0
                with self.subTest(key=key, indicator=i), self.assertRaises(AssertionError):
                    paths.verify(Path(), rows, [1, 1, 1], {**observed, key: tuple(wrong)})

    def test_source_window(self):
        ticks = np.arange(7) * 600
        ids = np.arange(7) + 31
        b = paths.run.Track(ticks, ids, np.array([0, 0, 0, 55, 70, 110, 75]), np.zeros(7))
        a = paths.run.Track(ticks, ids, np.array([0, 0, 95, 100, 120, 125, 130]), np.zeros(7))
        case = paths.run.issue('g', 'b', b, a, 4, 3)
        w = paths.window(paths.replace(case, y=0), {'b': b, 'a': a})
        self.assertEqual((w.level, w.depths), (100, (70, 110, 75)))


if __name__ == '__main__':
    unittest.main()
