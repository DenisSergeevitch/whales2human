"""Synthetic checks for the screen. No external files needed."""

import contextlib
from datetime import date
from decimal import Decimal
import io
from pathlib import Path
import runpy
import unittest

audit = runpy.run_path(str(Path(__file__).with_name("check.py")))
intervals = runpy.run_path(str(Path(__file__).with_name("intervals.py")))


class Screen(unittest.TestCase):
    def test_pool_by_mark_exclude_both_dates(self):
        day = date(2016, 5, 12)

        def rows(*values):
            return [(0, i, [Decimal(v)]) for i, v in enumerate(values)]

        groups = {("A", day, "1st clicks", "b"): rows("5"),
                  ("A", day, "1st clicks", "a"): rows("3", "3"),
                  ("A", date(2016, 5, 13), "1st clicks", "c"): rows("4"),
                  ("A", day, "systematic recordings", "d"): rows("7"),
                  ("A", date(2016, 5, 14), "1st clicks", "e"): rows("6")}
        may, other = intervals["split"](groups)
        self.assertEqual(intervals["pooled"](may, (1, 2)), [3, 3, 5])
        self.assertEqual(list(other.values()), [[6]])

    def test_even_median_and_inclusive_unrounded_edge(self):
        files = {"even": [Decimal("3.32"), Decimal("3.34")], "far": [Decimal("3.331")]}
        close = intervals["close_files"]
        self.assertEqual(close(files, Decimal("0.02")), {"even": Decimal("3.33")})
        self.assertEqual(close(files, Decimal("0.02"), intervals["median_high"]), {})

    def test_dive_limits(self):
        # Enumerate all positive two-dive splits, including 47 + 1.
        for total in range(2, 151):
            best = max(n // 48 + (total - n) // 48 for n in range(1, total))
            self.assertEqual(audit["ceiling"](total, 2), best)
        self.assertEqual(audit["ceiling"](48, 1), 1)
        with self.assertRaises(ValueError):
            audit["ceiling"](2, 3)

    def test_cuts_stay_separate(self):
        cuts = {i: audit["Cut"](t, 1, True, True, False, False, 81920, "41D")
                for i, t in enumerate([None, 11.749, 0.5, 11.75])}
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(audit["summarize"](cuts), [3])

    def test_channel_and_duration(self):
        for channels in (1, 4):
            fields = (48000 << 44) | ((channels - 1) << 41) | (15 << 36) | 564000
            header = b'fLaC\x80\x00\x00\x22' + bytes(10) + fields.to_bytes(8, "big") + bytes(16)
            rate, count, samples, _ = audit["streaminfo"](header)
            self.assertEqual((count, samples / rate), (channels, 11.75))
            with self.assertRaises(ValueError):
                audit["streaminfo"](header[:-1])


if __name__ == "__main__":
    unittest.main()
