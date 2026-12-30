"""Check planted pulses, vote aggregation and the two separate decisions."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import simulate as sim


class ArtificialRhythms(unittest.TestCase):
    def test_schedule_and_padding(self):
        early, late = sim.schedule(0, 0)
        self.assertEqual(early.shape, (32, 48))
        self.assertEqual(late.shape, (48, 49))
        self.assertGreater(late.min() - early.max(), 120)
        self.assertFalse(np.array_equal(early, sim.schedule(0, 1)[0]))
        for times in (early, late):
            gaps = np.diff(times, axis=1)
            self.assertTrue(np.all((gaps >= .3) & (gaps < .8)))
            self.assertTrue(np.all(times[:, 0] % 120 > 18))
            self.assertTrue(np.all(times[:, -1] % 120 < 102))

    def test_split_at_both_rates_without_changing_noise(self):
        noise = np.zeros((20, 3))
        for rate in (10, 12.5):
            times = (np.array([[3.25 / rate]]), np.array([[11. / rate]]))
            out = sim.plant(noise, times, rate)
            expected = np.zeros_like(noise)
            expected[[3, 4, 11], 0] = [.375, .125, .5]
            np.testing.assert_allclose(out, expected, atol=1e-14)
            self.assertFalse(noise.any())

    def test_center_and_shift_direction(self):
        raw = np.zeros((14, 3))
        raw[6, 0] = 1
        for d, center in ((raw[1:-1], 1), (np.diff(raw, 2, axis=0), -2)):
            zero, early, late = sim.views(d)
            for view, i in ((zero, 5), (early, 6), (late, 4)):
                self.assertEqual(view[i, 0], center)
            self.assertTrue(np.isnan(early[0]).all() and np.isnan(late[-1]).all())

    def test_ties_before_division(self):
        votes = np.zeros((3, 3, 48, 2))
        for row, wins in enumerate((46, 44, 48)):
            votes[row, 0].flat[:wins] = 1
        p, d = sim.summarize(votes)
        self.assertEqual(p[0, 0], 46 / 96)
        self.assertEqual(d, 0)
        self.assertEqual(sim.credit(np.array([2., 2.])), .5)

    def test_opposite_corners_are_separate(self):
        p = np.full((32, 3, 3, 3), .5)
        p[:, 1] = [[.7, .5, .5], [.5, .68, .4], [.5, .4, .69]]
        self.assertEqual(sim.decide(p, sim.lead(p)), ("yes", "yes"))
        p[:, 1, 1, 2] = .49
        self.assertEqual(sim.decide(p, sim.lead(p)), ("yes", "no"))
        p[:, 1, 1, 2] = .4
        p[:, 1, 2, 2] = .5
        self.assertEqual(sim.decide(p, sim.lead(p)), ("no", "yes"))

    def test_bad_control_blocks_both_claims(self):
        p = np.full((32, 3, 3, 3), .5)
        p[:, 2, 1, 2] = .56
        self.assertEqual(sim.decide(p, sim.lead(p)), ("inconclusive", "inconclusive"))

    def test_paired_contrast(self):
        x = np.linspace(-.1, .1, 32)
        np.testing.assert_allclose(sim.interval((x + .2) - x), [.2, .2, .2], atol=1e-14)


if __name__ == "__main__":
    unittest.main()
