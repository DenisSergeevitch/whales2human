"""Clock checks without access to external datasets."""

import contextlib
from datetime import datetime
import io
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check


class Clocks(unittest.TestCase):
    def test_other_dates_count_files_and_thin_by_whale(self):
        ordered = [(datetime(2015, 3, day, 3, 16, 40), "") for day in (25, 26, 27)]
        photos = [dict(day=f"2015-03-{day}", part="F", whale="1", s=s)
                  for day in (25, 26, 27) for s in (1054, 1060)]
        photos.extend(dict(day="2015-03-25", part="F", whale=w, s=s)
                      for w, s in [("2", 980), ("3", 920), ("0", 1150)])
        counts = check.other_dates(ordered, photos, thin=True)
        self.assertEqual(counts["before"], [(1, ordered[0][0].date(), True, False)])
        self.assertEqual(counts["after"], [(3, ordered[2][0].date(), False, False)])
        self.assertTrue(check.other_dates(ordered, photos, thin=False)["after"][0][3])

    def test_mask_includes_boundaries_and_precedes_grouping(self):
        rows = [dict(day=check.DAY.isoformat(), part="F", whale=check.ID, s=s)
                for s in [399, 400, 1600, 1601]]
        other, held = check.split_photos(rows, 1000)
        self.assertEqual(other[check.ID], [[399], [1601]])
        self.assertEqual(held[check.ID], [[400], [1600]])

    def test_remove_both_versions_of_same_dive(self):
        table = [2000, 4000, 6000, 8000, 10000, check.DIVE, 32000]
        pressure = [d + 1 for d in table]
        a, b = check.pair_starts(table, pressure)
        self.assertEqual((a[1], b[1]), (check.DIVE, check.DIVE + 1))
        self.assertNotIn(check.DIVE + 1, b[0])
        pressure[4] = check.DIVE - 1
        with self.assertRaises(ValueError):
            check.pair_starts(table, pressure)

    def test_keep_disjoint_origins_and_five_second_edges(self):
        ok = lambda t: check.consistent(t, [100], [(200, 202), (230, 235)])
        self.assertTrue(ok(295))
        self.assertTrue(ok(340))
        self.assertFalse(ok(316))
        self.assertFalse(ok(341))

    def test_only_wearer_clock_is_constrained(self):
        shots = {check.ID: [[1000]], "other": [[2000]]}
        kept = list(check.readings(shots, 155, [155], [(1000, 1000)]))
        self.assertEqual(kept, [((check.ID, 1), 1155), (("other", 1), 2000),
                                (("other", 1), 2155)])

    def test_launch_window_and_sign(self):
        lifts = [((check.ID, 1), 1000), (("other", 1), 2000)]
        for lag in check.LAGS:
            for correction, expected in [(0, "ahead"), (lag, "behind")]:
                files = {1: 1020 - correction, 2: 2080 - correction}
                rows = check.matches(files, lifts, lag, (20, 80))
                self.assertEqual(check.choose(rows, lag), expected)
                files[1] -= 1
                self.assertIsNone(check.choose(check.matches(files, lifts, lag, (20, 80)), lag))

    def test_duplicate_episode_ambiguous_and_contradictory_files(self):
        a = {((check.ID, 1), 40)}
        b = {(("other", 2), 23)}
        first = {0: a, 155: set()}
        second = {0: b, 155: set()}
        against = {0: set(), 155: b}
        self.assertIsNone(check.choose({1: first, 2: first}, 155))
        self.assertIsNone(check.choose({1: first, 2: {0: b, 155: a}}, 155))
        self.assertIsNone(check.choose({1: first, 2: second, 3: against}, 155))
        self.assertIsNone(check.choose({1: second, 2: {0: {(("other", 3), 24)}, 155: set()}}, 155))

    def test_target_does_not_choose_its_clock(self):
        def decision(choice, error, shots=None):
            clocks = [("example", 155, [(1000, 1005)], 500)]
            held = {check.ID: [[1345]]} if shots is None else shots
            with contextlib.redirect_stdout(io.StringIO()):
                return check.reveal(clocks, choice, held, 1345, {"main": 495 + error})
        self.assertEqual(decision(None, 0), "recorder unresolved")
        self.assertEqual(decision("ahead", 0), "held-out check failed")
        self.assertEqual(decision("behind", 120), "conditional link")
        self.assertEqual(decision("behind", 120.0001), "held-out check failed")
        self.assertEqual(decision("behind", 0, {}), "held-out check failed")


if __name__ == "__main__":
    unittest.main()
