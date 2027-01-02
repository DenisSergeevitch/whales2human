"""Input invariants and counterexamples for the matched controls."""
import sys
from pathlib import Path
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import controls as c


class Controls(unittest.TestCase):
    def test_phase_preserves_circular_ac(self):
        noise = np.random.default_rng(22).normal(0, .003, 7200)
        x = noise.copy()
        x[[3600, 3960]] += [.7, .4]
        pulse, peak_error = c.isolated(.03, c.local(x))
        self.assertLess(peak_error, 1e-10)
        self.assertEqual(np.count_nonzero(pulse), 1)
        arms, e, s = c.variants(x, noise, pulse, [42, 1])
        self.assertLess(max(e, s), 1e-10)
        for y in arms.values():
            self.assertAlmostEqual(y @ y, x @ x, places=12)
        for lag in (1, 360, 720):
            z = arms["spectrum"]
            self.assertAlmostEqual(x @ np.roll(x, lag), z @ np.roll(z, lag), places=12)
        self.assertFalse(np.allclose(x, arms["spectrum"]))
        self.assertFalse(np.allclose(arms["noise"], arms["single"]))

    def test_reject_empty_noise(self):
        with self.assertRaises(ValueError):
            c.variants(np.ones(7200), np.zeros(7200), np.ones(7200), 3)

    def test_paired_changes_and_chunk_floor(self):
        def reading(conf):
            return dict(conf=conf, ipi=None if conf == "abstain" else 3., ok=2,
                        peak=.5, snr_db=14., n_clipped=0)

        high, low, missing = map(reading, ["confident", "low", "abstain"])
        rows = [dict(rec=i%9, size=3, abstain=i<12, overlaps=0, errors=[0.]*3,
                     outputs=[dict(reference=high, spectrum=high, noise=missing,
                                   single=high if i<2 else low) for _ in range(24)]) for i in range(183)]
        result = c.summarize(rows)
        self.assertFalse(result["recurring_confident"])
        self.assertTrue(result["common_reading"])
        self.assertEqual(result["all_attempts"]["arms"]["noise"]["reading_change"],
                         dict(lost=4392, gained=0))
        for item in rows[2]["outputs"]:
            item["single"] = high
        self.assertTrue(c.summarize(rows)["recurring_confident"])
        with self.assertRaises(ValueError):
            c.summarize(rows[:-1])

    def test_copy_and_mark_seed(self):
        noise = np.random.default_rng(24).standard_normal(7200)
        pulse = np.zeros(7200)
        pulse[3600] = 4.

        def phase(copy, mark):
            return c.variants(noise+pulse, noise, pulse, [20270104, 1, copy, mark])[0]["spectrum"]

        np.testing.assert_array_equal(phase(0, 0), phase(0, 0))
        self.assertFalse(np.array_equal(phase(0, 0), phase(1, 0)))
        self.assertFalse(np.array_equal(phase(0, 0), phase(0, 1)))


if __name__ == "__main__":
    unittest.main()
