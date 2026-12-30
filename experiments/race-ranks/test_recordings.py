"""Analytic and synthetic checks for recordings.py, no external inputs."""
from contextlib import redirect_stdout
from io import StringIO
from decimal import Decimal as D
from itertools import permutations
import math
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recordings as r


class Tests(unittest.TestCase):
    def test_inward_edges(self):
        # The same edge twice cannot give a cell two votes.
        e = ((9, 10), (20, 21))
        f = ((20, 21), (29, 30))
        stop = r.forced((30, 31), (29, 30), [e, e, f], 10)
        self.assertEqual(stop.tolist(), [0]*4+[6]*3+[9]*3)
        with self.assertRaises(ValueError):
            r.forced((0, 1), (20, 21), [e], 10)

    def test_enclosure(self):
        self.assertEqual(r.cdf(D(1)), (632120558828557677, 632120558828557680))
        self.assertEqual(r.cdf(D(0)), (0, 1))

    def test_closed_form(self):
        hz = [[0., .2, .1], [0., .3, .6]]
        cost, p = r.window([0., 1., 3., 15.], hz)
        self.assertAlmostEqual(p, .6 * -math.expm1(-1)/-math.expm1(-9.4))
        # One nonzero edge, away from grid lines.
        w, c = -math.expm1(-1.6), -math.expm1(-7.8)
        i = math.ceil(r.N * -math.expm1(-.4)/w)
        j = math.floor(r.N * -math.expm1(-.6)/c)
        expected = np.zeros_like(cost)
        expected[i:, :j] = int(r.UNIT*c)
        np.testing.assert_array_equal(cost, expected)
        with self.assertRaises(ValueError):
            r.window([0., 3., 15.], [[0., 0.], [1., 1.]])

    def test_assignment(self):
        for n in (1, 3, 6):
            a = np.random.default_rng(n).integers(0, 8, (n, n), dtype=np.int64)
            self.assertEqual(r.certificate(a), min(sum(a[i, j] for i, j in enumerate(perm))
                                                   for perm in permutations(range(n))))
        bad = np.array([[5, 0], [0, 6]], dtype=np.int64)
        with patch.object(r, "linear_sum_assignment", return_value=(np.arange(2), np.arange(2))):
            with self.assertRaises(AssertionError):
                r.certificate(bad)

        with patch.object(r, "linear_sum_assignment", return_value=(np.arange(2), np.array([0, 0]))):
            with self.assertRaises(AssertionError):
                r.certificate(np.zeros_like(bad))

    def test_thresholds(self):
        np.testing.assert_allclose(r.distribution([[.2, .8], [1., 0.]]), [0., .2, .6, .2, 0.])
        np.testing.assert_allclose(r.distribution([[.8], [.2]]), [.16, .68, .16])
        with self.assertRaises(ValueError):
            r.distribution([[1.5]])

    def test_grouping_and_deletion(self):
        # Same REC across tags and a shared filename prefix within a tag.
        cases = []
        for i, (tag, rec) in enumerate([("sw061b", "ab1"), ("sw061b", "ab1"),
                                        ("sw061b", "ab2"), ("sw085a", "ab1")]):
            cases.append(SimpleNamespace(tag=tag, rec=rec, line=i+2, date=tag[2:5],
                                         y=1, t=D(0), next=SimpleNamespace(t=D("4.001") if i else D(4))))
        fits = []
        study = SimpleNamespace(clocks=lambda *args: fits.append(args))
        with patch.object(r, "rates", return_value=([0., 3., 15.], [[.1, .2], [.3, .2]])):
            scored, daily, _, _, tails = r.analyse(study, cases)
            self.assertEqual(daily["sw061b"][:4], (2, 1, 3, 1))
            self.assertEqual(daily["sw085a"][:4], (1, 1, 1, 0))
            p = scored[0][-1]
            q = 1-p
            # Four singles, then groups of 2+1+1, then 3+1. At most one win.
            np.testing.assert_allclose(tails, [q**4+4*p*q**3, q**3+2*p*q*q, q])
            fits.clear()
            rows, *_ = r.analyse(study, cases, "sw061b")
            self.assertEqual(len(rows), 1)
            self.assertEqual(fits, [("085", "061")])

    def test_decision(self):
        cases = [SimpleNamespace(tag=tag) for tag in ("sw085a", "sw061b")]

        def synthetic(study, cohort, drop):
            self.assertIn(drop, (None, "sw061b"))
            pooled = round(r.PINS[study][1]*r.DEN)
            value = 41*r.DEN + (delta if study == "clock" else 1)
            return [(0, 0, i, 1, 1, .5) for i in range(41)], {}, (pooled, pooled, value), 0., []

        with patch.object(r, "read", side_effect=lambda path, pin: (path.name, cases)), \
                patch.object(r, "analyse", side_effect=synthetic):
            for delta in (-1, 0, 1):
                with redirect_stdout(StringIO()) as output:
                    r.main(["split", "clock"])
                self.assertEqual(output.getvalue().split()[-1], str(delta > 0))

    def test_copy_direction(self):
        a = SimpleNamespace(clicks=[D(".010"), D(".011"), D(2)])
        b = SimpleNamespace(clicks=[D(0), D(".010"), D(3)])
        self.assertTrue(r.P.is_copy(a, b, D(1)))
        self.assertFalse(r.P.is_copy(b, a, D(1)))

    def test_reject_input(self):
        old = r.P.HERE
        with TemporaryDirectory() as tmp:
            (Path(tmp)/"retagged.csv").write_text("wrong")
            with self.assertRaisesRegex(SystemExit, "checksum differs"):
                r.read(Path(tmp), r.PINS["split"][0])
        self.assertEqual(r.P.HERE, old)


if __name__ == "__main__":
    unittest.main()
