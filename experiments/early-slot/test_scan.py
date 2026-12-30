"""Synthetic checks. No S04 files needed."""
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scan as s


class Tests(unittest.TestCase):
    def test_sheet(self):
        book = Mock(nrows=3)
        a = [99, 1, "", "", 0.0000000005, "", 0.0000000015, 1]
        book.row_values.side_effect = [a, a]
        self.assertEqual(s.rows(book, "example")[0][2], (1, [0, 2, 10**9]))
        for bad in ([1, "", "", "", 1], [1, 0, "", ""], [2, 0, "", "", 3, 3]):
            book.row_values.side_effect = [a, bad]
            self.assertFalse(s.rows(book, "example")[0])

    def test_disputed(self):
        book = Mock(nrows=2)
        book.row_values.side_effect = AssertionError
        for name in ("sw140b_Coda_27", "sw143a_Coda_8"):
            self.assertEqual(s.rows(book, name), ({}, "disputed"))

    def test_eligibility(self):
        self.assertTrue(s.short(1, 11, 15))
        self.assertTrue(s.short(1, 11, 17))
        self.assertFalse(s.short(1, 11, 14))
        self.assertFalse(s.short(1, 11, 18))

    def test_search(self):
        pair = (799990000, 1000000000)
        self.assertEqual(s.slot(*pair), (64680, 67321))
        self.assertEqual(s.slot(*pair, pilot=True), (64681, 67320))
        self.assertEqual(s.slot(800000000, 1000000000), (64680, 67320))
        self.assertEqual([s.sample(t) for t in (25000, 75000)], [2, 4])
        x = np.zeros(2000)
        x[480], x[720] = -2, 2
        self.assertEqual(s.peak(x, 10000000), 480)
        x[480] = 1
        self.assertEqual(s.peak(x, 10000000), 720)
        self.assertRaises(ValueError, s.peak, x, 0)

    def test_padding(self):
        x = np.zeros(2500)
        x[0] = 0.999
        x[-1] = -0.999
        self.assertTrue(s.measure(x, x, 1230, 1269).flagged)
        self.assertFalse(s.measure(x, x, 1231, 1269).flagged)
        self.assertTrue(s.measure(x, x, 1231, 1270).flagged)
        for low, high in [(1229, 1269), (1231, 1271), (1250, 1249)]:
            self.assertRaises(ValueError, s.measure, x, x, low, high)

    def test_grid(self):
        x = np.zeros(4000)
        x[1970] = 3
        r = np.full_like(x, 4.)
        r[2040] = 5
        span = s.measure(x, r, 2000, 2011)
        self.assertEqual(span.constant, 11)
        np.testing.assert_allclose(span.level, [3, np.sqrt(59 / 60)])
        rng = np.random.default_rng(728)
        x, r = rng.normal(size=(2, 4000))
        spans = [slice(i - 30, i + 30) for i in range(1500, 2601)]
        direct = [max(np.linalg.norm(x[k]) for k in spans),
                  max(np.linalg.norm(r[k] - r[k].mean()) for k in spans)]
        np.testing.assert_allclose(s.measure(x, r, 1500, 2600).level, direct, rtol=1e-13)

    def test_control(self):
        series = {2: (1, [100000000, 200000000, 250000000])}
        series[3] = (0, series[2][1])
        series[4] = (1, [100000000, 200000000, 270000000])
        series[5] = (1, [100000000, 200000000])
        x, r = np.zeros((2, 20000))
        x[[6000, 12000, 15000]] = [0.6, 0.2, 0.1]
        r[[6000, 12000, 15000, 15050]] = [0.2, 0.8, 0.05, 1.]
        control, = s.collect("example", series, r, x, {}, Counter())
        self.assertTrue(control.flagged)
        np.testing.assert_allclose(control.ratio, [0.5, 0.25])
        r[6000] = 0
        counts = Counter()
        series[6] = (1, [0, 200000000, 300000000])
        with patch("builtins.print"):
            self.assertFalse(s.collect("example", series, r, x, {}, counts))
        self.assertEqual(counts["unmeasurable"], 2)

    def test_panel(self):
        names = ["sw140b_Coda_13", "sw140b_Coda_25", "sw143a_Coda_1"]
        t = [100000000, 200000000, 250000000]
        sheets = {names[0]: {18: (1, t), **{i: (1, t) for i in range(20, 61)}},
                  names[1]: {62: (1, t), 63: (1, t)}, names[2]: {2: (1, t)}}
        signal = np.zeros(20000)
        signal[[6000, 12000, 15000]] = 0.5
        weak = signal.copy()
        weak[15000] = 0.125
        weak[15500] = 1
        sos = s.butter(4, (2000, 25000), btype="bandpass", fs=60000, output="sos")

        def fake_target(name, times, filtered, raw, ref, flags):
            np.testing.assert_allclose(filtered, s.sosfiltfilt(sos, raw))
            return np.array([0.125, 0.1] if name == names[0] else [0.1, 0.125])

        def replay():
            out = StringIO()
            with (patch.object(s, "verify", return_value=names),
                  patch.object(s.xlrd, "open_workbook"),
                  patch.object(s, "rows", side_effect=lambda book, name: (sheets[name], None)),
                  patch.object(s.sf, "read", side_effect=[(x, 60000) for x in (signal, weak, signal)]),
                  patch.object(s, "target", side_effect=fake_target),
                  redirect_stdout(out)):
                s.main(Path("."))
            return out.getvalue()

        log = replay()
        self.assertIn("Primary n=43 half=42,42 min=0.25,0.25 score=2 separate=True", log)
        self.assertIn("unflagged n=42 half=42,42 min=1,1 score=8 separate=True", log)
        self.assertIn("available 23 May n=1", log)
        self.assertIn("available sw140b_Coda_25 n=1 half=0,0 min=0.25,0.25 score=2 "
                      "separate=True omit n=42 half=42,42", log)
        sheets[names[2]][3] = (1, [0, 200000000, 300000000])
        self.assertRaisesRegex(ValueError, "Incomplete measurement", replay)

    def test_third_search(self):
        times = [800000000, 1000000000, 1124483333]
        self.assertEqual(s.sample(times[2]) - 120, s.slot(*times[:2])[1] + 29)
        self.assertRaisesRegex(ValueError, "too close", s.target, "sw140b_Coda_13",
                               times, None, None, None, None)

    def test_cancellation(self):
        x = np.array([5., 0.])
        r = np.array([-3.2, 2.4])
        self.assertAlmostEqual(s.bound(np.linalg.norm(x + r) / 10), float(x @ r) / 20)
        self.assertEqual(s.bound(0), -1)
        self.assertIsNone(s.bound(0.5))
        self.assertIsNone(s.bound(0.6))
        self.assertRaises(ValueError, s.bound, -0.1)

    def test_abstain(self):
        level = np.array([0.003140887, 0.004])
        for flag, constant in [(True, 0), (False, 1)]:
            with patch.object(s, "measure", side_effect=[s.Span(level, flag, constant),
                                                        s.Span(level, False, 0)]), \
                    patch.object(s, "bound", side_effect=AssertionError), patch("builtins.print"):
                s.target("sw140b_Coda_13", [100000000, 200000000, 400000000],
                         None, None, np.ones(2), [False, False])

    def test_decision(self):
        maxima = np.array([0.5, 0.25])
        a = s.Control("sw140b_a", np.array([0.8, 0.5]), False)
        b = s.Control("sw143a_b", np.array([0.6, 0.25]), False)
        self.assertIn("unavailable", s.summary([], maxima))
        for group in ([], [a], [b]):
            self.assertIn("inconclusive", s.primary(group, maxima))
        self.assertIn("score=1 separate=False", s.primary([a, b], maxima))
        b.ratio[1] = 0.6
        self.assertIn("score=1.2 separate=True", s.primary([a, b], maxima))
        self.assertIn("half=2,2", s.primary([a, b], maxima))
        self.assertEqual(s.quotient(1, 0), np.inf)
        self.assertEqual(s.quotient(0, 0), 0)


if __name__ == "__main__":
    unittest.main()
