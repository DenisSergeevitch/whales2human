"""Synthetic tests. No recording or credentials required."""
import sys
import unittest
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import directions as dr
from issues import grade, inputs, witness
from score import fit, whole_second

S = dr.FS
H = 30 * S


def scene(gap=S, cue=0, second=False):
    rng = np.random.default_rng(4028)
    b = H - np.cumsum([0, 8000, 8040, 7840, 8150, 7830, *rng.integers(7480, 8700, 52)])
    a = H + S//2 + cue - np.cumsum([0, *rng.integers(10160, 11310, 44)])
    if gap is not None:
        b = np.r_[b, H + gap]
    if second:
        # B was present near the apparently empty first beat in the other view.
        b = np.r_[b, H + S//2 + 40] + 3500
        a -= 1700
    t = np.r_[b, a]
    j = np.argsort(t)
    codes = np.r_[np.zeros(len(b), int), np.ones(len(a), int)][j]
    flags = np.ones(len(t), bool)
    return dr.Marks(t[j], np.arange(len(t)), np.eye(3)[codes], 90 * codes,
                    16. + codes, flags, flags)


def at_anchor(raw):
    group = dr.cones(raw, H, Counter())
    return group, [r for r in inputs(raw, H, group, Counter()) if r["b"] == H]


class Clock(unittest.TestCase):
    def test_issue(self):
        group, (base,) = at_anchor(scene())
        self.assertEqual((base["C"], base["G"], base["early"], base["late"]), (1,1,0,0))
        self.assertEqual(grade(base, group)["y"], 1)
        self.assertFalse(whole_second(base))
        self.assertTrue(whole_second(dict(base, b=H+2400)))
        self.assertEqual(at_anchor(scene(12800-1))[1], [])
        for gap, outcome in [(12800,"early"), (14399,"early"), (14400,"on"),
                             (17600,"on"), (17601,"late"), (None,"absent")]:
            peers, (r,) = at_anchor(scene(gap))
            self.assertEqual(base, r)
            self.assertEqual(grade(r, peers)["outcome"], outcome)

    def test_window(self):
        for delta in (-513, -512, 512, 513, -1600, 1600):
            _, (r,) = at_anchor(scene(cue=delta))
            self.assertEqual(r["C"], abs(delta) <= 512)
            self.assertEqual(r["early"], delta == -1600)
            self.assertEqual(r["late"], delta == 1600)
        np.testing.assert_array_equal(dr.thin(np.array([0,1920,3000,4921])), [0,3])

    def test_geometry_and_witness(self):
        group, (r,) = at_anchor(scene())
        self.assertTrue(dr.copied(group[0], group[0]))
        self.assertFalse(dr.separated(group[0], group[0]))
        other = dr.cones(scene(second=True), H, Counter())
        links = dr.link(group, other)
        self.assertEqual(len(links), 2)
        self.assertFalse(dr.link(group, other, H))
        observed = witness(r, links)
        self.assertEqual((observed["lag"], observed["lag_a"]), (3500,-1700))
        self.assertEqual((observed["first"], observed["projected_close"]), (1,1))
        self.assertEqual(dr.link(group, other + other), {})

    def test_fit(self):
        data = [dict(y=i%2, c=i%2, const=4) for i in range(50)]
        p, beta = fit(data, data, ["const", "c"])
        self.assertGreater(beta, 0)
        self.assertAlmostEqual(p[0]+p[1], 1)
        self.assertAlmostEqual(50*(1-p[1]), 5*beta)
        alt, _ = fit(data, [dict(y=0, c=1, const=4)], ["const", "c"])
        self.assertAlmostEqual(alt[0], p[1])

    def test_microphones(self):
        from wave_check import alignment
        # A wave along arms with 4, 3 and 0 samples of advance at the tips.
        arms = np.full(3, 5*1500/S)
        direction = np.array([.8,.6,0.])
        signal = np.random.default_rng(42).normal(size=2049*16)
        up = np.stack([np.roll(signal,-k*16) for k in (0,4,0,3)],axis=1)
        match = alignment(up,arms,direction)
        wrong = alignment(up,arms,-direction)
        np.testing.assert_allclose(match,1,atol=1e-10)
        self.assertTrue(np.all(match>wrong))
        self.assertTrue(np.isnan(alignment(np.zeros_like(up),arms,direction)).all())


if __name__ == "__main__":
    unittest.main()
