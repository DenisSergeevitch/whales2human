"""Local signal and decision checks. Use only completely artificial arrays."""
from dataclasses import replace
from unittest import TestCase
from unittest.mock import patch
import numpy as np
import detector as m
from run import assess


class Evidence(TestCase):
    def test_search_independent(self):
        # Compare all lags with explicit window subtraction and direct least squares.
        rng = np.random.default_rng(5856)
        x = rng.normal(size=6000)
        t = np.arange(500, 4500, 500)
        centres = t + 21
        pulse = rng.normal(size=(8, 97))
        saved = x.copy()
        loc, strength = m.search(x, t, range(6, 80), m.QL, (centres, pulse))
        np.testing.assert_array_equal(saved, x)
        for j in range(8):
            x[centres[j]-48:centres[j]+49] -= pulse[j]
            scores = []
            for lag in range(6, 80):
                s = t[j]+lag
                basis = m.LATE[j]
                coef = np.linalg.lstsq(basis, x[s-48:s+49], rcond=None)[0]
                scores.append(np.linalg.norm(basis @ coef))
            self.assertEqual(loc[j], t[j]+6+np.argmax(scores))
            self.assertAlmostEqual(strength[j], max(scores), places=10)

    def test_partial_projection(self):
        rng = np.random.default_rng(211)
        for offset in (-8, 8):
            extra = m.basis(m.T-offset)+.8*m.basis(m.T-offset-m.D[:, None])
            echo = m.echo(rng.normal(size=(8, 97)))
            q = np.linalg.qr(extra)[0]
            for e, a, u in zip(echo, extra, q, strict=True):
                z = rng.normal(size=97)
                orth = e-u@(u.T@e)
                slope = (orth@z)/(orth@orth)
                joint = np.linalg.lstsq(np.column_stack((e, a)), z, rcond=None)[0]
                self.assertAlmostEqual(slope, joint[0], places=10)

    def test_empty_and_bad(self):
        x = np.zeros((3, 480000))
        for mode in (False, True, 'slot'):
            ref = m.first(x, mode)
            self.assertEqual((ref.onset, ref.row), (48000, 0))
            result = m.witness(ref, x[0], mode)
            self.assertEqual(result.call, 'abstain')
            np.testing.assert_array_equal(np.array(result.wide)-ref.late, [6]*8)
        with self.assertRaises(ValueError):
            m.first(x[:2])
        x[0, 7] = np.nan
        with self.assertRaises(ValueError):
            m.witness(ref, x[0])
        with self.assertRaises(ValueError):
            m.first(x)

    def test_boundaries(self):
        ok, t = (1,)*8, (90000,)*8
        ref = m.Reference(80000, 3, t, t, ok, ok, ok, t)
        x = np.zeros(480000)
        for lag, call in ((6, 'reject'), (42, 'reject'), (43, 'complete'), (79, 'complete')):
            with patch.object(m, 'energy', return_value=np.full((2, 8), m.A/2)) as power, \
                 patch.object(m, 'search', return_value=(np.array(t)+lag, np.full(8, m.B/2))):
                power.side_effect = lambda w, q: np.full(w.shape[:-1], m.A/2)
                self.assertEqual(m.witness(ref, x).call, call)
                if lag == 43:
                    for n, expected in ((7, 'partial'), (6, 'partial'), (5, 'abstain')):
                        r = replace(ref, late_ok=(1,)*n+(0,)*(8-n))
                        self.assertEqual(m.witness(r, x).call, expected)

    def test_grading(self):
        ok, t = (1,)*8, (90000,)*8
        ref = m.Reference(80000, 3, t, t, ok, ok, ok, t)
        truth = dict(early=t, late=t, wide=t)
        for err, expected in ((-25, 'M'), (-24, 'C'), (24, 'C'), (25, 'M')):
            d = m.Decision('complete', 8, True, t[:7]+(90000+err,), ok)
            self.assertEqual(assess(0, 0, 'C-8', 'overlap', ref, d, truth)['score'], expected)
        d = m.Decision('partial', 7, True, t, (1,)*7+(0,))
        for panel, expected in (('delete', 'A'), ('double', 'W'), ('bare', 'W')):
            self.assertEqual(assess(0, 0, 'C-8', panel, ref, d)['score'], expected)
