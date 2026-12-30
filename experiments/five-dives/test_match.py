"""Synthetic boundary and control cases. Run with python3 -I."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import match
import openings as clocks
import followup


class ReviewChecks(unittest.TestCase):
    def test_only_focal_rows_with_the_selected_id(self):
        def row(focal, whale, clicks):
            return dict(Tag="sw114b", Focal=focal, IDN=whale, nClicks=str(clicks))

        rows = [row("1.0", "5987", 5), row("1.0", "5987", 6), row("0.0", "5987", 7),
                row("", "0", 8), row("1.0", "0", 9)]
        self.assertEqual(followup.focal_counts(rows), {("5987", "sw114b"): {5: 1, 6: 1}})

    def test_late_window_stops_at_dive_end_or_ten_minutes(self):
        times = np.r_[799.95, np.arange(800, 821), 821, 1399, 1400]
        self.assertIsNone(followup.window(times, 800, 820))
        self.assertEqual(list(followup.window(times, 800, 821)), list(range(0, 4200, 200)))
        self.assertEqual(followup.window(times, 800, 1500)[-1], 599 * 200)

    def test_gap_shuffle_preserves_the_partial_block(self):
        boat = np.r_[0, np.cumsum(np.arange(1, 13))]

        class Reverse:
            def permutation(self, n):
                return range(n - 1, -1, -1)

        result = followup.shuffled(boat, 5, Reverse())
        self.assertEqual(list(np.diff(result)), [11, 12, 6, 7, 8, 9, 10, 1, 2, 3, 4, 5])
        self.assertEqual(result[-1], boat[-1])

    def test_an_exact_tie_cannot_pass_timing(self):
        boat = np.arange(25) * 1000
        tag = match.ticks(boat)
        _, h, a, r, hit, passed, lead = followup.score(boat, {1: tag, 2: tag})
        self.assertEqual((h, a, r, hit, passed, lead), (25, 25, 25, True, False, 0))


class Timing(unittest.TestCase):
    def test_minimum_support(self):
        self.assertFalse(match.eligible(match.train(np.arange(19) * 2)))
        self.assertFalse(match.eligible(match.train(np.arange(20))))
        self.assertFalse(match.eligible(match.train([], boat=True)))
        data = match.train([*range(19), 20, 20.149, 20.150, 180, 180.001], boat=True)
        self.assertEqual(list(data[0][-3:]), [20000, 20150, 180000])

    def test_scale_and_offset(self):
        t = np.arange(0, 150000, 750)
        tag = 9000 + match.ticks(t, -4)
        result = match.fit(t, tag)
        # At 30 ms two nearby slopes also fit. Prefer the one closest to
        # unit scale and its earliest tied offset. At 15 ms only -4 fits.
        self.assertEqual(result["main"], (len(t), -3, 8994))
        self.assertEqual(result["tight"], (len(t), -4, 8997))
        self.assertLess(result["fixed"][0], len(t))

    def test_both_edges_and_half_ticks(self):
        self.assertEqual(list(match.ticks(np.array([0, 2500, 7500]), 4)), [0, 500, 1502])
        self.assertEqual(match.fit(np.array([30]), np.array([0]))["fixed"], (1, 0, 0))
        self.assertEqual(match.fit(np.array([0]), np.array([120006]))["main"], (1, 0, 120000))

    def test_intervening_mark_breaks_raw_run(self):
        boat = match.train([*range(48), 23.1])
        tag = match.train(np.arange(48))
        self.assertEqual(match.runs(boat, tag, 0, (48, 0, 0), 6), (48, 24))

    def test_rival_reversal_and_clock(self):
        dt = match.CAMERA["sw16_133a"][0]
        d1, d2 = ("sw16_133a", 120), ("sw16_133a", 600)
        wins = {d1: (12, 0, 0), d2: (8, 0, 0)}
        self.assertEqual(match.outcome(dt, 0, 20, wins, {d1: (8,)})[-1], (True, True, False))
        self.assertFalse(any(match.outcome(dt, 5, 20, wins, {d1: (9,)})[-1]))
        wins[d2] = wins[d1]
        self.assertFalse(any(match.outcome(dt, 5, 20, wins, {d1: (8,)})[-1]))

    def test_photograph(self):
        dt, name = match.CAMERA["sw16_133a"]
        photos = [(dt, name, "1")]
        self.assertEqual(match.photo_name(photos, dt, 30), name)
        self.assertEqual(match.photo_name(photos, dt, 421), "lag")
        self.assertEqual(match.photo_name(photos + [(dt, "2", "1")], dt, 30), "ambiguous")

    def test_one_file_cannot_fill_two_slots(self):
        self.assertEqual(clocks.bounds([{1, 2}, {3}, {3}]), ([1, 2, 3], 2))


if __name__ == "__main__":
    unittest.main()
