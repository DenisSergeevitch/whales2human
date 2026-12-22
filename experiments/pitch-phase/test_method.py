"""T-408. Deterministic checks with no whale data."""
from pathlib import Path
from runpy import run_path
import unittest

import numpy as np

HERE = Path(__file__).resolve().parent
phase = run_path(str(HERE / "phase.py"))
score = run_path(str(HERE / "score.py"))
NS = phase["NS"]


class Method(unittest.TestCase):
    def test_motion(self):
        for fs in (10, 12.5):
            for t in (24., 24.0123):
                u = np.arange(round(35 * fs)) / fs - t
                for f in (.15, .18, .25, .34, .40):
                    for turn in (0, 1.4, -2.6):
                        angle = 2 * np.pi * f * u
                        y = .4 * u + 3 * np.cos(angle - turn)
                        k = round(t * NS)
                        track = phase["Track"](y, .5 * u, fs, [k - 30 * NS, k, k + 1])
                        status, x = track.history(k)
                        self.assertEqual(status, "eligible")
                        self.assertEqual(x[2], f)
                        np.testing.assert_allclose(x[:2], [np.cos(turn), np.sin(turn)], atol=1e-10)
                        np.testing.assert_allclose(x[8:], [np.log(2), 30])
                        np.testing.assert_allclose(track.target(k, f), x[:2], atol=1e-10)
                        # Change the future completely, including any sample exactly at t.
                        y[u >= 0] = 2 * np.sin(angle[u >= 0])
                        np.testing.assert_array_equal(track.history(k)[1], x)
                        np.testing.assert_allclose(track.target(k, f), [0, 1], atol=1e-10)
                        y[u >= 0] *= .125
                        np.testing.assert_allclose(track.target(k, f), [0, .25], atol=1e-10)
                        y[u >= 0] = np.nan
                        self.assertIsNone(track.target(k, f))
                        np.testing.assert_array_equal(track.history(k)[1], x)

    def test_boundaries(self):
        t = 20 * NS
        track = phase["Track"](np.zeros(300), np.zeros(300), 10, [])
        self.assertEqual(track.history(t)[0], "rhythm")
        self.assertEqual(track.history(12 * NS - 1)[0], "coverage")
        track.pitch[245] = np.nan  # first tick outside [20.5,24.5)
        self.assertIsNotNone(track.target(t, .25))
        track.pitch[244] = np.nan
        self.assertIsNone(track.target(t, .25))
        self.assertTrue(phase["spaced"]([t], t + 8 * NS))
        self.assertFalse(phase["spaced"]([t], t - 8 * NS + 1))
        x = np.array([1., 0, .2, 0, .8, 2, 10, .2, 0, 30])
        z = np.array([.5, np.sqrt(.75), .25, np.log(3), .8, 2, 50, .95, 0, 30])
        self.assertAlmostEqual(phase["distance"](x, z), 5)
        z[6] += .001
        self.assertIsNone(phase["distance"](x, z))

    def test_date_weights_and_null(self):
        pairs = []
        for date in range(7):
            # Differing pair counts. Both members have the same continuous motion.
            for j in range(date + 1):
                y = np.tile([np.cos(j), np.sin(j)], (2, 1))
                x = np.pad(y, ((0, 0), (0, 8)))
                pairs.append(phase["Pair"](str(date), j, "rec", 25, x, y, None, set()))
        result, null = score["evaluate"](pairs, swaps=True)
        np.testing.assert_allclose(null, np.zeros(128), atol=1e-12)
        for r in result:
            np.testing.assert_allclose(r.d, 0, atol=1e-12)
        for p in pairs:
            p.y[:] = [[.5, 0], [-.5, 0]]
        result, null = score["evaluate"](pairs, swaps=True)
        self.assertEqual(sum(null >= .25 - 1e-12), 2)
        for r in result:
            np.testing.assert_allclose(r.gain, [.25, .25, -.75])
        # A tiny date gets as much weight as a large one.
        pairs[0].y[:] *= -1
        _, contrasts = score["fit"](pairs)
        np.testing.assert_allclose(np.mean(list(contrasts.values()), axis=0), [5 / 7, 0])


if __name__ == "__main__":
    unittest.main()
