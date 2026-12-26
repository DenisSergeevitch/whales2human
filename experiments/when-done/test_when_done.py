"""Small counterexamples and clock contracts, with no recordings or Git access."""

from __future__ import annotations
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit
import challenge
import endpoint
import filter_check
import envelope
import replay
import stream
import summary
import tick_check
import transfer

ROOT = Path(__file__).resolve().parent
U = endpoint.U


class EndpointTests(unittest.TestCase):
    def test_gap_at_cutoff(self):
        # One row ends at click 3 and the other continues after 0.2 s.
        z = U // 5
        m = endpoint.Estimate([[z, z], [z, z, z]])
        self.assertAlmostEqual(m.p(3, z - 1), (1 + 2 / 7) / 3)
        self.assertEqual(m.p(3, z), 1)
        self.assertLess(m.p(3, z - 1), m.p(3, z))

    def test_cap_and_no_past_at_rank(self):
        q = endpoint.Estimate([[U] * 10])
        self.assertEqual(q.p(9, 0), q.p(25, 0))
        self.assertAlmostEqual(q.p(9, 0), (1 + 1 / 11) / 4)
        empty = endpoint.Estimate([[U] * 2])
        self.assertEqual(empty.p(9, 0), empty.p(9, 0, False))

    def test_fifth_rival(self):
        m = challenge.FiveOnly([[U] * 4, [U] * 5])
        self.assertEqual(m.p(3, 0), m.p(6, 0))
        self.assertAlmostEqual(m.p(5, 0), (1 + 2 / 11) / 3)

    def test_age_floor_is_not_fixed_wait(self):
        # Two final clicks and two nonfinal exposures of 0.1, 0.3 seconds.
        floor = endpoint.floor_loss(2, np.array([100.0, 300.0]))
        self.assertAlmostEqual(floor, 100 * 2 / 4 + 200 / 3)
        self.assertLess(floor, 250 + 50 / 2)
        self.assertEqual(endpoint.floor_loss(2, np.array([])), 0)

    def test_hidden_suffix(self):
        v = (0, U // 2, U, 2 * U)
        self.assertEqual(transfer.visible([v], U), ((0, 2, U // 2),))
        self.assertEqual(
            transfer.visible([v], U), transfer.visible([v[:2], (U, U + 1)], U)
        )
        self.assertEqual(transfer.visible([v], U + 1), ((0, 3, U),))

    def test_mutually_exclusive_latest(self):
        class Half:
            @staticmethod
            def p(*_):
                return 0.5

        view = ((1, 2, U), (2, 3, 3 * U))
        x = transfer.features(view, [], 0, 3 * U + 1, Half(), "count")
        self.assertEqual(x[:4], (0.5, 0.25, 0, 0))
        self.assertEqual(x[7], 0.75)

    def test_merged_stream_boundary(self):
        self.assertEqual(
            stream.group([0, 0, 3 * U // 4, 3 * U // 2 + 1]),
            [[0, 3 * U // 4], [3 * U // 2 + 1]],
        )

    def test_tick_eligibility_and_visibility(self):
        s = tick_check.S
        t = 3 * s
        cut = t - s // 50
        day = tick_check.MAY[0]

        def one(third, start):
            a = [t - 4 * s // 5, t - s // 2, third]
            rows = [
                (1, [0, s // 5], True),
                (0, a, True),
                (1, [start, start + s // 5], True),
            ]
            _, outcome, models = tick_check.design(
                [(day, "toy", 15, 15, rows)], [("2015-03-02", [0, s // 5])]
            )
            return int(outcome[0]), models["standard"]

        y, right = one(cut, t)
        z, later = one(cut + 1, t + s // 5)
        self.assertEqual((y, z), (1, 0))
        np.testing.assert_array_equal(right["old"][0, -2:], [0, 1])
        for name in right:
            np.testing.assert_array_equal(right[name], later[name])
        _, left = one(cut - 1, t)
        np.testing.assert_array_equal(left["old"][0, -2:], [1, 0])

    def test_tie_and_overlapping_wearer(self):
        r = audit.Row
        first = r("a", "B", (0, U))
        at = r("b", "B", (31 * U, 32 * U))
        self.assertEqual(audit.waits([first, at]), [(U, 30 * U, True)])
        self.assertEqual(audit.waits([first, r("b", "B", (31 * U + 1, 32 * U))]), [])
        self.assertEqual(audit.waits([first, r("b", "B", (U, 2 * U))]), [])

    def test_paired_denominator(self):
        # Splitting pairs into separate numerator and denominator optima
        # would give 6 instead of the attainable 2.
        n, d = envelope.ratio_bound(1, 1, [[(11, 5), (1, 1), (0, 0)]])
        self.assertEqual(n, 2 * d)

    def test_ninth_click_is_an_age_only_control(self):
        training = [(U // 10,) * 9, (U // 4,) * 8, (U // 5,) * 10]
        z = endpoint.Integral(endpoint.Estimate(training))
        sample = [("day", row, 0) for row in training]
        at_nine = endpoint.evaluate(sample, z, 9, U)
        self.assertEqual(at_nine["prefixes"], 6)
        self.assertGreaterEqual(at_nine["count"] + 1e-9, at_nine["oracle"])

    def test_w01_uses_eight_gaps(self):
        g = (U // 20,) * 8
        self.assertTrue(filter_check.w01_entry(g))
        self.assertFalse(filter_check.w01_entry(g[:-1]))
        self.assertFalse(filter_check.w01_entry((U // 100,) + g[1:]))
        self.assertTrue(filter_check.w01_entry(g + (U,)))

    def test_overlap_denominators(self):
        d = json.loads((ROOT / "filters.json").read_text())
        self.assertEqual(d["birth"]["rows"] - d["birth_without_shared"]["rows"], 6)
        self.assertEqual(d["rapid_from_nine"]["rows"], 90)
        self.assertLessEqual(d["rapid_from_nine"]["reduction"], 0)
        self.assertEqual(d["Caribbean_3_10"]["rows"], 6086)
        self.assertEqual(d["Caribbean_3_10_without_tiny"]["rows"], 6083)
        self.assertEqual(d["Med_with_repeats"]["rows"] - d["Med"]["rows"], 30)

    def test_invalid_receipt(self):
        expected = json.loads((ROOT / "expected.json").read_text())
        summary.check_tables(expected)
        changed = copy.deepcopy(expected)
        changed["standard"][1]["gains"]["old"]["brier"] *= -1
        with self.assertRaises(AssertionError):
            summary.check_tables(changed)
        with self.assertRaises(ValueError):
            summary.compare(changed, expected)
        del changed["missing"]
        with self.assertRaises(ValueError):
            summary.compare(changed, expected)

    def test_output_location(self):
        with tempfile.TemporaryDirectory() as tmp:
            top = Path(tmp).resolve()
            root = top / "checkout" / "experiments" / "when-done"
            store = top / "store"
            data = top / "inputs"
            for d in (root, store, data):
                d.mkdir(parents=True)
            alias = top / "alias"
            alias.symlink_to(data, target_is_directory=True)
            for path in (
                data / "out",
                store / "out",
                top / "checkout" / "out",
                alias / "out",
            ):
                with self.assertRaises(ValueError):
                    replay.check_output_path(path.resolve(), store, data, root)
            replay.check_output_path(top / "output", store, data, root)
            self.assertFalse((top / "output").exists())


if __name__ == "__main__":
    unittest.main()
