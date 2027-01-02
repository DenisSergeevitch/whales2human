"""Tests for placement order, direct replay and paired attribution."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crossing as c


class PlacementStages(unittest.TestCase):
    def test_arms_pair_draws_without_repeating_ff(self):
        np.testing.assert_array_equal(c.listed("FF"), [1])
        for offset, rule in enumerate(("FG", "GF", "GG")):
            np.testing.assert_array_equal(c.listed(rule), 3 + 2*offset + 6*np.arange(16))

    def test_project_uses_first_fit_and_second_windows(self):
        def parts(weight, window):
            return ([np.array([[weight]])], [np.array([[window]])])

        f = [parts(2, 3), parts(5, 7)]
        g = [parts(11, 13), parts(17, 19)]
        np.testing.assert_array_equal(c.project(f, g).ravel(), [26, 95])
        np.testing.assert_array_equal(c.project(g, f).ravel(), [33, 119])

    def test_raw_join_reproduces_frozen_template(self):
        rate = 10
        times = c.base.schedule(0, 0)
        train, test, _ = c.readout.indices(*times, rate)
        inputs = rate, *times, train[0], test[:, :, :2]
        noise = next(c.readout.records(0, rate))
        records = []
        for i, (signal, _) in enumerate(c.placements(times, rate, 0, 0)):
            if i in (0, 2):
                raw = noise.copy()
                raw[:, 0] += signal
                records.append(raw)
            if i == 2:
                break
        f, g = ([c.parts(d, *inputs) for d in c.readout.operators(raw)] for raw in records)
        fg = c.project(f, g)
        c.verify_join(*records, inputs, fg)
        with self.assertRaises(AssertionError):
            c.verify_join(*records, inputs, c.project(g, f))

    def test_decision_change_inside_numeric_tolerance_is_rejected(self):
        raw = np.zeros((8, 3))
        with patch.object(c.stages, "grid", return_value=np.array([1e-14, 0.])):
            with self.assertRaises(AssertionError):
                c.verify_join(raw, raw, (10,), np.array([[0., 1e-14]]*2))

    def test_additive_gain_and_interaction(self):
        effects = c.contrasts(FF=13, FG=10, GF=12, GG=9)
        self.assertEqual((effects["V"], effects["T"], effects["GF-FG"]), (3, 1, 2))
        self.assertEqual((effects["J"], effects["FF-GG"]), (0, 4))
        match = c.contrasts(FF=12, FG=9, GF=9, GG=12)
        self.assertEqual((match["V"], match["T"], match["J"]), (0, 0, 6))

    def test_relative_advantage_can_hide_two_losses(self):
        effects = c.contrasts(FF=6, FG=7, GF=9, GG=10)
        self.assertEqual((effects["T"], effects["V"], effects["GF-FG"]), (-3, -1, 2))

    def test_one_gain_has_one_of_sixteen_draws_and_four_methods(self):
        votes = np.zeros((32, 4, 99, 3, 3, 48, 2))
        votes[..., 0] = 1
        votes[:, 2, 5, 0, 0, 0, 1] = 1  # one GF win in LN, first draw
        with redirect_stdout(StringIO()) as out:
            c.compare(votes)
        self.assertIn("A GF-FG 0.01628 0.01628 0.01628 positive", out.getvalue())
        self.assertIn("positive zero negative 32 0 0", out.getvalue())

    def test_bad_mixed_control_blocks_attribution(self):
        votes = np.zeros((32, 4, 99, 3, 3, 10, 2))
        votes[..., 0] = 1
        votes[:, 2, 5, 0, 0, 0, 1] = 1
        votes[:, 3, 4::6, 2, 1] = 1  # unrelated FG only
        with redirect_stdout(StringIO()) as out:
            c.compare(votes)
        rows = [s for s in out.getvalue().splitlines() if s.startswith("A ")]
        self.assertEqual(len(rows), 9)
        self.assertTrue(all(s.endswith("inconclusive") for s in rows))

    def test_interval_must_exclude_zero(self):
        self.assertEqual(c.direction([1, 0, 2], True), "unresolved")
        self.assertEqual(c.direction([-1, -2, 0], True), "unresolved")
        self.assertEqual(c.direction([-1, -2, -.5], True), "negative")


if __name__ == "__main__":
    unittest.main()
