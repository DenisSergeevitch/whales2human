"""Offline checks for rhythm links, strictly earlier pressure and lag estimates."""

import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from statistics import mean

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run

S = run.S
MS = S//1000


class LinkTests(unittest.TestCase):
    def test_full_list_phase_and_split(self):
        a = np.arange(39)*S
        n, idx, gaps = run.groups(a, S, 38*S, 13)
        self.assertEqual((n, idx.tolist()), (1, [13]))
        self.assertEqual(gaps.tolist(), [[S]*12])
        self.assertEqual(run.groups(a[:38], S, 38*S, 13)[1].tolist(), [13])
        a[15] = a[14]
        self.assertFalse(run.groups(a, S, 38*S, 13)[1].size)

    def test_inclusive_tolerance_and_decoy(self):
        def group(delta):
            t = np.cumsum([0]+[300*MS+delta, 2*S]*6)
            return run.groups(t, 0, 20*S, 1)
        a, b = group(0), group(5*MS)
        self.assertEqual(run.match(a, b, 5*MS), ([(0, 0)], 1, 1))
        self.assertFalse(run.match(a, b, 5*MS-1)[0])
        self.assertFalse(run.match(a, b, 5*MS, reverse=True)[0])

    def test_ambiguous_matches_and_shared_indices(self):
        g = np.array([[S]*12, [2*S]*12])
        a = (2, np.array([0, 13]), g)
        b = (2, np.array([0, 12]), g)
        c = (2, np.array([0, 13]), np.repeat(g[:1], 2, 0))
        self.assertEqual(run.match(a, b, MS), ([], 2, 2))
        self.assertEqual(run.match(a, c, MS), ([], 1, 0))
        self.assertEqual(run.match(c, a, MS), ([], 2, 0))


class PressureTests(unittest.TestCase):
    def test_interpolation_in_both_directions(self):
        a = [(0, 20), (60*S, 80), (120*S, 140)]
        b = [(25*S, 15), (85*S, 45), (145*S, 900)]
        self.assertEqual(run.checked_gap([a, b], 70*S), 30)
        self.assertEqual(run.checked_gap([a, b], 100*S), 47.5)
        self.assertEqual(run.checked_gap([a, b], 145*S), 60)

    def test_cutoff_strict_and_max_age_inclusive(self):
        rows = [[(0, z), (60*S, 100)] for z in (10, 16)]
        self.assertEqual(run.checked_gap(rows, 60*S), 6)
        self.assertEqual(run.checked_gap(rows, 60*S+1), 0)
        self.assertIsNone(run.gap_at(rows, 120*S+1))

    def test_no_bracket_or_gap(self):
        for a in ([], [(120*S, 3)], [(0, 1), (120*S, 3)]):
            self.assertIsNone(run.gap_at([a, [(90*S, 5)]], 121*S))

    def test_fit_clips_without_excluding(self):
        train = [run.Case(1, 0, 0, 6, 0), run.Case(2, 0, 0, 3, 4)]
        lengths, clips = run.fit(train, [5, 5])
        self.assertEqual(lengths, [5, 2, 4])
        self.assertEqual(clips, [0, 1, 0])

    def test_known_path_and_equal_hours(self):
        train = [run.Case(1, 0, -0.5, 300, 0)]
        test = [run.Case(2, 0, 0.4, 0, 0)]*8 + [run.Case(3, 0, -0.5, 300, 0)]
        with redirect_stdout(io.StringIO()):
            fixed, old = run.compare(train, test, speed=1000)
        self.assertAlmostEqual(fixed, 50)
        self.assertAlmostEqual(old, 50)
        self.assertEqual(run.by_hour(test, list(range(9)), mean), [3.5, 8])

    def test_support(self):
        cases = [run.Case(i % 3, 0, 0, 0, 0) for i in range(10)]
        self.assertTrue(run.supported(cases, 1, 3))
        self.assertFalse(run.supported(cases, 2, 3))
        self.assertFalse(run.supported(cases, 0, 4))
        self.assertFalse(run.supported(cases[:9], 0, 3))


if __name__ == "__main__":
    unittest.main()
