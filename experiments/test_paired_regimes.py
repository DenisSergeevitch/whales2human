"""Synthetic checks. Run directly with python -I."""
from pathlib import Path
import runpy
from types import SimpleNamespace
import unittest

import numpy as np

p = SimpleNamespace(**runpy.run_path(str(Path(__file__).with_name('paired_regimes.py'))))
equal = np.testing.assert_array_equal


class Panel(unittest.TestCase):
    def test_boundaries(self):
        data = np.arange(251, dtype=float)
        self.assertIsNone(p.windows(data, 248, 5))
        self.assertIsNone(p.windows(data, 251, 5))
        equal(p.windows(data, 249, 5)[-1], [204.5, 214.5, 224.5, 234.5, 244.5])
        data[0] = np.nan
        self.assertIsNone(p.windows(data, 249, 5))
        self.assertIsNotNone(p.windows(data, 250, 5))
        for end, tick in [('1.09999', 20), ('1.1', 21)]:
            self.assertEqual(p.ctx['tick'](SimpleNamespace(end=p.D(end))), tick)

    def test_paths(self):
        now = np.arange(5.)[None]
        prior = now*0
        equal(p.projection(now), [[5, 6, 7, 8, 9]])
        np.testing.assert_allclose(p.projection(now, prior), [[5.2, 6.6, 8.2, 10, 12]])
        y = p.travel(now, np.array([[3, 5, 5, 4, 8]]))
        equal(y[0, 4::5], [6, 2, 8, 4])
        equal(p.mae(np.tile(y, 2)-2, y), np.full((1, 40), 2))

    def test_regimes(self):
        a = np.arange(5.)
        rows = {'one': ('078c', np.ones(10), np.stack([a, a, -a, a, a]),
                        np.stack([-a, a]))}
        equal(p.inputs(rows)[4][:, 0], [1, 1, 1, 1, 0, 0, 0, 1, 1, 0])
        equal(p.inputs(rows, True)[4][:, 0], [-1, 1, -1, 1, 1, -1, 1, -1, -1, -1])
        dates = np.array(list('aabbcc'))
        counts, ok = p.sign_support(dates, np.array([-1, 0, 1, 1, 1, 0]))
        self.assertFalse(ok)
        self.assertEqual(counts['a'], [1, 1, 0])
        self.assertTrue(p.sign_support(dates, np.array([-1, 1]*3))[1])

    def test_weighting_and_floor(self):
        dates = np.array(list('abbc'))
        y = np.repeat(np.array([0., -2., -2., -8.])[:, None], 20, axis=1)
        z = np.ones((4, 1))
        pred, mean, bad = p.fit(dates, z, y*0, y)
        equal(mean[0], np.full(20, -5))
        equal(pred[0], [0]*15+[-4]*5)
        self.assertFalse(bad.any())
        equal(p.balanced(y, dates), np.full(20, -10/3))
        pred, _, bad = p.fit(dates, z*0, y, y+5, clip=False)
        equal(pred, y)
        self.assertTrue(bad.all())
        self.assertTrue(p.fit(dates, z, y, y, x=z)[2].all())

    def test_controls(self):
        scores = dict(m=np.arange(200), x=np.arange(200), sign=np.arange(20),
                      shift=np.arange(2000))
        self.assertEqual(p.select(scores, 753), dict(m=153, x=73, sign=13, shift=753))
        x = np.arange(10).reshape(5, 2)
        tags = np.array(list('bbbaa'))
        equal(p.roll(x, tags)[0], x[[2, 0, 1, 4, 3]])
        rotated, steps = p.roll(x, tags, np.random.default_rng(3516))
        self.assertEqual(list(steps), ['a', 'b'])
        for tag, idx in p.groups(tags).items():
            equal(rotated[idx], np.roll(x[idx], steps[tag], axis=0))
        maxima = np.array([[.2, .3], [.1, .2], [.1, .1]])
        self.assertEqual(p.fractions(maxima, 0, .2+1e-11), (.75, .5))

    def test_decision(self):
        self.assertEqual(p.relative(1., 0.), 0)
        for bad, rival, fraction, expected in [
                (True, 0, .05, 'insufficient'), (False, .05, .05, 'retire'),
                (False, 0, .051, 'inconclusive'), (False, 0, .05, 'candidate')]:
            self.assertEqual(p.verdict(bad, .05, 1, [rival], [0], [.01], fraction), expected)


if __name__ == '__main__':
    unittest.main()
