"""Small checks for isolation, repeated marks and paired conclusions."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import neighbors as m


class Neighbors(unittest.TestCase):
    def setUp(self):
        self.noise = np.random.default_rng(4914).normal(size=(80, 3))
        self.at = np.array([[10., 13.5, 16.9, 21.1]])
        self.ix, self.u = m.spans(self.at, len(self.noise))

    def test_short_reads_agree_with_the_complete_noise_record(self):
        full = [m.terms.units(d, self.at) for d in m.readout.operators(self.noise)]
        np.testing.assert_array_equal(m.local_units(self.noise[self.ix], self.u), full)
        with self.assertRaises(ValueError):
            m.spans(np.array([2.9]), len(self.noise))
        with self.assertRaises(ValueError):
            m.spans(np.array([76.]), len(self.noise))

    def test_one_pulse_at_its_own_time(self):
        # The unrelated pulse can lie fully outside the span or just clip it.
        for planted in (self.at, np.array([[12.4, 9.1, 50.2, 25.3]])):
            pair = m.isolated(self.noise, self.ix, self.u, planted)
            for k, at in enumerate(planted[0]):
                i, u = int(at), at % 1
                for j, weights in enumerate(((1-u, u), (u, 1-u))):
                    signal = self.noise.copy()
                    signal[i:i+2, 0] += .5*np.array(weights)
                    full = [m.terms.units(d, self.at) for d in m.readout.operators(signal)]
                    np.testing.assert_allclose(pair[:, :, j, 0, k], np.array(full)[:, :, 0, k],
                                               atol=1e-14, rtol=0)

    def test_half_sample_orders_coincide(self):
        pair = m.isolated(self.noise, self.ix, self.u, self.at)
        np.testing.assert_array_equal(pair[:, :, 0, 0, 1], pair[:, :, 1, 0, 1])

    def test_drop_the_neighbor_before_differencing(self):
        raw = np.zeros_like(self.noise)
        pair = m.isolated(raw, self.ix, self.u, self.at)
        raw[10, 0] = .5
        raw[13:15, 0] = .25
        combined = m.local_units(raw[self.ix], self.u)
        # At time 10 a pulse at 13 affects D2 centered on 12, outside the raw read.
        self.assertFalse(np.array_equal(pair[0, 0, 0, 0, 0], combined[0, 0, 0, 0]))
        np.testing.assert_array_equal(pair[1, 0, 0, 0, 0], combined[1, 0, 0, 0])

    def test_unchanged_marks_and_opposite_directions(self):
        f = np.array([[True, True, False, False]])
        g = np.array([[True, False, True, False]])
        scores = np.array([[[[[7., 8., 9., 10.]], [[4., 4., 4., 4.]]]]])
        delta, a = m.difference(scores, f, g)
        np.testing.assert_array_equal(delta.ravel(), [0, 4, -5, 0])
        np.testing.assert_array_equal(a.ravel(), [3, 4, 5, 6])

    def test_pool_both_windows_by_group(self):
        x = np.array([[3., 6., 1., -2.]])
        mask = np.array([[True, True, False, False]])
        np.testing.assert_allclose(m.per_mark(x, mask), [5, 0, 5])
        np.testing.assert_allclose(m.per_mark(x, mask, once=True), [4.5, -.5, 5])
        missing = m.per_mark(x, np.zeros_like(mask))
        self.assertTrue(np.isnan(missing[[0, 2]]).all())

    def test_paired_effect_and_specificity(self):
        c = np.full(32, 3.)
        for s, claim in ((c/2, "survives"), (-c, "reverses"), (c*0, "unresolved")):
            x = m.paired(c, s)
            self.assertEqual(m.verdict(x, x, True), (claim, "positive"))
        self.assertEqual(m.verdict(x, x, False), ("inconclusive", "inconclusive"))
        self.assertEqual(m.verdict(x, -x, True)[1], "unresolved")
        x = m.paired(c, c/2)
        self.assertEqual(m.verdict(x, -x, True)[0], "inconclusive against unrelated pulses")

    def test_missing_group_prevents_inference(self):
        x = np.ones((32, 3))
        x[0, 1] = np.nan
        self.assertEqual(m.verdict(x, x, True), ("inconclusive", "inconclusive"))


if __name__ == "__main__":
    unittest.main()
