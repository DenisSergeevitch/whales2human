"""Synthetic checks for paired_incremental.py."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
from types import SimpleNamespace
import unittest

import numpy as np
from numpy.testing import assert_allclose, assert_array_equal

p = SimpleNamespace(**runpy.run_path(str(Path(__file__).with_name('paired_incremental.py'))))


class Panel(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(83)
        self.rows = {i: (tag, rng.normal(size=2), rng.normal(size=(5, 5)),
                         rng.normal(size=(2, 5))) for i, tag in enumerate(
                             ['078a']*3+['090a']*4+['091b']*6)}

    def test_time(self):
        for end, tick in [('18.999', 199), ('19', 200)]:
            self.assertEqual(p.ctx['tick'](SimpleNamespace(end=p.D(end))), tick)
        data = np.arange(250.)
        self.assertIsNone(p.windows(data, 248, 5))
        self.assertIsNone(p.windows(data, 250, 5))
        assert_array_equal(p.windows(data, 249, 5)[-1], np.arange(204.5, 250, 10))
        data[249] = np.nan
        self.assertIsNone(p.windows(data, 249, 5))
        self.assertIsNotNone(p.windows(data, 199, 4))

    def test_travel(self):
        now = np.arange(5.)[None]
        future = np.array([[6., 5., 5., 4., 7.]])
        assert_array_equal(p.travel(now, future)[0, 4::5], [5, 2, 7, 3])
        assert_allclose(p.projection(now, now*0), [[5.2, 6.6, 8.2, 10, 12]])
        assert_array_equal(p.inputs(self.rows, True)[7], p.inputs(self.rows)[4])

    def test_roll(self):
        tags = np.array(list('bababa'))
        x = np.arange(12).reshape(6, 2)
        assert_array_equal(p.roll(x, tags)[0], x[[4, 5, 0, 1, 2, 3]])
        rng = np.random.default_rng(3509)
        y, offsets = p.roll(x, tags, np.random.default_rng(3509))
        for tag in 'ab':
            self.assertEqual(offsets[tag], rng.integers(3))
            assert_array_equal(y[tags == tag], np.roll(x[tags == tag], offsets[tag], axis=0))

    def test_regression(self):
        _, dates, x, m, _, j, _, y, speed = p.inputs(self.rows)
        pred, _ = p.fit(dates, x, m, speed, j, y)
        _, test, train, w = next(p.folds(dates))
        assert_allclose(w, [1/8]*4+[1/12]*6)
        d, _ = p.design(x, m, speed, train, w)
        a = np.column_stack((np.ones(len(y)), d[13]))
        assert_allclose(w @ a[train], [1, 0, 0, 0, 0, 0], atol=1e-12)
        assert_allclose(w @ (a[train]**2), np.ones(6))
        for key, n in [('model', 6), ('baseline', 5)]:
            matrix = np.vstack((np.sqrt(w[:, None])*a[train, :n], .5*np.eye(n)[1:]))
            target = np.r_[np.sqrt(w)*(y-j)[train, 19], np.zeros(n-1)]
            b = np.linalg.lstsq(matrix, target, rcond=None)[0]
            assert_allclose(pred[key][test, 13*20+19], j[test, 19]+a[test, :n] @ b)
        x[test] += 100
        d2, _ = p.design(x, m, speed, train, w)
        assert_array_equal(d[:, train], d2[:, train])

    def test_planted(self):
        with redirect_stdout(StringIO()):
            p.planted(self.rows)

    def test_clip_and_score(self):
        _, dates, x, m, _, j, _, y, speed = p.inputs(self.rows)
        forecasts, bad = p.fit(dates, x*0, m, speed, j*0, y*0-2)
        self.assertTrue(bad.all())
        assert_allclose(forecasts['model'][0, :20], [0]*15+[-2]*5)
        e = p.errors(forecasts, y*0+1)
        assert_allclose(p.balanced(e['baseline'], dates)[:20], [1]*15+[3]*5)
        self.assertAlmostEqual(p.balanced(np.arange(13), dates), (1+4.5+9.5)/3)

    def test_decision(self):
        def decide(rival=0, shift=0, fraction=.05, baseline=1):
            return p.verdict(False, .05, baseline, [rival], [shift, 0], [.01], fraction)
        self.assertEqual(decide(), 'candidate')
        self.assertEqual(decide(.05-1e-11), 'retire')
        self.assertEqual(decide(shift=.05), 'inconclusive')
        self.assertEqual(decide(fraction=.051), 'inconclusive')
        self.assertEqual(decide(baseline=0), 'insufficient')


if __name__ == '__main__':
    unittest.main()
