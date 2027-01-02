"""Artificial positive and negative controls for the local pulse screen."""

import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from acoustic import features, assess
from export_sides import rounded


class LocalSignals(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(814)
        self.noise = self.rng.normal(0, 0.01, (4, 8000))
        t = np.arange(-45, 46) / 100000
        self.pulse = np.sin(2 * np.pi * 7000 * t) * np.exp(-((t / 0.00011) ** 2))

    def signal(self, products):
        x = self.noise.copy()
        for idx, offset in products:
            x[idx, 3955 + offset : 4046 + offset] += self.pulse
        return x

    def test_held_channels_only(self):
        x = self.signal([(1, 0), (2, 31)])
        x[0] = 0
        self.assertEqual(
            assess(*features(x)), {"sides": True, "all": False, "strict": True, "top": False}
        )
        x[2] = np.nan
        self.assertFalse(assess(*features(x))["sides"])

    def test_top_alone(self):
        x = self.signal([(0, 0), (1, -22)])
        f = assess(*features(x))
        self.assertTrue(f["top"])
        self.assertFalse(f["sides"])

    def test_all(self):
        x = self.signal([(i, 12 * i) for i in range(4)])
        self.assertTrue(all(assess(*features(x)).values()))

    def test_gap(self):
        for x in (self.noise, np.ones((4, 8000)), self.signal([(1, 950), (2, 935)])):
            self.assertFalse(any(assess(*features(x)).values()))

    def test_rounding_cannot_promote_a_measurement(self):
        for value, cut in [(0.5499999, 0.55), (2.9999999, 3), (10**0.65 - 1e-7, 10**0.65)]:
            with self.assertRaises(ValueError):
                rounded([value], [cut])
        self.assertEqual(rounded([0.55, -0.6], [0.55]), ("0.55000", "-0.60000"))

    def test_boundaries(self):
        self.assertFalse(assess([0, 3, 3, 0], [0.55 - 1e-9, 0, 0, 0, 0, 0])["sides"])
        self.assertTrue(assess([0, 3, 3, 0], [0.55, 0, 0, 0, 0, 0])["sides"])
        self.assertFalse(assess([0, 3 - 1e-9, 3, 0], [0.55, 0, 0, 0, 0, 0])["sides"])


if __name__ == "__main__":
    unittest.main()
