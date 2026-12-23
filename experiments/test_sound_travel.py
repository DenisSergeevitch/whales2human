"""Synthetic invariants for the two propagation tests. Run with python3 -IB."""
import math
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sound_travel as st


def example(t, tag='182a', depth=0, rc=True):
    return st.Mark(t, tag, t, t+10000, rc, depth, 0, (1, 0, 0), 10)


class TestTravel(unittest.TestCase):
    def test_geometry(self):
        self.assertEqual(math.dist(example(0).point(), example(0, depth=10).point()), 10)
        self.assertEqual(st.delays(150, '182')[0], .1)

    def test_boundary(self):
        a, b = [example(0)], [example(0, '182b', 7500)]
        flags, _, _ = st.warnings('182', a, b)
        self.assertIn('sound', flags[5000])
        self.assertNotIn('sound', flags[10000])
        self.assertIn('instant', flags[0])
        self.assertIn('slow', flags[10000])

    def test_history_window_excludes_left_includes_right(self):
        """Count starts in (t - 120 s, t] in the actual forecast features."""
        t = 62_400_000
        # Different types at the endpoints expose a swap even if the total stays two.
        for left_rc in (True, False):
            marks = {'182a': [example(t-120_000, rc=left_rc),
                              example(t-60_000, rc=not left_rc),
                              example(t, rc=not left_rc)],
                     '182b': [example(t-5_000, '182b', 3000)]}
            expected_a = [0, 2] if left_rc else [2, 0]
            for broad in (False, True):
                with self.subTest(left_rc=left_rc, broad=broad):
                    rows, _ = st.grid('182', marks, 30, broad)
                    # Each pair gives [RC, BUZZ] for the recipient, then the caller.
                    counts = {dst: (x[4:6], x[-7:-5])
                              for dst, time, _, x, _, _ in rows if time == t}
                    self.assertEqual(counts['b'], ([1, 0], expected_a))
                    # A start at t is eligible as a recipient only in the expanded grid.
                    if broad:
                        self.assertEqual(counts['a'], (expected_a, [1, 0]))

    def test_future_fix_ignored(self):
        a = [example(100)]
        b = [example(0, '182b', 9000)]
        base = st.warnings('182', a, b)
        b.append(example(101, '182b', 30000))
        self.assertEqual(st.warnings('182', a, b), base)

    def test_stale_missing_or_buzz(self):
        for t, depth, rc in [(120001, 4000, True), (1000, math.nan, True), (1000, 4000, False)]:
            flags, _, _ = st.warnings('182', [example(t, rc=rc)], [example(0, '182b', depth)])
            self.assertFalse(flags)

    def test_no_double_credit(self):
        # Each leg could borrow 2 seconds separately. Both cannot do so together.
        result = st.path_test(18000, 18000, 9, 9)
        self.assertEqual((result['sum_1'], result['bounded_1']), (1, 1))

    def test_clock_budget(self):
        self.assertEqual(st.path_test(18000, 18000, 8, 12)['bounded_1'], 0)
        x = st.path_test(18000, 18000, 7, 13)
        self.assertEqual((x['sum_1'], x['bounded_1']), (0, 1))
        for dt in (-2, 0, 4):
            self.assertEqual(st.path_test(18000, 18000, 6+dt, 12-dt)['sum_1'], 1)

    def test_error_monotone(self):
        for d in (10, 4000, 16000, 60000):
            x = st.path_test(d, d, 5, 5)
            self.assertGreaterEqual(x['sum_1'], x['sum_3'])
            self.assertGreaterEqual(x['sum_3'], x['sum_5'])
            self.assertGreaterEqual(x['bounded_1'], x['sum_1'])

    def test_marked_onsets_only(self):
        t = 62400000
        marks = {'182a': [example(t-3000), example(t+7000)],
                 '182b': [example(t-5000, '182b', 9000), example(t+5000, '182b', 9000)]}
        rows, _ = st.grid('182', marks, 30, False)
        b = {r[1]: r[4] for r in rows if r[0]=='b'}
        self.assertEqual(b[t], 1)
        self.assertNotIn(t+5000, b)
        self.assertEqual(b[t+10000], 0)

    def test_score(self):
        y = np.array([0, 1])
        s = st.stat(y, np.array([.25, .5]), np.array([0, 1]))
        self.assertAlmostEqual(s['gain'], (.5**2-.475**2)/2)
        self.assertEqual(s['hits'], 1)

    def test_rotation(self):
        d, w = np.arange(7)**2, np.array([0, 0, 1, 1, 0, 0, 1])
        scores = np.correlate(np.r_[d, d[:-1]], w, mode='valid')
        np.testing.assert_equal(scores, [d@np.roll(w, i) for i in range(len(w))])


if __name__ == '__main__':
    unittest.main()
