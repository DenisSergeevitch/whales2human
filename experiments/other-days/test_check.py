"""Synthetic checks for the date-blind control. No source data needed."""

import contextlib
from datetime import date, timedelta
import io
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
from check import Score, match


class OtherDays(unittest.TestCase):
    def test_excel_day(self):
        day = date(2016, 5, 12)
        serial = (day - date(1899, 12, 30)).days
        self.assertTrue(check.same_day(str(serial + 0.5), day))
        for value in (serial + 1, None, "bad", "nan"):
            self.assertFalse(check.same_day(value, day))

    def test_twenty_marks_are_nineteen_gaps(self):
        marks = np.arange(24) * 2
        first = match.train(marks)
        # The second train shares twenty, then only nineteen consecutive marks.
        self.assertEqual(check.shared_windows({1: first, 2: match.train(marks[4:] + 1)}), {(1, 2)})
        partial = match.train([*marks[5:], 49])
        self.assertFalse(check.shared_windows({1: first, 2: partial}))

    def test_nonoverlapping_blocks_keep_indices_and_discard_tail(self):
        # The first block spans 12 s. The second just meets the 20 s minimum.
        raw = np.r_[np.arange(25) / 2, 12.1, 13 + np.arange(25) * 20 / 24, 34, 35]
        boat = match.train(raw, boat=True)
        blocks = list(check.blocks(boat))
        self.assertEqual([i for i, _ in blocks], [1, 2])
        self.assertEqual([match.eligible(b) for _, b in blocks], [False, True])
        second = blocks[1][1]
        self.assertEqual((len(second[0]), second[0][0], second[1][0], second[2][0]),
                         (25, 13000, 13, 26))

    def test_reference_files_cannot_enter_either_control(self):
        dates = {("reference", 1): date(2016, 5, 12), ("other", 1): date(2016, 5, 2),
                 ("2015", 1): date(2015, 4, 10)}
        times = np.r_[np.arange(25) / 2, 13 + np.arange(25)]
        samples, totals = check.control_samples(dates, {k: match.train(times) for k in dates})
        self.assertEqual(totals, {2015: 2, 2016: 2})
        self.assertEqual([x[2] for x in samples["2015"]], [date(2015, 4, 10)])
        self.assertCountEqual([(x[1], x[2]) for x in samples["block"]],
                              [(2, date(2015, 4, 10)), (2, date(2016, 5, 2))])

    def test_integer_boundaries_and_two_rivals(self):
        def passes(n, h, a, r):
            return Score(1, date.min, n, h, a, r, False).timing
        self.assertTrue(passes(20, 12, 8, 8))
        self.assertFalse(passes(20, 11, 5, 5))
        self.assertFalse(passes(20, 12, 9, 8))
        self.assertFalse(passes(20, 12, 8, 9))
        self.assertFalse(passes(33, 23, 17, 17))
        self.assertTrue(passes(33, 22, 15, 15))
        self.assertTrue(passes(25, 19, 14, 14))
        self.assertFalse(passes(25, 16, 12, 11))

    def test_changing_day_cannot_change_timing(self):
        # Exact match in one dive, distant alternative with no similar pattern.
        origin = match.CAMERA["sw16_133a"][0]
        times = np.cumsum(np.random.default_rng(21).uniform(0.35, 1.4, 48))
        boat = match.train(times, boat=True)
        dives = {("sw16_133a", 0): match.train(times),
                 ("sw16_134a", 0): match.train(np.arange(22) * 3)}
        for days in (0, 4, -365):
            dt = origin + timedelta(days=days)
            for _, score, key, _, _ in check.search(1, dt, boat, dives):
                self.assertEqual(key, ("sw16_133a", 0))
                self.assertTrue(score.timing)
                self.assertEqual(score.full, days == 0)

    def test_empty_date_is_not_negative_evidence(self):
        miss = Score(1, date.min, 20, 11, 8, 8, False)
        hit = Score(2, date.min, 20, 12, 8, 8, False)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(check.summarize([miss], {date.min}), "none observed")
            self.assertEqual(check.summarize([miss], {date.min, date.max}), "coverage incomplete")
            self.assertEqual(check.summarize([hit], {date.min, date.max}), "other-day pass")


if __name__ == "__main__":
    unittest.main()
