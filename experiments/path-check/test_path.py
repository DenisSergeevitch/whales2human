"""Run with python -I test_path.py. The full replay also checks leakage and scores."""
from pathlib import Path
import runpy
import unittest

import numpy as np

project = runpy.run_path(str(Path(__file__).with_name('run.py')))['project']


class PathTests(unittest.TestCase):
    def test_feasible_reversals(self):
        path = np.array([[1, 1, 1, 4, 4, 0, 2, 2, 2, 3,
                          1, 3, 3, 6, 7, 1, -1, -1, 2, 1]], float)
        strict, relaxed, signed, count = project(path)
        for result in (strict, relaxed, signed):
            np.testing.assert_array_equal(result, path)
        np.testing.assert_array_equal(count, [0])

    def test_simultaneous_and_tie(self):
        # Two predictors with movement in the first second only.
        paths = np.repeat([[2., 2., 4., 0., 1., 3., 4., -2.]], 5, axis=1)
        strict, relaxed, signed, count = project(np.vstack((paths, paths * 0)))
        np.testing.assert_array_equal(count, [1, 1])
        np.testing.assert_array_equal(strict[0], np.repeat([2, 0, 2, 2, 0, 3, 3, -3], 5))
        np.testing.assert_array_equal(relaxed[0], paths[0])
        np.testing.assert_array_equal(signed[0], np.repeat([0, 0, 0, 0, 0, 2, 2, -2], 5))
        np.testing.assert_array_equal(project(strict)[3], [0, 0])

    def test_negative_coefficients(self):
        paths = np.repeat([[0., 0., -3., 1.]], 5, axis=1)
        for result in project(paths)[:2]:
            np.testing.assert_array_equal(result, np.zeros_like(paths))

    def test_threshold(self):
        paths = np.repeat([[0., 0., 0., 1e-11, 0., 0., 0., 1e-9]], 5, axis=1)
        np.testing.assert_array_equal(project(paths)[3], [0, 1])


if __name__ == '__main__':
    unittest.main()
