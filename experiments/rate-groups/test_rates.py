"""Checks for transferred group indices, physical reads and the paired decision."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import compare_rates as study


class RateTests(unittest.TestCase):
    def test_native_placements(self):
        for grid in study.RATES:
            for stream in (0, 1):
                times = study.base.schedule(160, stream)
                pairs = study.masks(times, grid, 160, stream)
                native = study.parent.placements(times, grid, 160, stream)
                expected = (s for j, (s, _) in enumerate(native)
                            if j == 0 or j in study.parent.MASKS["grouped"])
                for pair, signal in zip(pairs, expected, strict=True):
                    actual = study.plant(times, grid, pair, len(signal))
                    np.testing.assert_array_equal(actual, signal)

    def test_reference_is_not_the_rendering(self):
        # The first gap is three samples on the 10 Hz grid and four at 12.5.
        marks = np.array([[30.01, 30.34, 30.96]])
        times = marks, marks + 240
        ten, high = [study.masks(times, g, 160, 0) for g in study.RATES]
        np.testing.assert_array_equal(ten[0][0], [[True, True, False]])
        self.assertFalse(high[0][0].any())
        for rate in study.RATES:
            at = marks*rate
            i = np.floor(at).astype(int)
            u = at-i
            for assignment in (ten, high):
                for pair in assignment:
                    signal = study.plant(times, rate, pair, int(360*rate))
                    np.testing.assert_array_equal(signal[i], .5*np.where(pair[0], 1-u, u))
                    np.testing.assert_array_equal(signal[i+1], .5*np.where(pair[0], u, 1-u))

    def test_reject_short_gap(self):
        times = (np.array([[2., 2.2]]),)
        with self.assertRaises(ValueError):
            study.plant(times, 10, [np.ones((1, 2), bool)], 1200)

    def test_reads_use_actual_fraction(self):
        raw = np.arange(24.).reshape(1, 8, 3)**2
        for frac in (0., .2, .5, .99):
            v = study.reads(raw, np.array([frac]))
            for k, op in enumerate(study.readout.operators(raw[0])):
                np.testing.assert_array_equal(v[k, 1, 0], op[int(frac >= .5):][:5].ravel())
                np.testing.assert_allclose(v[k, 0, 0], ((1-frac)*op[:5]+frac*op[1:]).ravel())

    def test_no_noise_length(self):
        with self.assertRaises(ValueError):
            study.noise_norm(np.zeros((1, 8, 3)), np.array([.5]))

    def test_counting_marks(self):
        z = np.array([[1., 4., 7., 8.]])
        mask = np.array([[True, True, False, False]])
        self.assertAlmostEqual(study.per_mark(z, mask)[2], 3-22/3)
        self.assertEqual(study.per_mark(z, mask, once=True)[2], -5)
        self.assertTrue(np.isnan(study.per_mark(z, mask & False)[2]))

    def test_paired_decomposition(self):
        y = np.array([[[8, 4], [3, 5]], [[2, 1], [7, 0]]], float)[None, ..., None]
        d = study.decompose(y)
        for key, expected in (("T native", 8), ("A keep 10", 6), ("B keep 12.5", 5),
                              ("R rendering", 5.5), ("M assignment", 2.5), ("R-M", 3),
                              ("A-B interaction", 1), ("relabeling part", 5.5)):
            self.assertEqual(d[key].item(), expected)

    def test_labels_only(self):
        y = np.broadcast_to(np.array([2., -1.])[None, :, None], (32, 2, 2, 2, 2))
        d = study.decompose(y)
        np.testing.assert_array_equal(d["relabeling part"], 3)
        np.testing.assert_array_equal(d["R rendering"], 0)

    def test_verdict_needs_both_assignments_and_control(self):
        p, n, u = "positive", "negative", "unresolved"
        self.assertEqual(study.verdict(p, p, p, True), "supported")
        self.assertEqual(study.verdict(p, n, p, True), "contradicted")
        self.assertEqual(study.verdict(u, p, n, True), "unresolved")
        self.assertEqual(study.verdict(p, p, u, True), "unresolved")
        self.assertEqual(study.verdict(p, p, p, False), "inconclusive")
        self.assertEqual(study.verdict(p, p, "missing", True), "inconclusive")
        self.assertEqual(study.direction(np.ones((32, 2))), u)
        self.assertEqual(study.direction(np.tile([1., 2.], (32, 1))), u)
        self.assertEqual(study.direction(np.tile([1., 0.], (32, 1))), p)


if __name__ == "__main__":
    unittest.main()
