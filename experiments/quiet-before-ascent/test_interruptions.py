"""Counterexamples for timing, partial records and reuse of a missing mark."""

from itertools import product
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_departure import recount_returns
from interruptions import Gaps, affected, background, retained_cost
from tags import US
from windows import cheapest


def track(times, stop=600):
    return SimpleNamespace(
        start=0, stop=stop, t=np.array(times, dtype=np.int64), z=np.full(stop + 1, 110.0)
    )


class Interruptions(unittest.TestCase):
    def test_edges_of_influence_on_a_clock(self):
        # The 30 s window is open on the left. A fault ending there cannot affect it.
        T = np.array([9658 * US - 1, 9658 * US, 13271 * US - 1, 13271 * US, 13655 * US, 17485 * US])
        np.testing.assert_array_equal(affected("sw14_119b", T), [0, 1, 1, 0, 1, 0])
        self.assertFalse(affected("sw14_119a", T).any())
        self.assertTrue(affected("sw15_078c", np.array([27725 * US]))[0])

    def test_every_cutoff_against_direct_counts(self):
        # Cross both ends at microsecond precision, including exactly L between marks.
        for left, right in product((-1, 0, 1), repeat=2):
            a = track([100 * US + left, 130 * US + right, 171 * US, 202 * US, 410 * US])
            ts = np.arange(185, 590) * US + left
            for length in (10, 30):
                got = Gaps(a, length).fits(ts)
                expected = [
                    cheapest(a.t.tolist(), int(t) - 155 * US, int(t) - 5 * US, length * US)[0] == 0
                    for t in ts
                ]
                np.testing.assert_array_equal(got, expected)

    def test_right_edge_not_a_return(self):
        a = track([100 * US, 160 * US])
        a.z[290] = 45
        stats = Gaps(a, 30).counts(np.array([400 * US]))
        self.assertEqual((stats["possible"], stats["bracketed"], stats["same_spell"]), (1, 0, 0))
        self.assertEqual((stats["right_edge"], stats["shallow_by_edge"]), (1, 1))
        self.assertEqual(stats["shortest_right_us"], 440 * US)

    def test_real_mark_at_start_is_not_a_sentinel(self):
        for marks, expected in [([0, 300 * US], 1), ([300 * US], 0)]:
            stats = Gaps(track(marks), 30).counts(np.array([200 * US]))
            self.assertEqual(
                (stats["bracketed"], stats["same_spell"], stats["left_edge"]),
                (expected, expected, 1 - expected),
            )

    def test_next_mark_deep_can_follow_a_crossing_or_missing_bin(self):
        a = track([95 * US, 310 * US])
        for depth, expected in [(100, (1, 0, 0)), (99, (0, 1, 0)), (np.nan, (0, 0, 1))]:
            a.z[200] = depth
            stats = Gaps(a, 30).counts(np.array([260 * US]))
            self.assertEqual(stats["next_deep"], 1)
            self.assertEqual(
                (stats["same_spell"], stats["crossing"], stats["has_missing"]), expected
            )

    def test_independent_cutoff_scan_subsecond_clocks(self):
        tag = track([30 * US, 120 * US, 150 * US + 1, 180 * US, 250 * US, 310 * US, 360 * US])
        tag.z[200] = np.nan
        tag.z[290] = 95
        a = SimpleNamespace(
            x=tag.t.tolist(),
            offset=US // 2,
            beg=np.maximum.accumulate(np.where(tag.z >= 100, 0, np.arange(len(tag.z)) + 1)),
        )
        b = SimpleNamespace(offset=US)
        starts = list(range(190, 590, 3))
        for length in (30, 10):
            direct = recount_returns(a, b, starts, length)
            by_gap = Gaps(tag, length).counts(np.array(starts) * US - a.offset + b.offset)
            self.assertGreater(direct["same_spell"], 0)
            for key, value in direct.items():
                self.assertEqual(by_gap[key], value, key)

    def test_all_gaps_one_outcome(self):
        a = track([100 * US, 140 * US, 180 * US, 220 * US, 250 * US])
        a.z[110] = 65
        stats = Gaps(a, 30).counts(np.array([255 * US]))
        self.assertEqual((stats["witnesses"], stats["possible"], stats["bracketed"]), (3, 1, 1))
        self.assertEqual((stats["crossing"], stats["same_spell"], stats["same_120m"]), (1, 1, 0))

    def test_overlapping_opportunities_share_the_removal(self):
        # Both 150 s ranges are blocked by the same six marks.
        a = track(np.arange(100, 251, 29) * US)
        ts = np.array([258 * US, 259 * US])
        self.assertEqual(retained_cost(a, ts), [0, 1, 1])

    def test_cost_index_shifts_only_for_an_already_free_target(self):
        a = track(np.arange(100, 251, 29) * US)
        times = np.array([258, 259, 500]) * US
        all_targets = retained_cost(a, times)
        self.assertEqual(all_targets, [0, 0, 1, 1])
        self.assertEqual(retained_cost(a, times[:2]), all_targets[1:])
        self.assertNotEqual(retained_cost(a, times[1:]), all_targets[1:])

    def test_exact_restart_and_window_start(self):
        # Last allowable cutoff is 205. A mark at 175 is outside (175,205].
        dense = list(range(10 * US, 176 * US, 15 * US))
        for q, fit in ((205 * US, False), (205 * US + 1, True)):
            a = track(dense + [q])
            self.assertEqual(Gaps(a, 30).fits(np.array([210 * US]))[0], fit)

    def test_background_uses_offset_and_keeps_both_anchor_boundaries(self):
        a, b = track([526 * US, 700 * US], 1800), track([], 1800)
        a.deep = np.ones(1801, dtype=bool)
        b.risk = np.arange(1801) == 550
        b.follow = lambda s, h: s + h <= 1800
        a.offset, b.offset = 27 * US + 300_000, 0
        b.z[700] = np.nan
        # anchor 550 permits 573..1160, excluding second 700.
        t = background(a, b)
        self.assertEqual((len(t), t[0], t[-1]), (587, 573 * US - a.offset, 1160 * US - a.offset))
        self.assertNotIn(700 * US - a.offset, t)


if __name__ == "__main__":
    unittest.main()
