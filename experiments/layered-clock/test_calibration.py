"""Artificial transmitter timing controls. No network needed."""

import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from calibration import peak, association, metrics
from check_calibration import lag


class Transmission(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(7819)
        self.x, self.decoy, self.noise = rng.standard_normal((3, 100000))

    def test_signed_and_shift(self):
        pressure = -1.4 * np.roll(self.x, 30019) + self.noise * 0.05 + 0.8

        def alternate(x, y, begin, length, left, right):
            return lag(x, y, begin, length, None if not left else (left + right) // 2)

        for f in (peak, alternate):
            flags, t, short, scores = association(self.x, self.decoy, pressure, f)
            self.assertEqual(t, 30019)
            self.assertEqual(short, (30019, 30019))
            self.assertEqual(flags, (True, False, True, False))

    def test_at_ends(self):
        for dt in (0, 65000):
            pressure = np.roll(self.x, dt)
            self.assertEqual(peak(self.x, pressure, 12000, 20000, 0, 65000)[1], dt)
            self.assertEqual(lag(self.x, pressure, 12000, 20000)[1], dt)
            self.assertTrue(association(self.x, self.decoy, pressure)[0][2])

    def test_decoy(self):
        raw = np.roll(self.decoy, 2500)
        self.assertEqual(association(self.x, self.decoy, raw)[0][:2], (False, True))

    def test_constant(self):
        wave = np.ones(100000)
        self.assertFalse(any(association(self.x, self.decoy, wave)[0]))

    def test_errors(self):
        report = metrics([-3, 4, -5, 2.00000001])
        self.assertEqual(report["n"], 4)
        self.assertEqual(report["above_m"], {"2": 4, "3.4691": 2, "5": 0})


if __name__ == "__main__":
    unittest.main()
