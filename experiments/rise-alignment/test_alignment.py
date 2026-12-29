"""Check exact shuffle expectations against exhaustive permutations."""
from itertools import permutations
from pathlib import Path
import runpy
import unittest

import numpy as np

run = runpy.run_path(str(Path(__file__).with_name('run.py')))


class AlignmentTests(unittest.TestCase):
    def setUp(self):
        self.paths = list(np.random.default_rng(137).integers(0, 12, (5, 6, 2, 5)))
        self.paths[0] = self.paths[0][:, :1]
        self.paths[1] = self.paths[1][:, :1]

    def test_enumeration(self):
        for width in (4, 5):
            truth = self.paths[0][..., :width]
            scores = []
            for order in permutations(range(width)):
                speed, actual, near, far = [abs(p[..., order] - truth) for p in self.paths[1:]]
                scores.append(np.stack((speed - actual, (near + far)/2 - actual), axis=-1))
            np.testing.assert_allclose(run['shuffled'](self.paths, width),
                                       np.mean(scores, axis=0), atol=1e-13, rtol=0)

    def test_fifth_slot_and_omission(self):
        def summarize(values, groups):
            return values.mean(0), values[:2].mean(0), values

        gains, daily = run['expected'](dict(summarize=summarize), {}, self.paths)
        four = run['shuffled'](self.paths, 4)
        five = run['shuffled'](self.paths, 5)
        np.testing.assert_allclose(daily[..., :4, :], four)
        np.testing.assert_allclose(daily[..., 4, :], five.mean(-2))
        np.testing.assert_allclose(gains[..., :2], daily.mean(0), atol=1e-13)
        np.testing.assert_allclose(gains[..., 2:], daily[:2].mean(0), atol=1e-13)
        original = run['summaries'](five)
        np.testing.assert_array_equal(original[..., :4, :], five[..., :4, :])
        np.testing.assert_allclose(original[..., 4, :], five.mean(-2))

    def test_borrowed_losses_separate(self):
        truth = np.ones((1, 1, 5))
        paths = [truth, truth, truth, truth * 0, truth * 2]
        np.testing.assert_array_equal(run['shuffled'](paths, 4), [[[ [0, 1] ] * 4]])


if __name__ == '__main__':
    unittest.main()
