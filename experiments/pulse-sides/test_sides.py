"""Direct checks of both sides, the two restoration orders and denominators."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sides as m


class PulseSides(unittest.TestCase):
    def setUp(self):
        self.noise = np.random.default_rng(4929).normal(size=(96, 3))
        self.pos = np.array([[10, 14, 17, 20, 32, 38]])
        self.signal = np.zeros(len(self.noise))
        self.signal[self.pos] = .125
        self.signal[self.pos+1] = .375

    def compare_reads(self, at):
        ix, fraction = m.neighbors.spans(at, len(self.noise))
        support = m.coverage(ix, self.pos, len(self.noise))
        v = m.side_units(self.noise, self.signal, ix, fraction, self.pos, support)
        for k in range(at.size):
            for state, include in enumerate((lambda j: j == k, lambda j: j <= k,
                                             lambda j: j >= k, lambda j: True)):
                raw = self.noise.copy()
                for j, p in enumerate(self.pos[0]):
                    if include(j):
                        raw[p:p+2, 0] += self.signal[p:p+2]
                expected = [m.terms.units(d, at) for d in m.readout.operators(raw)]
                np.testing.assert_allclose(v[:, :, state, 0, k], np.array(expected)[:, :, 0, k],
                                           atol=1e-14, rtol=0)
        return support, v

    def test_partial_component_edges_and_no_neighbors(self):
        support, v = self.compare_reads(self.pos + .5)
        np.testing.assert_array_equal(support, [[2, 3, 3, 1, 0, 0]])
        # The second component at 11 is the only one from pulse 0 seen at 14.
        self.assertFalse(np.array_equal(v[0, 0, 1, 0, 1], v[0, 0, 0, 0, 1]))
        np.testing.assert_array_equal(v[:, :, 0, 0, 4], v[:, :, 3, 0, 4])

    def test_other_schedule_can_read_distant_ordinals(self):
        # At ordinal 1 the focal pulse misses the read, while ordinals 3 and 4 enter it.
        old = self.pos
        self.pos = np.array([[10, 14, 17, 20, 23, 38]])
        self.signal[old[0, 4]:old[0, 4]+2] = 0
        self.signal[23:25] = [.125, .375]
        support, _ = self.compare_reads(np.array([[16., 21.3, 26., 31., 36., 41.]]))
        self.assertEqual(support[0, 1], 2)

    def test_zero_signal(self):
        self.signal.fill(0)
        _, v = self.compare_reads(self.pos + .125)
        for k in range(1, 4):
            np.testing.assert_array_equal(v[:, :, 0], v[:, :, k])

    def test_order_and_interaction(self):
        x = m.effects(2., 4., 7., 8.)
        self.assertEqual((x["E first"], x["E second"]), (2, 1))
        self.assertEqual((x["L first"], x["L second"]), (5, 4))
        self.assertEqual((x["E"], x["L"], x["J"]), (1.5, 4.5, -1))
        self.assertEqual((x["E-L"], x["H"]), (-3, 6))

    def test_different_one_sided_marks_have_exact_zero_interaction(self):
        s = np.array([[[.1, .7, .3]]])
        c = np.array([[[.6, .7, .8]]])
        mask = np.array([[[1, 0, 2]]])
        p = np.where(mask == 1, c, s)
        n = np.where(mask == 2, c, s)
        v = m.checked_effects(s, p, n, c, mask)
        np.testing.assert_array_equal(v["J"], 0)
        with self.assertRaises(ValueError):
            m.checked_effects(s, p, n, c + .1, mask)

    def test_full_block_occurrence_weights(self):
        mask = np.array([[1, 1, 0, 0]], dtype=bool)
        x = np.array([[0., 3., 1., 4.]])
        np.testing.assert_array_equal(m.neighbors.per_mark(x, mask), [2., 2., 0.])
        np.testing.assert_array_equal(m.neighbors.per_mark(x, mask, once=True), [1.5, 2.5, -1.])

    def test_joint_prediction_requires_both_sides_and_total(self):
        self.assertEqual(m.decision(["positive"]*3), "supported")
        self.assertEqual(m.decision(["positive", "negative", "positive"]), "contradicted")
        self.assertEqual(m.decision(["unresolved", "positive", "positive"]), "unresolved")
        self.assertEqual(m.decision(["positive", "positive", "inconclusive"]), "inconclusive")
        self.assertEqual(m.direction(np.zeros(32)), "unresolved")
        self.assertEqual(m.direction(np.array([1., np.nan])), "inconclusive")


if __name__ == "__main__":
    unittest.main()
