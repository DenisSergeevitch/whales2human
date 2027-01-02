"""Synthetic checks for phase, controls, scoring and the feasibility gate."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import probe
import score


def row(gap, *values):
    return dict(gap=gap, estimates=list(values),
                flags=["abstain" if x is None else "confident" for x in values])


class Checks(unittest.TestCase):
    def test_flat_response_and_baseband_phase(self):
        # A 16-bin delay at 19.2 kHz is exactly 100 samples at 120 kHz.
        h = np.zeros(768, complex)
        h[16] = 1j
        z = probe.pulse(h)
        rotation = 1j*np.exp(2j*np.pi*25000*100/120000)
        np.testing.assert_allclose(z, probe.pulse(None)*rotation, atol=1e-13)
        f = np.fft.rfftfreq(probe.N, 1/probe.FS)
        for x in probe.probes(z):
            self.assertLess(abs(np.fft.rfft(x)[(f<21000)|(f>29000)]).max(), 1e-12)

    def test_grid_and_noise(self):
        self.assertEqual(len(probe.INDICES), 48)
        noise = probe.background(1, 48, 0)
        np.testing.assert_array_equal(noise, probe.background(1, 48, 0))
        self.assertFalse(np.array_equal(noise, probe.background(1, 48, 1)))
        np.testing.assert_allclose(np.mean(noise.reshape(5, -1)**2, axis=1), .01*10**-2.5)

    def test_unusable_channels(self):
        with self.assertRaises(ValueError):
            probe.pulse(np.zeros(768))
        with self.assertRaises(ValueError):
            list(probe.probes(np.ones(probe.N)))

    def test_gate_counts_abstentions(self):
        flat = [dict(file=f, gap=g, estimates=[g]*3)
                for f in range(1, 5) for g in (3, 4) for _ in probe.INDICES]
        for i in range(2):
            flat[i]["estimates"][0] = None
        probe.check_gate(flat)
        flat[2]["estimates"][0] = 4.
        with self.assertRaises(ValueError):
            probe.check_gate(flat)

    def test_tolerance_and_common_error(self):
        a = score.classify(row(3, 3., 3.25, 3.1))
        self.assertTrue(a["agree"] and a["all_correct"])
        self.assertFalse(score.classify(row(3, 3.25, 3.4, 3.4))["common_error"])
        self.assertTrue(score.classify(row(3, 3.26, 3.4, 3.4))["common_error"])
        self.assertFalse(score.classify(row(3, None, 4., 4.))["agree"])
        self.assertTrue(score.classify(row(0, 4., 4., 4.))["common_error"])

    def test_switching(self):
        single = row(0, 2., 2., 2.)
        stable = (single, row(3, 2., 2., 2.), row(4, 2., 2., 2.))
        follows = (single, row(3, 3., 3., 3.), row(4, 4., 4., 4.))
        missing = (single, row(3, 3., 3., None), follows[2])
        self.assertEqual(score.switching([stable, follows, missing]),
                         dict(both=2, follows=1, stable_error=1, also_single=1))


if __name__ == "__main__":
    unittest.main()
