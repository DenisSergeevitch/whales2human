from pathlib import Path
import sys
import unittest
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from front import local_maxima, long_peaks
from transfer import Search


class FrontControls(unittest.TestCase):
    def test_tie_and_edges(self):
        x = np.array([0.15, 0.15, 0.10, 0.161, 0.161, 0.10, 0.149, 0.10, 0.22])
        self.assertEqual([0, 3, 8], local_maxima(x).tolist())

    def test_reflected_late(self):
        rng = np.random.default_rng(48046)
        x, y, z = rng.normal(size=(3, 100000))
        waves = [
            np.roll(x, 5000 + j) + 2 * np.roll(x, 7200 - j) + 0.2 * np.roll(y, 1000 * j)
            for j in range(4)
        ]
        self.assertEqual(long_peaks(x, waves)[:2], (7200, 5000))
        test = Search(waves, 65000)
        self.assertEqual(test(x), (7200, 5000))
        self.assertEqual(test(z), (None, None))

    def test_top_only(self):
        rng = np.random.default_rng(1469)
        x = rng.normal(size=100000)
        waves = [np.roll(x, 3300), np.roll(x, 3330), np.roll(x, 3380), np.roll(x, 3500)]
        self.assertEqual(long_peaks(x, waves)[:2], (3300, None))


if __name__ == "__main__":
    unittest.main()
