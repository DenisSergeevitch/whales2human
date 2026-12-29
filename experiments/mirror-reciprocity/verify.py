"""Independent necessary conditions for reflection in one stationary plane.

Inputs are paired positions at common times. For positions interpolated from
bracketing observations the caller must include interpolation error in the
corresponding radius. No recordings, trajectories or simulations are loaded.
"""
from itertools import combinations
from math import dist, hypot, isfinite
import unittest

import numpy as np


def oracle(P, Q, eP, eQ):
    """Return three rejection flags in displacement, reciprocity, parallelism order.

    Each flag is True if any pair of observations violates its bound. A False
    triple alone does not prove that one reflecting plane exists.
    """
    p, q, a, b = (np.asarray(value, dtype=float) for value in (P, Q, eP, eQ))
    if p.ndim != 2 or p.shape[1] != 3 or q.shape != p.shape:
        raise ValueError("Expected paired N x 3 points.")
    if a.shape != (len(p),) or b.shape != a.shape:
        raise ValueError("One uncertainty radius per position is required.")
    if not all(np.isfinite(x).all() for x in (p, q, a, b)) or min(
        min(a, default=0), min(b, default=0)
    ) < 0:
        raise ValueError("Positions must be finite and radii finite and nonnegative.")
    # Independent scalar geometry. No estimated plane or selected normal.
    offsets = [(float(x-u), float(y-v), float(z-w))
               for (x, y, z), (u, v, w) in zip(p, q)]
    radii = [float(x)+float(y) for x, y in zip(a, b)]
    bad_step = bad_cross_distance = bad_parallel = False
    for i, j in combinations(range(len(p)), 2):
        di, dj = radii[i], radii[j]
        limit = di + dj
        step = abs(dist(p[i], p[j])-dist(q[i], q[j]))
        reciprocity = abs(dist(p[i], q[j])-dist(p[j], q[i]))
        x, y, z = offsets[i]
        u, v, w = offsets[j]
        area = hypot(y*w-z*v, z*u-x*w, x*v-y*u)
        area_limit = di*hypot(u, v, w) + dj*hypot(x, y, z) + di*dj
        if not all(map(isfinite, (step, reciprocity, area, area_limit, limit))):
            raise OverflowError("Nonfinite pairwise calculation.")
        bad_step |= step - limit > 1e-7
        bad_cross_distance |= reciprocity - limit > 1e-7
        bad_parallel |= area - area_limit > 1e-7
    return bad_step, bad_cross_distance, bad_parallel


def reflected(points, origin, normal):
    # Projection onto a plane given by n . (x - origin) = 0.
    n = np.asarray(normal, dtype=float)
    return points - 2*np.outer((points-origin) @ n, n)/(n @ n)


class PlaneChecks(unittest.TestCase):
    def test_tilted_translated_plane(self):
        # Include a fixed point and positions on both sides of the plane.
        anchor = np.array([3., -7., 8.])
        normal = np.array([2., 3., -5.])
        p = np.array([anchor, anchor+normal, anchor-normal, [6., -1., 3.], [8., 1., 12.]])
        q = reflected(p, anchor, normal)
        self.assertTrue(np.allclose(q[1], p[2]))
        self.assertTrue(np.allclose(q[2], p[1]))
        self.assertTrue(np.allclose((0.5*(p+q)-anchor) @ normal, 0))
        z = np.zeros(len(p))
        self.assertEqual(oracle(p, q, z, z), (False, False, False))
        # Different bounded errors at each endpoint, including a zero offset.
        dp = np.array([[0, 0, 0], [1, -3, 1], [4, 1, 2], [2, 2, 0], [1, 4, 2]]) / 100
        dq = np.array([[1, 0, 1], [2, -1, 3], [1, 2, 0], [-2, 3, -1], [-2, 1, 1]]) / 100
        self.assertEqual(oracle(p+dp, q+dq, np.linalg.norm(dp, axis=1),
                                np.linalg.norm(dq, axis=1)), (False, False, False))

    def test_exact_bracket_alignment_on_linear_motion(self):
        t = np.array([0., 1., 4., 7., 10.])
        tq = np.array([-1., 3., 6., 9., 13.])
        def path(times):
            return np.array([5., -2., 7.]) + np.outer(times, [2., 3., -1.])
        raw = reflected(path(tq), [3., 5., 9.], [4., -1., 2.])
        aligned = np.column_stack([np.interp(t, tq, y) for y in raw.T])
        z = np.zeros(len(t))
        self.assertEqual(oracle(path(t), aligned, z, z), (False, False, False))

    def test_equal_speed_translation_breaks_reciprocity_only(self):
        # P and Q both move 2 m/s. The constant offset is parallel to motion.
        # For the first two positions the two cross distances are 5 and 1 m.
        p = np.array([[0., 0., 0.], [2., 0., 0.], [4., 0., 0.]])
        q = p + [3., 0., 0.]
        z = np.zeros(len(p))
        self.assertEqual(oracle(p, q, z, z), (False, True, False))
        self.assertEqual(oracle(q, p, z, z), (False, True, False))

    def test_unequal_displacement_only_and_error_margin(self):
        p = np.array([[1., 0., 0.], [5., 0., 0.]])
        q = np.array([[2., 0., 0.], [4., 0., 0.]])
        z = np.zeros(2)
        self.assertEqual(oracle(p, q, z, z), (True, False, False))
        self.assertEqual(oracle(p, q, [1., 1.-5e-8], z), (False, False, False))
        self.assertEqual(oracle(p, q, [1., 1.-2e-7], z), (True, False, False))

    def test_nonparallel_only(self):
        # Central inversion is an involutory isometry, but no single plane
        # reflects both of these points to their indicated partners.
        p = np.array([[0., 0., 0.], [1., 0., 0.], [0., 1., 0.]])
        z = np.zeros(3)
        self.assertEqual(oracle(p, -p, z, z), (False, False, True))
        self.assertEqual(oracle(p, -p, [0., 1., 1.], z), (False, False, False))

    def test_single_observation_does_not_reject(self):
        self.assertEqual(oracle([[1., 0., 2.]], [[3., 1., 2.]], [0.], [0.]),
                         (False, False, False))


if __name__ == "__main__":
    unittest.main()
