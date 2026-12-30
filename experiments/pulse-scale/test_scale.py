"""Check the shared scale with explicit noisy recordings, including split edges."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scale as m


class SharedScale(unittest.TestCase):
    def setUp(self):
        self.noise = np.random.default_rng(4931).normal(size=(64, 3))
        self.at = np.array([[10.25, 14.5, 17.75, 20., 32.5]])
        self.ix, self.u = m.neighbors.spans(self.at, len(self.noise))

    def compare(self, source):
        d = m.noise_length(self.noise[self.ix], self.u)
        pos = np.floor(source).astype(int)
        u = source - pos
        keep = np.array([[False, True, True, False, True]])
        delta = np.zeros(len(self.noise))
        delta[pos] = (.5-u) * (keep.astype(int) - (~keep).astype(int))
        delta[pos+1] = -delta[pos]
        v = m.fixed_reads(delta, self.ix, self.u, pos, d)
        for k, t in enumerate(self.at[0]):
            def direct(raw):
                i = int(t)
                out = []
                for x in m.readout.operators(raw):
                    a, b = x[i-3:i+2], x[i-2:i+3]
                    out.append([a*(1-(t-i)) + b*(t-i), b if t-i >= .5 else a])
                return np.array(out)
            den = np.linalg.norm(direct(self.noise), axis=(-2, -1))
            np.testing.assert_allclose(d[:, :, 0, k], den, atol=1e-14, rtol=0)
            for state, use in enumerate(([k], range(k+1), range(k, pos.size), range(pos.size))):
                arms = []
                for mask in (keep, ~keep):
                    raw = self.noise.copy()
                    for j in use:
                        p = pos[0, j]
                        a = .5 * (1-u[0, j] if mask[0, j] else u[0, j])
                        raw[p:p+2, 0] += [a, .5-a]
                    arms.append(direct(raw) / den[..., None, None])
                change = arms[0] - arms[1]
                np.testing.assert_allclose(v[:, :, state, 0, k], change[..., 0], atol=1e-14, rtol=0)
                np.testing.assert_array_equal(change[..., 1:], 0)
        return v

    def test_partial_neighbors_and_no_neighbors(self):
        v = self.compare(self.at)
        # Read at 14.5 includes sample 11 but omits sample 10.
        self.assertTrue(np.any(v[0, :, 1, 0, 1] != v[0, :, 0, 0, 1]))
        np.testing.assert_array_equal(v[:, :, 3, 0, -1], v[:, :, 0, 0, -1])

    def test_unrelated_schedule_keeps_listed_scale(self):
        v = self.compare(np.array([[6.1, 9.2, 12.3, 15.4, 18.5]]))
        np.testing.assert_array_equal(v[:, :, 0, 0, 1], 0)
        self.assertTrue(np.any(v[:, :, 2, 0, 1]))

    def test_doubling_noise_halves_every_fixed_term(self):
        a = self.compare(self.at)
        self.noise *= 2
        b = self.compare(self.at)
        np.testing.assert_array_equal(a, 2*b)
        self.assertTrue(np.any(a))

    def test_all_axes_affect_scale(self):
        d = m.noise_length(self.noise[self.ix], self.u)
        self.noise[:, 2] *= 2
        self.assertTrue((m.noise_length(self.noise[self.ix], self.u) > d).all())

    def test_invalid_length_stops(self):
        for value in (0., np.nan):
            self.noise.fill(value)
            with self.assertRaises(ValueError):
                m.noise_length(self.noise[self.ix], self.u)

    def test_control_and_paired_direction(self):
        x = np.arange(32.) + 1
        self.assertEqual(m.guarded(x, x, True), "unresolved")
        self.assertEqual(m.guarded(x, -x, True), "positive")
        self.assertEqual(m.guarded(x, -x, False), "inconclusive")
        self.assertEqual(m.guarded(x, x*2, True), "unresolved")

    def test_persistence_requires_both_scales(self):
        ok = ["positive"]*3
        bad = ["negative", *ok[1:]]
        self.assertEqual(m.verdict(ok, ok), "supported")
        self.assertEqual(m.verdict(ok, bad), "contradicted")
        self.assertEqual(m.verdict(bad, ok), "unresolved")
        self.assertEqual(m.verdict(ok, [*ok[:2], "unresolved"]), "unresolved")
        self.assertEqual(m.verdict(ok, [*ok[:2], "inconclusive"]), "inconclusive")


if __name__ == "__main__":
    unittest.main()
