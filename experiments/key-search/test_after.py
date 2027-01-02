import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import after as a


class Shared(unittest.TestCase):
    def setUp(self):
        self.gen = np.random.default_rng(80)

    def buoy(self, sound, delay):
        out = []
        for i in range(4):
            y = self.gen.normal(size=a.s.RATE)
            if sound is not None:
                y[delay + 10 * i :] += sound[: a.s.RATE - delay - 10 * i]
            out.append(y)
        return out

    def test_common_sound_found_only_when_aligned(self):
        sound = self.gen.normal(size=a.s.RATE)
        x, y = self.buoy(sound, 1500), self.buoy(sound, 4100)
        score, lag = a.pair(x, y, 1500, 4000, 0)
        self.assertGreater(score, 0.4)
        self.assertLess(abs(lag - 100), 41)
        self.assertLess(a.pair(x, y, 1500, 4000, a.s.SHAM)[0], 0.15)

    def test_independent_noise_is_not_a_common_sound(self):
        x, y = self.buoy(None, 0), self.buoy(None, 0)
        self.assertLess(a.pair(x, y, 1500, 4000, 0)[0], 0.15)

    def test_normalized_matches_direct_products(self):
        v = self.gen.normal(size=(2, a.N))
        y = self.gen.normal(size=a.N + 300)
        got = a.normalized(v, y)
        for lag in (0, 137, 300):
            z = y[lag : lag + a.N]
            want = abs(v @ z) / np.linalg.norm(v, axis=1) / np.linalg.norm(z)
            np.testing.assert_allclose(got[:, lag], want, atol=1e-10)


if __name__ == "__main__":
    unittest.main()
