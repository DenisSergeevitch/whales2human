"""Small synthetic checks. Run with python -I experiments/two-speakers/test_method.py."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import BIN, FS, alignment, bins
from modules import supported
from score import dropout, evaluate, scores, summary


class PlaybackTest(unittest.TestCase):
    def test_module_majority_and_overlapping_failures(self):
        problems = [[], [], [], ["gap"], [], [], ["drift"], ["gap"],
                    [], [], ["gap", "drift"], ["quiet"]]
        self.assertEqual(supported(problems), [1, 0, 0])
        self.assertEqual(supported(problems, ignore_lag=True), [1, 1, 0])

    def test_separate_offsets_and_rejections(self):
        rng = np.random.default_rng(112)
        n = 10 * FS
        a, b, wrong = rng.normal(size=(3, n))
        mix = np.pad(a, (0, 2*FS)) + np.pad(b, (FS, FS))
        x, y, z, decoy = [np.column_stack([v, v]) for v in (a, b, mix, wrong)]
        lags = [FS, 2*FS]
        for solo, lag in zip((x, y), lags):
            match = alignment(solo, z, decoy)
            self.assertEqual(match["start"], lag)
            self.assertFalse(match["failures"])
        self.assertIn("decoy", alignment(x, z, x)["failures"])
        self.assertIn("weak", alignment(decoy, z, x)["failures"])
        self.assertIn("ambiguous", alignment(x, np.vstack([x, x]), decoy)["failures"])
        signals = [x, y, z]
        raw = [(v * 1000).astype(np.int16) for v in signals]
        self.assertEqual(len(bins(raw, signals, lags)[0]), 28)
        self.assertFalse(bins(raw, signals, [FS + 5, 2*FS])[0])
        self.assertFalse(bins(raw, [x, y, np.pad(x, ((0, 2*FS), (0, 0)))], lags)[0])
        raw[2][2*FS, 0] = 32767
        self.assertEqual(len(bins(raw, signals, lags)[0]), 27)

    def test_normalization_and_gaps(self):
        x = np.random.default_rng(32).normal(size=(BIN, 16))
        np.testing.assert_allclose(scores(x), scores(8*x + 2))
        x[:, 4:] = x[:, 4:5]
        self.assertAlmostEqual(scores(x)[0], 0)
        self.assertGreater(scores(x)[2], 0.5)
        np.testing.assert_allclose(scores(np.zeros_like(x)), 0)
        x[:239, 0] = 0
        self.assertFalse(dropout(x))
        x[239, 0] = 0
        self.assertTrue(dropout(x))

    def test_gate_and_equal_pair_weights(self):
        with self.assertRaises(ValueError):
            evaluate(None, {"proceed": False})
        rows = [dict(pair="01", sample=1, wins=[1, 0, 0])] * 5
        rows += [dict(pair="01", sample=2, wins=[0, 0, 0])]
        rows += [dict(pair="02", sample=3, wins=[0, 1, 0])]
        self.assertEqual(summary(rows)["overall"], [0.25, 0.5, 0.0])


if __name__ == "__main__":
    unittest.main()
