"""Artificial checks only. Includes a zero-acceleration mixing construction."""
from itertools import product
from math import acos
import unittest

import numpy as np
from scipy.spatial.transform import Rotation

from limits import CAP, G, budget, field, floors, lengths, project
from recount import flags


def four_poses(target):
    """Four rotations whose mean has the two target columns."""
    u, s, vt = np.linalg.svd(target, full_matrices=False)
    assert max(s) <= 1
    left = np.column_stack([u, np.cross(u[:, 0], u[:, 1])])
    right = np.eye(3)
    right[:2, :2], right[2, 2] = vt, np.linalg.det(vt)
    for i, j in product((-1, 1), repeat=2):
        x = Rotation.from_rotvec([i*acos(s[1]), 0, 0]).as_matrix()
        y = Rotation.from_rotvec([0, j*acos(s[0]), 0]).as_matrix()
        yield left @ x @ y @ right


class Tests(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(3490)

    def test_three_active_rows(self):
        t = 2*np.pi*np.arange(3)/3
        u = .2*np.column_stack([np.cos(t), np.sin(t)]) + [0, 1]
        c = floors(u)[2]
        self.assertEqual(len(c.indices), 3)
        self.assertAlmostEqual(c.lower, .2)
        self.assertAlmostEqual(c.upper, .2)

    def test_joint_only(self):
        t = np.radians([35, 55])
        u = np.array([.85, 1.15])[:, None]*np.column_stack([np.cos(t), np.sin(t)])
        n, d, cert = floors(u)
        self.assertLess(max(n, d), CAP)
        self.assertGreater(cert.lower, CAP)

    def test_axis_sign_and_scalar_gains(self):
        a, m = self.rng.normal(size=(2, 40, 3))
        u = project(a, m)
        rotation = Rotation.random(len(a), random_state=self.rng).as_matrix()
        turn = lambda v: np.einsum('ijk,ik->ij', rotation, v)
        np.testing.assert_allclose(project(turn(a)*87, turn(m)*.01)/87, u)
        sign = [-1, 1, 1]
        np.testing.assert_allclose(project(a*sign, m), project(a, m*sign))

    def test_zero_acceleration(self):
        r = Rotation.random(128, random_state=self.rng).as_matrix()
        cert = floors(project(99*r[:, :, 0], 7*r[:, :, 1]))[2]
        self.assertLess(cert.upper, 1e-12)

    def test_arbitrary_disjoint_means(self):
        # The same field directions and gains work across 50 independent windows.
        fields = np.array([[1., .6], [0., .8]])
        obs = self.rng.normal(size=(50, 3, 2))
        gain = [100., 300.]
        for block in obs:
            poses = np.array(list(four_poses((block/gain) @ np.linalg.inv(fields))))
            np.testing.assert_allclose(np.linalg.det(poses), 1.)
            recovered = poses.mean(axis=0)[:, :2] @ fields * gain
            np.testing.assert_allclose(recovered, block, atol=1e-12)
        self.assertGreater(floors(project(obs[:, :, 0], obs[:, :, 1]))[0], CAP)

    def test_bounded_average(self):
        def unit(n):
            v = self.rng.normal(size=(n, 3))
            return v/lengths(v)[:, None]
        n = 480
        r = Rotation.from_rotvec(np.radians(10)*unit(n)).as_matrix()
        a = r[:, :, 0]+unit(n)*(2/G+.01)
        m = r[:, :, 1]+unit(n)*.01
        a, m = [v.reshape(-1, 4, 3).mean(axis=1) for v in (a, m)]
        n, _, cert = floors(project(a, m))
        self.assertLessEqual(n, budget(10, .01)[0])
        self.assertLessEqual(cert.upper, budget(10, .01)[1])
        self.assertFalse(field(m)[-1])

    def test_geometry_and_independent_thresholds(self):
        for error in np.linspace(.1, .45, 16):
            a, m = self.rng.normal(size=(2, 30, 3))*error/2+[1, 0, 0]
            # Give the two signals different mean directions.
            m[:, 0] -= 1
            m[:, 1] += 1
            cert = floors(project(a, m))[2]
            decisions = flags(a, m)
            self.assertEqual(cert.upper > CAP, decisions[2])
            self.assertEqual(cert.upper > budget(10, .01)[1], decisions[5])


if __name__ == '__main__':
    unittest.main()
