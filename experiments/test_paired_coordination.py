"""Synthetic checks for paired_coordination.py, runnable with python3 -I."""
from pathlib import Path
import runpy
import unittest

import numpy as np

c = runpy.run_path(str(Path(__file__).with_name('paired_coordination.py')))


class Coordination(unittest.TestCase):
    def test_boundaries(self):
        data = np.arange(201.)
        data[200] = np.nan
        window = c['windows']
        self.assertIsNone(window(data, 198, 4))
        self.assertIsNone(window(data, 200, 4))
        np.testing.assert_equal(window(data, 199, 4)[-1], np.arange(154.5, 200, 10))
        self.assertIsNone(window(data, 98, 2))
        self.assertEqual(window(data, 99, 2)[0, 0], 4.5)
        data[0] = np.nan
        self.assertIsNone(window(data, 99, 2))

    def test_motion(self):
        w = np.array([[[0, 0, 0, 0, 4], [0, 0, 0, 0, 8], [8, 9, 9, 9, 9], [10]*5]])
        aw = np.array([[[0]*5, [-3, 0, 0, 0, 9]]])
        rows = {'a': ('078a', [1]*5, w[0], aw[0])}
        m, p, y = c['inputs'](rows)[3:]
        np.testing.assert_equal(m, [[3, 0, 3, 2.75, -.25, 4.75, 0, 0]])
        np.testing.assert_equal(p, [np.arange(1, 6)*.25])
        np.testing.assert_equal(y, [[1]*5])
        early = c['inputs'](rows, True)[3]
        np.testing.assert_equal(early, [[3, 0, 3, 1, -2, 2, 1, 1]])

    def test_amplitude(self):
        dates = np.array(list('abbc'))
        x = np.array([[1.], [2.], [2.], [3.]])
        m = np.ones_like(x)
        p = np.ones((4, 5))
        y = p+np.array([[2.], [4.], [6.], [99.]])*c['F'][2]
        pred, weak = c['fit'](dates, x, m, p, y)
        # Holding c out, E[zY]/E[z²] along Late is (2+2*5)/(1+4).
        expected = 1+.8*12/5*3*c['F'][2]
        np.testing.assert_allclose(pred[3, 2], expected)
        self.assertFalse(weak[2])
        self.assertAlmostEqual(c['errors'](pred, y)[3, 2], (99-.8*12/5*3)*.3)
        self.assertEqual(c['balanced'](np.array([0, 3, 3, 0]), dates), 1)
        zero, weak = c['fit'](dates, x, 0*m, p, y)
        self.assertTrue(weak.all())
        self.assertTrue((zero == 1).all())
        self.assertTrue(c['fit'](dates, m, x, p, y)[1].all())

    def test_joint_roll(self):
        tags = np.array(list('babab'))
        x = np.arange(25).reshape(5, 5)
        np.testing.assert_equal(c['roll'](x, tags)[0], x[[4, 3, 0, 1, 2]])
        rng = np.random.default_rng(3494)
        rotated, offsets = c['roll'](x, tags, np.random.default_rng(3494))
        for tag, idx in [('a', [1, 3]), ('b', [0, 2, 4])]:
            step = rng.integers(len(idx))
            self.assertEqual(offsets[tag], step)
            np.testing.assert_equal(rotated[idx], x[np.roll(idx, step)])

    def test_decision(self):
        decide = c['verdict']
        args = [.05, 1, [.01]*3, [.04]*2, [.01]*14, .05]
        self.assertEqual(decide(False, *args), 'candidate')
        self.assertEqual(decide(True, *args), 'insufficient')
        args[4][-1] = 0
        self.assertEqual(decide(False, *args), 'inconclusive')
        args[2][1] = .05-1e-11
        self.assertEqual(decide(False, *args), 'retire')


if __name__ == '__main__':
    unittest.main()
