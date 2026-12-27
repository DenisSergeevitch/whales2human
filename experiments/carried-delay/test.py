"""Run python -I experiments/carried-delay/test.py without source files."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score  # noqa: E402
from trains import KINDS, change, costs, windows  # noqa: E402


class TimingTest(unittest.TestCase):
    def test_center(self):
        g = np.ones((1, 15))
        for j in (1, 4, 8):
            target, plain, mark, slower, missing = [change(g, j, k) for k in KINDS]
            self.assertTrue(np.array_equal(target[:, :5+j], mark[:, :5+j]))
            self.assertTrue(np.array_equal(target[:, :5+j], slower[:, :5+j]))
            self.assertEqual(costs(target)[0, 3, j-1], 0)
            for ctrl in (plain, mark, slower, missing):
                self.assertGreater(costs(ctrl)[0, 3, j-1], .14)
            self.assertEqual(costs(mark)[0, 2, j-1], costs(plain)[0, 2, j-1])

    def test_alignment(self):
        rng = np.random.default_rng(142)
        g = rng.uniform(.36, .58, (10, 15))
        for j in (1, 4, 8):
            expected = costs(g[:, :14])[:, :, j-1]
            changed = g.copy()
            changed[:, j+6:] += 4
            np.testing.assert_array_equal(expected, costs(changed[:, :14])[:, :, j-1])
        np.testing.assert_array_equal(costs(g[:, :14]), costs(3*g[:, :14]))

    def test_nonoverlap_and_abstention(self):
        t = np.arange(36.)
        counts, blocks, ok, short = windows(np.r_[t, 1., np.nan])
        self.assertEqual(counts, [38, 36, 31, 2, 2, 2, 2])
        self.assertEqual(len(blocks), len(ok))
        self.assertEqual(short.shape, (2, 7))
        counts, *_ = windows(t[:24])
        self.assertEqual(counts[-4:], [2, 2, 1, 1])

    def test_altered_order(self):
        g = np.ones((1, 15))
        g[0, 6:8] = .1
        shifted = change(g, 1, "mark")
        np.testing.assert_allclose(shifted[0, 5:9], [1.1, .1, .05, .95])

    def test_no_reselection(self):
        g = np.full((2, 15), .5)
        g[1, 5] = .9
        original = g.copy()
        tallies = score.calls(g, np.array(score.CUT), .25)
        np.testing.assert_array_equal(g, original)
        np.testing.assert_array_equal(tallies[0, 3], [2, 0, 0, 0, 0, 0])
        self.assertTrue(np.all(tallies[3] <= 16))

    def test_adjacent(self):
        raw = np.array([[1., 1., 1., 1., 1., 1.25, 1.25]])
        count, row = next(score.natural(raw))
        self.assertEqual(count, [1, 1])
        np.testing.assert_array_equal(row[1:5], [.5, .25, 0., .125])


if __name__ == "__main__":
    unittest.main()
