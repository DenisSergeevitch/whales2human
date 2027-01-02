"""Data-free checks of timing, count conventions and deployment identity."""
import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from diagnose import across_years, common_flips, counts


class ReviewTests(unittest.TestCase):
    def test_shared_shift(self):
        t = np.array([0])
        # Two edge starts can both leave independently, but always cover for one shift.
        s = np.array([931, 60461])
        self.assertEqual(counts(s, t, pad=-1000).item(), 0)
        self.assertFalse(common_flips(s, t).item())
        # Both extremes and zero have a start. A gap opens from +100 up to +700 ms.
        s = np.array([-700, 59900])
        for offset in [-1000, 0, 1000]:
            self.assertEqual(counts(s, t, shift=offset).item(), 1)
        self.assertTrue(common_flips(s, t).item())

    def test_edges(self):
        # A start exactly at the left edge stays. At the right edge it leaves.
        for s, expected in [(1000, False), (59000, True), (61000, False), (-1000, True)]:
            self.assertEqual(common_flips(np.array([s]), np.array([0])).item(), expected)

    def test_native_audit_grid(self):
        # Audit tag differs from sensor. The first start rounds to the next minute
        # on the 2019 clock. In this separate check it belongs to minute one.
        events = pd.DataFrame({
            "Deploy": ["a", "a", "a", "a", "b"], "label": ["BUZZ"] * 5,
            "GMTtime": [59.9997, 60., 85., 90., 60.], "FC": [1, 1, 1, 0, 1],
            "prev": ["DW", "BUZZ", "BUZZ", "DW", "DW"],
            "sfromFC": [0., .1, 15., .1, 0.],
        })
        native = pd.DataFrame({
            "datetime": [0., 60.], "Deploy": ["b", "b"], "aud_deploy": ["a", "a"],
            "nBUZZ": [1, 1], "nBUZZ2": [1, 2],
        })
        output = io.StringIO()
        with redirect_stdout(output):
            across_years(events, native)
        self.assertEqual(output.getvalue().splitlines()[1:],
                         ["FC 1 0", "FC without repeats 1 1", "FC without repeats <15 s 0 1"])


if __name__ == "__main__":
    unittest.main()
