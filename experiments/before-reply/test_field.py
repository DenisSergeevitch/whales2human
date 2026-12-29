"""Synthetic challenges for the optional waveform stack, with no field data."""

import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy.fft import rfft
import signals
from paths import anchors
from witness import location, unit
from sectors import degdot


class Field(unittest.TestCase):
    def test_remove_future_and_all_flags(self):
        # Twelve direct rays from the same bearing, each with a surface image.
        elev = math.degrees(math.atan2(400, 2500))
        mirror = math.degrees(math.atan2(2 * 868 - 400, 2500))
        lag = (math.hypot(2500, 1336) - math.hypot(2500, 400)) / 1500
        g = unit(10, elev)
        series = []
        for i in range(12):
            t = 40 + 0.8 * i
            series.extend([[t, *g, 10, elev, 0], [t + lag, *unit(10, mirror), 10, mirror, 1]])
        x = np.array(series)
        kept = anchors(x, 60, g, 868)
        self.assertEqual(len(kept), 6)
        x[:, 6] = 1 - x[:, 6]
        copies = x.copy()
        copies[:, 0] += 20
        self.assertEqual(kept, anchors(np.vstack((x, copies)), 60, g, 868))
        self.assertFalse(anchors(x, 60, -g, 868))
        self.assertFalse(anchors(x[::2], 60, g, 868))

    def test_array_signs(self):
        positions = np.zeros((4, 3))
        positions[[1, 3, 0]] = np.diag([0.488, 0.49, 0.499])
        p, q = signals.PAIRS.T
        M = (positions[q] - positions[p]) * 16000 / 1500
        rng = np.random.default_rng(4097)
        vectors = rng.normal(size=(64, 3))
        vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
        clocks = -vectors @ positions.T * 16000 / 1500
        t = np.arange(96)[None, :, None] - 48 - clocks[:, None, :]
        y = np.cos(1.8 * t) * np.exp(-t * t / 9)
        v, ok = signals.fit(y, M)
        self.assertTrue(ok.all())
        self.assertLess(max(degdot(x, z) for x, z in zip(v, vectors)), 1)
        _, empty = signals.fit(np.zeros_like(y[:1]), M)
        self.assertFalse(empty.any())

    def test_steered_and_pooled_level_contract(self):
        # Both peak finders supply a time and a level, even for a loud pulse.
        rng = np.random.default_rng(102)
        audio = 0.0001 * rng.normal(size=(7 * signals.FS, 4))
        audio[3 * signals.FS] = 0.3
        clip = rfft(audio, axis=0), 2 * signals.FS
        for found in [signals.steered(clip, [0, 0, 1], np.zeros(3)), signals.pooled(clip)]:
            self.assertTrue(any(abs(k - signals.FS) < 12 and db > 15 for k, db in found))

    def test_nonempty_and_contradictory_caps(self):
        H = 868
        alpha = math.degrees(math.atan2(400, 2500))
        beta = math.degrees(math.atan2(2 * H - 400, 2500))
        lag = (math.hypot(2500, 1336) - math.hypot(2500, 400)) / 1500
        angles = [(179, alpha)] * 3 + [(-179, alpha)] * 3 + [(180, beta)] * 3
        self.assertIsNotNone(location(angles, lag, H))
        angles[0] = (0, alpha)
        self.assertIsNone(location(angles, lag, H))


if __name__ == "__main__":
    unittest.main()
