"""Synthetic tests only. Do not import any external PR code."""

import runpy
import unittest
from pathlib import Path

import numpy as np

api = runpy.run_path(str(Path(__file__).with_name("missed_search_beat.py")))
S = api["S"]


def stream(times):
    return api["Stream"](
        np.array(times, dtype=np.int64), np.zeros(len(times)), np.arange(len(times))
    )


def cases(a, b):
    return api["select"](stream(a), stream(b), api["rhythm"](a), api["rhythm"](b))[1]


class Tests(unittest.TestCase):
    def test_blind(self):
        a = np.arange(11) * S
        b = np.delete(a, 6)
        match = api["flank"]
        self.assertEqual(len(match(a, b, 5)), 3)  # ambiguous periodic case
        a[3] += 23_000_000
        b = np.delete(a, 6)
        self.assertEqual(match(a, b, 5), [(5, 7)])
        for fill, code in [
            ([], "empty"),
            ([5.5], "early"),
            ([6], "center"),
            ([6.5], "late"),
            ([6, 6.1], "many"),
        ]:
            t = np.sort(np.r_[b, np.array(fill) * S]).astype(np.int64)
            self.assertEqual(match(t, b, 5), [(5, 6 + len(fill))])
            self.assertEqual(api["reveal"](t, 5, 6 + len(fill), S), code)
        self.assertEqual(match(a + 120 * S, b, 5), [])
        a[7:] += 5_000_001
        self.assertEqual(match(a, b, 5), [])

    def test_issue(self):
        b = np.r_[np.arange(6) * S, 7 * S]
        a = np.arange(10) * S
        c = cases(a, b)
        self.assertEqual(c.key.tolist(), [5])
        self.assertEqual(c.mask.tolist(), [[True, True]])
        self.assertTrue(c.y[0] and c.x[0, 24])
        late = b.copy()
        late[-1] = 8 * S
        other = cases(a, late)
        self.assertFalse(other.y[0])
        np.testing.assert_array_equal(c.x, other.x)
        for delta, score in [(0, 0), (1, 1)]:
            b[-1] = 6_600_000_000 + delta
            self.assertEqual(len(cases(a, b).key), score)
        self.assertEqual(len(cases(a, b[:-1]).key), 0)

    def test_distinct(self):
        a = np.arange(10) * 900_000_000
        b = np.r_[np.arange(6) * S, 7 * S]
        c = cases(a, b)
        self.assertEqual(c.mask.tolist(), [[False, False]])
        self.assertFalse(c.x[0, 24])
        np.testing.assert_allclose(api["weights"]([1, 1, 2]), [0.5, 0.5, 1])

    def test_history_is_strictly_past(self):
        t = np.array([0, 1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 15]) * S
        odds = np.exp(api["previous"](t, api["rhythm"](t)))
        np.testing.assert_allclose(odds[:6], 1 / 5)
        np.testing.assert_allclose(odds[6:12], 2 / 5)
        self.assertAlmostEqual(odds[-1], 2 / 6)
        # An occupied second can contribute at most one even in a rapid burst.
        times = np.array([0, S, 2 * S - 3, 2 * S, 29 * S, 30 * S])
        self.assertEqual(api["active"](times, np.array([30 * S])).tolist(), [4])

    def test_cue_deadline(self):
        b = np.r_[np.arange(6) * S, 7 * S]
        for tick, hit in [
            (5_799_999_999, 0),
            (5_800_000_000, 1),
            (6_200_000_000, 1),
            (6_200_000_001, 0),
        ]:
            a = np.r_[np.arange(6) * S, tick, 7 * S]
            self.assertEqual(cases(a, b).x[0, 24], hit)
        self.assertEqual(len(cases(np.arange(7) * S, b).key), 0)

    def test_shortest_period_cutoff(self):
        # At P = 250 ms the last B + 300 ms is both the cue edge
        # and issue minus 100 ms. Hold coverage fixed while perturbing A.
        p = S // 4
        past = np.arange(6) * p
        last = past[-1]
        b = np.r_[past, last + 2 * p]
        cut = last + 300_000_000
        issue = last + 400_000_000
        # Keep history distinct from B, including its shared-copy check.
        history = last - np.arange(5, -1, -1) * 300_000_000
        at_edge = cases(np.r_[history, cut], b)
        self.assertEqual(at_edge.key.tolist(), [5])
        self.assertTrue(at_edge.x[0, 24])
        self.assertEqual(cases(np.r_[history, cut - 1], b).key.size, 0)
        clean = cases(np.r_[history, issue + 1], b)
        self.assertFalse(clean.x[0, 24])
        for tick in (cut + 1, issue - 1, issue):
            extra = cases(np.r_[history, tick, issue + 1], b)
            np.testing.assert_array_equal(clean.key, extra.key)
            np.testing.assert_array_equal(clean.x, extra.x)
            np.testing.assert_array_equal(clean.mask[:, 0], extra.mask[:, 0])

    def test_future(self):
        b = np.arange(20) * S
        a = b.copy()
        a[:10] += np.arange(10) * 20_000_000
        self.assertEqual(api["shared"](a, b, 7 * S), (False, True))


if __name__ == "__main__":
    unittest.main()
