"""Synthetic checks for paired_spacing.py. Run directly under python -I."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import unittest

import numpy as np

s = runpy.run_path(str(Path(__file__).with_name('paired_spacing.py')))
D = s['D']
Mark = s['q']['swing']['Mark']


def mark(i, t, length=1):
    return Mark(i, D(t), None, (D(length)/4,)*4, 'B', '')


class Spacing(unittest.TestCase):
    def test_sequence(self):
        pairs = [(mark(i, a), mark(i, b)) for i, (a, b) in enumerate(
            [(0, 0), (5, 5), (10, 10.001), (20, 20.001), (30.001, 30),
             (31, 31), (33, 31), (34, 32)])]
        result = list(s['sequence'](reversed(pairs)))
        self.assertEqual([(pos, flag) for _, pos, _, _, flag in result],
                         [(1, None), (2, True), (3, False), (4, False),
                          (1, None), (1, None), (1, None), (2, True)])
        self.assertEqual(result[-1][2], pairs[-2])

    def test_ticks_and_coverage(self):
        pairs = [(mark(i, t), mark(i, t)) for i, t in enumerate([12, 17, 22.01, 27.01])]
        data = dict(a=np.arange(300.), b=np.arange(300.))
        from unittest.mock import patch
        with patch.dict(s['q'], PAIRS=[('a', 'b', 0)],
                        links=lambda *args: [(a.__class__(a.line, a.start, None, a.gaps, 'A', ''), b)
                                             for a, b in pairs]), redirect_stdout(StringIO()):
            groups = s['eligible'](data, data)
        self.assertEqual(set(groups), {('b', 2), ('b', 3)})
        self.assertEqual([(c.t, c.ja, c.jb) for cases in groups.values() for c in cases],
                         [(190, 161, 161), (240, 212, 212)])
        self.assertEqual(s['later']([mark(i, t) for i, t in enumerate([19, 19.01, 24, 24.01])],
                                    190), [(1, '19.01'), (2, '24')])

    def test_rotation_and_pre(self):
        data = dict(a=np.arange(300.), b=np.zeros(300))
        h = (40., 40., 40., 0., 0., 0.)
        cases = [s['Case'](('a', i, 'b', i), 2, f, 200, 160, 160, h, (1, 2), (4, 4))
                 for i, f in enumerate([True, False, False])]
        frozen = list(s['freeze']({('b', 2): cases}, data, .1, False))
        self.assertEqual([r for _, _, r, _ in frozen], [False, True, False])
        self.assertEqual(frozen[0][-1], (0, .1, .1, 0, 5, 10, 0, 0, .1))
        self.assertEqual(frozen[1][-1], (0, 0, .1, .1, 5, 5, .1, 0, 0))
        self.assertEqual(s['forecast']((0, 0, .03, 1, 8, 0), True, False, .05)[1::7],
                         (.95, .03))

    def test_weights(self):
        def row(f, v):
            return f, np.array([v]+[0]*8)

        rows = {('090a', 2): [row(True, 0)]*3+[row(False, 4)],
                ('090b', 3): [row(True, 6), row(False, 6)],
                ('091a', 2): [row(True, 10), row(False, 10)],
                ('091a', 3): [row(False, 999)]}
        with redirect_stdout(StringIO()):
            support, n, daily, pooled = s['report'](rows)
        self.assertEqual((support, n), ({'090': 2, '091': 1}, 8))
        self.assertEqual((daily['090'][0], pooled[0]), (4, 7))

    def test_verdict(self):
        good = [20, 19, 21, 21, 21, 21, 21, 10, 10]
        def decide(n=20, groups=2, check=good, **changes):
            e = [changes.get(m, v) for m, v in zip(s['MODELS'], good)]
            return s['verdict']({'a': 2, 'b': groups}, n, {'a': good, 'b': good}, e, [check])

        self.assertEqual(decide(), 'candidate')
        self.assertEqual(decide(n=19, cue=22), 'insufficient')
        self.assertEqual(decide(groups=1), 'insufficient')
        for model in ('b', 'always', 'long_only'):
            self.assertEqual(decide(**{model: 19}), 'retire')
        for changes in (dict(check=None), dict(check=[1, 1]), dict(cue=19.1),
                        dict(pre_b=11), dict(rotation=19), dict(history=19), dict(proportional=19)):
            self.assertEqual(decide(**changes), 'inconclusive')


if __name__ == '__main__':
    unittest.main()
