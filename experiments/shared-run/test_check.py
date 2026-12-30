"""Synthetic checks for a shared run, including the two decision boundaries."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check


class SharedRun(unittest.TestCase):
    def test_extra_original_mark_and_earliest_tie(self):
        boat = check.match.train([0, .5, .61, 1, 1.5])
        tag = check.match.train([0, .5, 1, 1.5])
        ticks = check.match.ticks(tag[0])
        for a, b in ((boat, tag), (tag, boat)):
            i, j, lengths = check.longest(a, b, ticks, ticks, 4)
            np.testing.assert_array_equal(lengths, [2, 2])
            np.testing.assert_array_equal(i, [0, 1])
            np.testing.assert_array_equal(j, i)

    def test_gap_endpoints_and_unmatched_mark(self):
        train = check.match.train([0, .25, 1.75, 2, 2.5, 3])
        ticks = check.match.ticks(train[0])
        mapped = ticks.copy()
        mapped[3] += 7
        mapped[4] += 6
        _, _, lengths = check.longest(train, train, mapped, ticks, 5)
        np.testing.assert_array_equal(lengths, [3, 2])

    def test_clock_coverage_includes_controls(self):
        def bout(end, position="ok"):
            return dict(tag=check.TAG, start_s=0, end_s=end, phase_b="descent", tag_position=position)
        t = np.arange(100, 155)
        self.assertEqual(check.coverage(t, t, [bout(172)]), (True, {"descent": 55}))
        self.assertFalse(check.coverage(t, t + 1, [bout(172)])[0])
        for status in ("unknown", "moved"):
            self.assertFalse(check.coverage(t, t, [bout(172, status)])[0])

    def test_only_prespecified_rivals_decide(self):
        row = np.array([2., 1, 1, 3, 3, 1, 3])
        self.assertTrue(check.passes(row))
        for j in (1, 2, 5):
            tied = row.copy()
            tied[j] = row[0]
            self.assertFalse(check.passes(tied))

    def test_constant_and_rotated_sensor(self):
        t = np.linspace(50, 80, 48)
        diff = np.zeros((1200, 3))
        np.testing.assert_array_equal(check.scores(diff, t), np.zeros(7))
        diff = np.random.default_rng(55).normal(size=diff.shape)
        np.testing.assert_allclose(check.scores(diff, t), check.scores(-diff[:, ::-1], t))

    def test_missing_or_ambiguous_pulses(self):
        n, peak, share = check.pulse_mode([{3.2}, {3.2, 3.3}, set(), {1.99}, {6.01}])
        self.assertEqual(n, 1)
        self.assertAlmostEqual(peak, 3.2)
        self.assertEqual(share, 1)

    def test_pulse_runner_up_at_boundary(self):
        def decide(n, x):
            count, peak, share = check.pulse_mode([{x}] * n)
            return check.candidate(count, share, [(abs(peak - 3.1375), "A"),
                                                  (abs(peak - 3.220), "B")])
        self.assertEqual(decide(20, 3.120), "A")
        self.assertEqual(decide(20, 3.125), "abstain")
        self.assertEqual(decide(19, 3.120), "abstain")


if __name__ == "__main__":
    unittest.main()
