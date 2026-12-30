"""Synthetic checks for the assignment and alignment rules."""
from itertools import product
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import Audit, ordered, positive, proposals, valid
from paired import links, prefix_map, scene


class Tests(unittest.TestCase):
    def test_order_and_distance(self):
        for groups in product(([900], [1799, 1800], [1800], [2699, 2700], []), repeat=3):
            possible = [(x, y, z) for x, y, z in product(*groups) if y-x >= 900 and z-y >= 900]
            self.assertEqual(ordered([np.array(g) for g in groups]), min(possible, default=None))

    def test_competitor(self):
        audit = Audit.__new__(Audit)
        audit.anchor = 0
        audit.scores = {900: .70, 2000: .95, 3000: .80}
        def gates(positions):
            scores = np.isin(positions, [900, 1800, 2000, 3000]) * .70
            return positions > 0, scores, scores
        audit.gates = gates
        hit, possible, _ = audit.assess([.015, .030, .050])
        self.assertFalse(hit)
        self.assertEqual(possible, (900, 1800, 3000))
        self.assertIsNone(audit.assess([.015, .030, .050], .80)[1])

    def test_same_sample(self):
        audit = Audit.__new__(Audit)
        audit.anchor, audit.scores = 0, {}
        audit.gates = lambda p: (p % 2 == 0, (p % 2) * .95, np.ones(len(p)))
        self.assertIsNone(audit.assess([.02, .04, .06])[1])

    def test_coverage_and_tolerance(self):
        audit = Audit.__new__(Audit)
        audit.anchor = 0
        audit.scores = {900: .70, 1800: .70, 36000: .70}
        audit.gates = lambda p: (p > 0, np.ones(len(p)), np.ones(len(p)))
        self.assertTrue(audit.assess([.013, .032, .600])[0])
        self.assertIsNone(audit.assess([.0129, .032, .600])[1])
        self.assertFalse(positive([0, .1, .2, .3, .4, .6, .7, 1.00001]))
        self.assertTrue(positive([0, .1, .2, .3, .4, .6, .7, 1.0]))
        for t in (float("nan"), -1, .1, "0.2"):
            self.assertFalse(valid([.1, t]))

    def test_matching_is_prefix_only_and_mutually_unique(self):
        times = [.4, .5, .6, .7, .8]
        a = prefix_map({2: times + [.9], 3: times + [1.]})
        b = prefix_map({4: times + [None]})
        self.assertEqual(links(a, b, 0), ({}, 2))
        self.assertEqual(links(b, a, 0), ({}, 2))

    def test_coverage_and_empty_references(self):
        import tempfile
        import soundfile as sf

        prefix = [.01, .02, .03, .04, .05]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "trial.flac"
            wave = np.zeros(3000 + 36060 + 1)
            wave[600:3001:600] = .5
            sf.write(path, wave, 60000)
            self.assertIsNotNone(proposals(path, prefix))
            sf.write(path, wave[:-1], 60000)
            self.assertIsNone(proposals(path, prefix))
            sf.write(path, np.zeros_like(wave), 60000)
            with np.errstate(invalid="ignore"):
                self.assertIsNone(proposals(path, prefix))

    def test_partial_pair_coverage(self):
        times = [.1, .2, .3, .4, .5]
        for sides in ((object(), None), (None, object()), (object(), object())):
            with patch("paired.read", return_value=(None, {2: times})), \
                    patch("paired.proposals", side_effect=sides), patch("builtins.print") as output:
                scene(None, 15, 19, 0)
                output.assert_any_call("Rows", 2, 2, "maximum prefix residual", 0,
                                       "both covered", None not in sides)

    def test_nonempty_cohort_stops_pinned_replay(self):
        times = [.1, .2, .3, .4, .5, .6, .7, .8]
        with patch("paired.read", return_value=(None, {2: times})), \
                patch("paired.proposals", return_value=None), patch("builtins.print"):
            with self.assertRaisesRegex(ValueError, "Unexpected eligible row"):
                scene(None, 15, 19, 0)

    def test_lag_bounds(self):
        a = np.arange(5) * 3000 + 2000000
        for lag in (71400, -1096800):
            for onset, gap, expected in [(900, 120, 1), (-900, -120, 1), (901, 0, 0), (0, 121, 0)]:
                b = a + lag + onset + gap * np.arange(5)
                self.assertEqual(len(links({1: a}, {2: b}, lag)[0]), expected)


if __name__ == "__main__":
    unittest.main()
