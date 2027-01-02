"""Direct reads, reversal order and background positions without field data."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import readout as r


class SampleReadout(unittest.TestCase):
    def test_midpoint_rounds_later(self):
        x = [np.nextafter(2.5, 0), 2.5, np.nextafter(2.5, 3), 3.5, -.5]
        np.testing.assert_array_equal(r.nearest(np.array(x)), [2, 3, 3, 4, 0])

    def test_on_either_side_of_half_sample_background(self):
        early = np.array([[40., 40.0625]])
        late = np.array([[40., 40.5, 41., 41.5]])
        train, _, counts = r.indices(early, late, 12.5)
        np.testing.assert_array_equal(train[0][0], [[500, 501], [288, 288], [713, 713]])
        for x, offset in zip(train[1:], (212, 213), strict=True):
            np.testing.assert_array_equal(x[0], [[500, 501], [500-offset, 501-offset],
                                                 [500+offset, 501+offset]])
        self.assertEqual(counts[4:], [2, 4, 2, 4])

    def test_reversal_order_changes_only_interior(self):
        late = np.array([[40.04, 40.56, 41.04, 41.64]])
        train, tests, counts = r.indices(late[:, :-1], late, 10)
        self.assertEqual(len(train), 1)
        np.testing.assert_array_equal(tests[0, 0], [[400, 406, 410], [400, 405, 410],
                                                    [400, 404, 410]])
        for choice in (1, 2):
            np.testing.assert_array_equal(tests[:, :, choice, ::2], tests[:, :, 0, ::2])
        self.assertEqual(counts, [1, 6, 1, 2])

    def test_time_then_axis_and_step(self):
        d = np.arange(36.).reshape(-1, 3)
        for step in r.base.STEPS:
            x = d[3 + step:8 + step].ravel()
            got = r.vectors(d, np.array([[6]]), step)
            np.testing.assert_allclose(got[0], x / np.linalg.norm(x))

    def test_normalize_before_averaging(self):
        d = np.zeros((12, 3))
        d[8, 1] = 100
        expected = np.zeros((1, 15))
        expected[0, 7] = .5
        np.testing.assert_array_equal(r.vectors(d, np.array([[3, 9]]), 0), expected)

    def test_bad_reads_stop(self):
        d = np.zeros((12, 3))
        for center in (2, 11):
            with self.assertRaises(ValueError):
                r.vectors(d, np.array([[center]]), 0)
        d[5, 1] = np.nan
        with self.assertRaises(ValueError):
            r.vectors(d, np.array([[6]]), 0)

    def test_integer_times_reproduce_linear_grid(self):
        rng = np.random.default_rng(4678)
        early = np.arange(32)[:, None] * 90 + 30 + np.arange(48) * .5
        late = 3000 + np.cumsum(rng.integers(1, 4, size=(2, 49)), axis=1) * .5
        train, tests, counts = r.indices(early, late, 10)
        self.assertEqual(counts, [0, 192, 0, 4])
        for d in r.operators(rng.normal(size=(32000, 3))):
            ref = r.base.grid(d, 10, early, late)
            for got in r.direct(d, train, tests):
                np.testing.assert_allclose(got, ref, atol=1e-12, rtol=0)


if __name__ == "__main__":
    unittest.main()
