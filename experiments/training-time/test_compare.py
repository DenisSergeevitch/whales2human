"""Small synthetic checks. No recording files required."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import compare as c


class TrainingTime(unittest.TestCase):
    def test_coverage(self):
        early = [[48, 60]]
        c.coverage(early, [[130]], 0, 200)
        with self.assertRaises(ValueError):
            c.coverage(early, [[130]], 1, 200)
        with self.assertRaises(ValueError):
            c.coverage(early, [[124]], 0, 200)

    def test_nearest_including_edges(self):
        times = np.array([0., 2., 4.])
        centers = np.array([-.08, .09, 1.95, 3., 4.05, 5.])
        self.assertEqual(c.nearby(times, centers, 12.5), 3)
        self.assertEqual(c.nearby(times, centers, 10), 4)

    def test_move_both_subtracted_views(self):
        d = np.random.default_rng(23).normal(size=(4000, 3))
        early = [75 + i * 8 + np.arange(48) / 3 for i in range(20)]
        for rate in (10, 12.5):
            for delta in (-30, 30):
                views = np.stack([[c.vector(d, t + s, rate)[0]
                                   for s in (delta, delta - 17, delta + 17)] for t in early])
                np.testing.assert_allclose(c.fit(d, rate, early, delta), c.template(views),
                                           rtol=0, atol=1e-10)

    def test_decisions_precede_averaging(self):
        scores = np.zeros((1, 3, 2, 3, 3))
        scores[0, :, :, 0, 1] = [[1, -1], [-20, -1], [1, 1]]
        scores[0, 0, :, 1:, 1] = -1
        metrics = c.summarize(scores)[0]
        np.testing.assert_array_equal(metrics[..., 0],
                                      [[.5, 1, 0], [1, .5, .5], [1, 0, 0], [0, 0, 0]])
        self.assertEqual(c.lead(metrics[0, :, 0]), 0)
        np.testing.assert_array_equal(metrics[..., 1], [[.5]*3, [.5]*3, [0]*3, [0]*3])

    def test_omissions_and_each_control(self):
        def decision(gaps, offsets=(0, 0)):
            groups = {}
            for k, gap in enumerate(gaps):
                groups[k] = np.zeros((4, 3))
                groups[k][0] = [.5 + gap, .5 + offsets[0], .5 + offsets[1]]
            with redirect_stdout(StringIO()):
                return c.report(groups, 5)

        self.assertTrue(decision([.1]*5))
        self.assertFalse(decision([.1]*4))
        self.assertFalse(decision([.2, .04, .04, .04, .04]))
        self.assertFalse(decision([.1]*5, (.2, -.2)))
        self.assertFalse(decision([.4, .4, 0, 0, 0]))

    def test_equal_tags_within_wearer(self):
        tags = {"sw14_114b": .2, "sw16_133a": .6, "sw16_103a": .1, "sw16_134a": .9}
        self.assertEqual(c.shift.grouped(tags, c.replay.other), {5987: .4})
        self.assertEqual(c.shift.grouped(tags, c.named), {5987: .6})


if __name__ == "__main__":
    unittest.main()
