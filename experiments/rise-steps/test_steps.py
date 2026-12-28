"""Synthetic checks for the one-second rise replay."""
from pathlib import Path
import runpy
import unittest

import numpy as np

run = runpy.run_path(str(Path(__file__).with_name('run.py')))


class StepTests(unittest.TestCase):
    def test_reversal_and_reset_between_models(self):
        signed = np.array([[[-2, 1, 0, 0, -1], [1, 2, 3, 4, 5]]])
        up = np.array([[[2, 2, 3, 3, 4], [0, 0, 0, 0, 0]]])
        paths = np.stack((signed + up, up, signed + 2*up, signed), axis=2)
        np.testing.assert_array_equal(run['steps'](up, paths),
                                      [[[2, 0, 1, 0, 1], [0]*5]])
        paths[0, 0, 3, 2] += 1
        with self.assertRaises(AssertionError):
            run['steps'](up, paths)

    def test_primary_threshold_support_and_fifth_step(self):
        values = np.ones((5, 4))
        values[0] = -1
        values[4] = -100
        support = np.array([True]*4 + [False])
        gains, passed = run['primary'](values, support)
        np.testing.assert_array_equal(gains, [.5]*4)
        self.assertTrue(passed)
        support[2] = False
        self.assertFalse(run['primary'](values, support)[1])
        support[2] = True
        values[:, 3] = 1e-10
        self.assertFalse(run['primary'](values, support)[1])

    def test_parent_and_first_step_checks(self):
        ids = np.arange(500)
        support = np.ones(500, dtype=bool)
        values = np.arange(2000.).reshape(100, 5, 4)
        rows = [dict(global_id=i, support='True', **dict(zip(run['KEYS'], row)))
                for i, row in enumerate(values.reshape(500, 4))]
        verify = run['verify']
        verify(rows, ids, support, values, values)
        for key in run['KEYS']:
            with self.assertRaises(AssertionError):
                verify([dict(rows[0], **{key: -1}), *rows[1:]], ids, support, values, values)
        with self.assertRaises(AssertionError):
            verify(rows, ids, support, values, values + 1)
        with self.assertRaises(ValueError):
            verify(rows, ids, ~support, values, values)
        with self.assertRaises(ValueError):
            verify(rows, ids[::-1], support, values, values)

    def test_score_column_order(self):
        def summarize(values, groups):
            return values.mean(0), np.delete(values, 2, axis=0).mean(0), values

        api = dict(contrasts=lambda a, b: (a, b), summarize=summarize)
        paths = [np.array([1., 3., 8.]), np.array([4., 6., 11.])]
        gains, daily = run['scores'](api, {}, paths)
        np.testing.assert_array_equal(gains, [4, 7, 2, 5])
        np.testing.assert_array_equal(daily[2], [8, 11])


if __name__ == '__main__':
    unittest.main()
