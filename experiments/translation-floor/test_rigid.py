"""Known failures of timing, motion, projection, association and range certificates."""

import json
import sys
import unittest
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path

import numpy as np

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import certificate as cert
import doublets as db
import separation_array as ar

sp = db.sp
tr = db.tr
ov = db.ov
obs = db.obs


def file(name):
    return json.loads((BASE / f"{name}.json").read_text())


class Matrix(unittest.TestCase):
    def test_constant(self):
        a, b, d = cert.ellipsoid([5, 5, 5])
        self.assertEqual((a, b, d), (1 - F(1, 10**10), 0, 3 - F(1, 10**10)))

    def test_scale_independent(self):
        self.assertEqual(cert.ellipsoid([2, 4, 19]), cert.ellipsoid([4, 8, 38]))

    def test_reverse(self):
        a, b, d = cert.ellipsoid([2, 4, 19])
        self.assertNotEqual(b, 0)
        self.assertEqual((a, -b, d), cert.ellipsoid([19, 4, 2]))

    def test_zero_weight(self):
        with self.assertRaises(AssertionError):
            cert.ellipsoid([1, 0, 1])

    def test_positive_minor(self):
        self.assertEqual(cert.pd(np.array([[F(1, 2), -1], [-1, 3]], dtype=object)), 2)

    def test_indefinite(self):
        with self.assertRaises(AssertionError):
            cert.pd(np.array([[F(1, 2), -1], [-1, 1]], dtype=object))

    def test_singular(self):
        with self.assertRaises(AssertionError):
            cert.pd(np.array([[1, -1], [-1, 1]], dtype=object))

    def test_multiplier(self):
        with self.assertRaises(AssertionError):
            cert.weighted({}, np.array([F(1)]), {"scale": 1, "multipliers": {"x": -1}})

    def test_units(self):
        with self.assertRaises(AssertionError):
            cert.pd(np.array([[1.25, 0], [0, 2.0]]))


class Geometry(unittest.TestCase):
    def test_touch(self):
        self.assertTrue(tr.spacing([(4 * 10**6, 0, 0)] * 4))

    def test_spacing_between(self):
        # Linear relative motion. Both interval endpoints are separated by sqrt(9+9)>4.
        self.assertFalse(tr.spacing([(3_000_000, y * 1_000_000, 0) for y in (-9, -3, 3, 9)]))

    def test_off_axis(self):
        self.assertTrue(tr.spacing([(3_000_000, 4_000_000, z) for z in (-8, 0, 8, 16)]))

    def test_subdivide(self):
        # (t-0.5)^2 + 0.1, with a negative middle Bernstein coefficient
        self.assertTrue(tr.nonnegative([35, -15, 35]))

    def test_square_root(self):
        lo, hi = tr.sqrt_interval(F(2))
        self.assertLessEqual(lo**2, 2)
        self.assertGreater(hi**2, 2)

    def test_bad_units(self):
        with self.assertRaises(AssertionError):
            tr.controls([1.0, 2.0, 3.0, 4.0])

    def test_wrong_order(self):
        e = [(F(j), F(j)) for j in range(8)]
        with self.assertRaises(AssertionError):
            db.continuity(e[::-1], [F(0)] * 8, [F(0)] * 8)

    def test_acceleration(self):
        e = [(F(j), F(j)) for j in range(8)]
        with self.assertRaises(AssertionError):
            db.continuity(e, [F((j % 2) * 2) for j in range(8)], [F(0)] * 8)

    def test_speed(self):
        e = [(F(j), F(j)) for j in range(8)]
        with self.assertRaises(AssertionError):
            db.continuity(e, [F(6 * j) for j in range(8)], [F(0)] * 8)

    def test_slow(self):
        e = [(F(j), F(j)) for j in range(8)]
        a, b = db.continuity(e, [F(j, 2) for j in range(8)], [F(0)] * 8)
        self.assertLess(a, F(51, 100))
        self.assertLess(b, F(1, 100))


class Data(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pairs, cls.excluded, cls.tail, cls.early = ov.material(DATA)
        cls.depth = obs.depths(PRH, cls.pairs)
        cls.plane = sp.Plane(file("plane"), cls.depth)

    def test_six_nodes(self):
        u, l = cert.verify(self.pairs, self.depth, file("candidate"))
        self.assertGreater(l * l - u, F("0.0071"))

    def test_seven_nodes(self):
        u, l = cert.verify(self.pairs, self.depth, file("tight"))
        self.assertGreater(l * l - u, F("0.00182"))

    def test_larger_radius(self):
        w = file("tight")
        w["radius"] = "3.202075"
        with self.assertRaises(AssertionError):
            cert.verify(self.pairs, self.depth, w)

    def test_wrong_credit(self):
        pairs = list(self.pairs)
        pairs[138] = replace(pairs[138], credited=False)
        with self.assertRaises(AssertionError):
            cert.verify(pairs, self.depth, file("tight"))

    def test_lost_inequality(self):
        w = file("candidate")
        w["multipliers"]["p140"] = 0
        with self.assertRaises(AssertionError):
            cert.verify(self.pairs, self.depth, w)

    def test_no_spacing_in_future(self):
        w = file("candidate")
        w["floors"][1] = "120"
        with self.assertRaises(AssertionError):
            cert.verify(self.pairs, self.depth, w)

    def test_mapping(self):
        q = self.pairs[139]
        a, b = q.ends()
        self.assertEqual(q.a.when() - a, obs.TOL)
        self.assertEqual(b - q.b.when(), obs.RATE * obs.TOL)
        self.assertLess(b, a)

    def test_guard(self):
        self.assertTrue(set(self.excluded).isdisjoint(self.pairs))
        self.assertTrue(set(self.early) <= set(self.excluded))
        self.assertEqual([p for p in self.pairs if p.a.line == 2186], self.tail[:1])

    def test_earlier_neighbor(self):
        left, mid = self.pairs[138:140]
        self.assertGreater(ov.chord(left, mid, self.early[0]), F("5.35"))
        self.assertLess(ov.chord(left, mid, self.early[1]), F("4.20"))

    def test_clock_not_optional(self):
        with self.assertRaises(AssertionError):
            tr.verify(self.pairs, self.depth, file("shift"))

    def test_shift_control(self):
        w = file("shift")
        del w["b_shift_us"]
        with self.assertRaises(AssertionError):
            tr.verify(self.pairs, self.depth, w)

    def test_reinstate(self):
        w = file("delete")
        t = tr.Tracks(w, self.depth)
        with self.assertRaisesRegex(AssertionError, "direct range"):
            t.free(self.pairs[139])

    def test_arrival_wrong_path(self):
        with self.assertRaisesRegex(AssertionError, "brackets"):
            self.plane.equal_paths(self.pairs[139])

    def test_wrong_shared(self):
        with self.assertRaises(AssertionError):
            self.plane.equal_paths(self.early[0], self.tail[2])

    def test_bad_motion(self):
        w = file("independent")
        w["controls_um"][42][0] += 20000
        with self.assertRaises(AssertionError):
            tr.Tracks(w, self.depth)

    def test_surface(self):
        w = file("shift")
        w["controls_um"][0][5] = 0
        with self.assertRaisesRegex(AssertionError, "surface"):
            tr.Tracks(w, self.depth, F(5, tr.MICRO))

    def test_bad_depth(self):
        out = [part.copy() for part in self.depth]
        out[0][100] = (out[0][100][0], F(1200))
        with self.assertRaisesRegex(AssertionError, "pressure"):
            tr.Tracks(file("fine"), out)

    def test_wrong_direction(self):
        w = file("plane")
        w["vector_um"][0] = 1000
        with self.assertRaises(AssertionError):
            sp.Plane(w, self.depth)

    def test_outside_flat_patch(self):
        left = self.pairs[139].a.when()
        self.assertFalse(sp.zeros(self.plane, left - 10, left + 10, 1))

    def test_first_doublet(self):
        t = self.plane
        (e, _), _ = t.equal_paths(self.pairs[139], reflect=True)
        a, b = [db.time_box(t, e, s, True) for s in (0, 1)]
        x = F(db.X[0], 10**7)
        second = db.solve(a, b, x)
        self.assertGreater(second[0] - e, F("0.00527"))
        self.assertGreater(db.third(t, e, second, x), F("0.00289"))
        with self.assertRaises(AssertionError):
            db.solve(a, b, x + F(1, 1000))

    def test_array_signs(self):
        t = self.plane
        (e, _), _ = t.equal_paths(self.pairs[139], reflect=True)
        a, b = [db.time_box(t, e, s, True) for s in (0, 1)]
        example = [(None, e, None, None, None, (a, b))]
        self.assertGreater(min(ar.evaluate(t, example, 17, "opposed", F(1), F(1, 10))), 0)
        self.assertLess(min(ar.evaluate(t, example, 14, "opposed", F(1))), 0)
        self.assertGreater(min(ar.evaluate(t, example, 17, "deep", F(1))), 0)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    DATA, PRH = map(Path, sys.argv[1:])
    unittest.main(argv=[sys.argv[0]])
