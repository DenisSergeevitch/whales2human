from pathlib import Path
import sys
import unittest
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from angle import GRID, mag2, measured_chord, delays, usable, disagrees, incompatible


class DirectionTests(unittest.TestCase):
    def test_rotation(self):
        # Three edges of a regular tetrahedron from the fourth vertex.
        g = np.array([[0, 1, 1], [1, 0, 1], [1, 1, 0]]) / np.sqrt(2)
        d = np.eye(3)[:2]
        for a in np.linspace(-2, 2, 17):
            rot = np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]])
            p, q = np.rint(385000 / 14691 * (d @ rot @ g.T)).astype(int).tolist()
            chord = measured_chord(p, q, "primary")
            self.assertAlmostEqual(float(mag2(p)), 1, delta=0.11)
            self.assertFalse(disagrees([1, 0, 0], [0, 1, 0], chord))
            self.assertTrue(disagrees([1, 0, 0], [5, 0, 0], chord))
            self.assertTrue(disagrees([1, 0, 0], [-1, 0, 0], chord))

    def test_displaced_peak(self):
        wave = np.zeros((4, 8000))
        for j, k in enumerate([0, 0, 19, 19]):
            wave[j, 4000 + k] = 1
        v = usable([100] * 4, delays(wave), "primary")
        self.assertEqual(v, (0, 19, 19))
        wave[2] = np.roll(wave[2], 20)
        self.assertIsNone(usable([100] * 4, delays(wave), "primary"))

    def test_unreachable(self):
        rays = [(None, 1, 1)]
        a = (100, [(0, [(100, 100)])])
        b = (100, [(0, [(-100, -100)])])
        self.assertTrue(incompatible(a, b, rays, 0, (0, GRID)))
        self.assertTrue(incompatible(a, a, rays, 0, (GRID, 2 * GRID)))
        self.assertFalse(incompatible(a, b, rays, 0, (0, 2 * GRID)))
        self.assertFalse(incompatible(a, a, rays, 0, (0, GRID)))
        self.assertIsNone(incompatible(a, None, rays, 0, (0, GRID)))


if __name__ == "__main__":
    unittest.main()
