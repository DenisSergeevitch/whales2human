"""Small constructed cases; no archives needed."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run


class LandingTest(unittest.TestCase):
    def test_mirror_and_boundary(self):
        for sign in [-1, 1]:
            for delta, category in [(-11, 0), (-10, 1), (9.99, 1), (10, 2)]:
                self.assertEqual(run.classify(sign, 100, 100 + sign * delta), category)

    def test_issue(self):
        t = np.arange(8) * 600
        a = run.Track(t, np.arange(8), np.full(8, 100.), np.array([0, 0, 1, 0, 0, 0, 0, 0]))
        b = run.Track(t, np.arange(8), np.arange(8) * 10., np.zeros(8))
        row = run.issue('g', 'b', b, a, 4, 3)
        self.assertEqual((row.mark, row.a_row, row.x[:5]), (1, 2, (40, 1, 60, 10, 10)))
        self.assertEqual(run.issue('g', 'b', run.truncate(b, 4), run.truncate(a, 3), 4, 3), row)
        self.assertEqual(run.issue('g', 'b', b, a, 4, 2), 'edge')
        self.assertEqual(run.issue('g', 'b', b, a._replace(ticks=t + 1), 4, 3), 'edge')
        self.assertEqual(run.issue('g', 'b', b, a._replace(ticks=t - 600), 4, 3), 'edge')

    def test_cases(self):
        t = np.arange(10) * 600
        a = run.Track(t, np.arange(10), np.full(10, 110.), np.r_[np.zeros(9), np.nan])
        b = run.Track(t, np.arange(10), np.arange(10) * 10., np.zeros(10))
        # B rows 4,6,8 issue. Row 8 lacks follow-up; 9 cannot replace it.
        why = run.Counter()
        rows = run.cases('g', 'b', b, a, why, space=True)
        self.assertEqual([r.b_row for r in rows], [4, 6])
        self.assertEqual(why['lost0'], 1)
        self.assertEqual(why['spaced'], 3)
        self.assertEqual(rows[0].future, 0)
        self.assertEqual(rows[1].future, -1)
        self.assertEqual(sum(why.values()), len(t))

    def test_forecast(self):
        rows = [run.Case('g', 'b', i, i, i, (0.,) * 14, i % 2, i % 3) for i in range(6)]
        probs, q = run.forecast(rows, rows)
        h, c, f, constant = probs
        np.testing.assert_allclose(q, .5)
        np.testing.assert_allclose(h, 1 / 3)
        np.testing.assert_allclose(probs.sum(axis=2), 1.)
        np.testing.assert_array_equal(f[:, 2], c[:, 2])
        np.testing.assert_allclose(f[1], constant[1])
        self.assertAlmostEqual((f[1, 1] / f[1, 0]) / (f[0, 1] / f[0, 0]), 2.)
        self.assertEqual(run.loss(rows, probs)[1, 2], run.loss(rows, probs)[2, 2])

    def test_challenge(self):
        rows = [run.Case('g', 'b', i, i, i, (0.,) * 14, 1, 0, 0) for i in range(4)]
        c = np.ones((4, 3)) / 3
        result = run.challenge(rows, c, np.full(4, .5))
        self.assertEqual(result['tail'], 1.)
        self.assertEqual(result['movable'], 0)
        self.assertLess(result['slope'], 0)
        self.assertEqual(result['ceiling'], 0.)
        self.assertGreater(result['decoy'], result['real'])

    def test_verdict(self):
        self.assertEqual(run.verdict(False, -1, False), 'inconclusive')
        self.assertEqual(run.verdict(True, 0, True), 'retire')
        self.assertEqual(run.verdict(True, .0009, True), 'inconclusive')
        self.assertEqual(run.verdict(True, .01, False), 'inconclusive')
        self.assertEqual(run.verdict(True, .001, True), 'candidate')

    def test_summarize(self):
        rows = [run.Case('g', 'b', i, i, i, (0.,) * 14, i % 2, i % 3) for i in range(6)]
        self.assertEqual(run.summarize(rows), [[1, 1, 1], [1, 1, 1]])
        self.assertEqual(run.summarize(rows[:1]), [[1, 0, 0], [0, 0, 0]])


if __name__ == '__main__':
    unittest.main()
