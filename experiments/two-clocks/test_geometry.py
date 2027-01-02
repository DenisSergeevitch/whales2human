"""Independent synthetic controls for conventions and bounds."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import measure
import bound
import verify
import align
import twins
import counterexample
import math
from fractions import Fraction as F
from frame import transform, match


class Geometry(unittest.TestCase):
    def test_two_solutions_for_the_same_four_measurements(self):
        # Keep both signed intervals and the two apertures, but not the bearing to the other array.
        count = 0
        for _, case in counterexample.cases():
            near = counterexample.construct(case, 0 if min(case["gap"]) > 0 else 14.5)
            far = counterexample.construct(case, 30)
            self.assertLess(abs(counterexample.verify(case, near, far)), 0.015)
            with self.assertRaises(AssertionError):
                counterexample.verify(case, near, dict(far, emission=far["emission"] + 0.001))
            count += 1
        self.assertEqual(count, 8)

    def test_earlier_mic_points_toward_source(self):
        # Cartesian arms exactly 5 samples long. Pulse is earlier at +x by 5 ticks.
        metadata = dict(
            corner="3", samples_per_s=16000, x_cm="46.875", y_cm="46.875", up_cm="46.875"
        )
        M = measure.design(metadata)
        for axis, channel in enumerate([1, 3, 0]):
            for sign in [-1, 1]:
                pulse = np.zeros((96, 4))
                for i in range(4):
                    pulse[40 - 5 * sign * (channel == i), i] = 0.5
                ray = measure.ray(pulse, pulse, M, 0)
                np.testing.assert_allclose(ray, sign * np.eye(3)[axis], atol=1.0e-9)

    def test_true_pairs_are_never_ruled_out(self):
        rng = np.random.default_rng(451645)
        # A is heard exactly h after B at an ear moving v*h toward the sound.
        # Include both signs of the intervals and two propagation extremes.
        tested = 0
        for i in range(600):
            speed = [1450.0, 1500.0, 1550.0][i % 3]
            base = 250.0 + 60 * rng.random()
            s = np.array([[0.0, 0.0, 0.0], [base, 0.0, 0.0]])
            points = rng.uniform([-2000, -2000, 10], [2000, 2000, 866], (2, 3))
            if math.dist(*points) < 50:
                continue
            rays = points[None, :, :] - s[:, None, :]
            radii = np.linalg.norm(rays, axis=2)
            rays /= radii[:, :, None]
            delay = [-0.25, 0.0, 0.015][(i // 3) % 3]
            emission = (math.dist(*points) - 20 - abs(delay) * 20) / speed - delay
            intervals = emission + np.diff(radii, axis=1).ravel() / speed
            # Apply up to 4 ms of paired error and a known physical rotation error.
            observed = intervals + rng.uniform(-0.004, 0.004, 2)
            u = align.turn(rays, rng.uniform(-9, 9, 2))
            assert not align.verdict(observed, u)["excluded"][0]
            swapped = align.verdict(-observed, u[:, ::-1])["excluded"]
            self.assertFalse(swapped[1])
            tested += 1
        self.assertGreaterEqual(tested, 590)

    def test_echo_can_break_a_direct_test(self):
        # X is behind B on the same line. An unbudgeted, late first path can
        # exclude a physically possible immediate answer. Restore its 25 ms.
        small = bound.decisions([-0.025, 0], [0, 0], ear=0, speed=0, h=0, error=0)
        self.assertEqual(small[0], "time")
        fixed = bound.decisions([-0.025, 0], [0, 0], ear=0, speed=0, h=0, error=0, late=0.025)
        self.assertEqual(fixed[0], "open")

    def test_ties_remain_open(self):
        # At k=1, each half-spacing is exactly the admissible range.
        self.assertEqual(
            bound.decisions(
                [0.1, 0.1], [90, 90], baseline=310, h=0, angle=0, error=0, speed=0, ear=0
            )[0],
            "open",
        )
        self.assertEqual(
            bound.decisions(
                [0.1, 0.1], [90, 90], baseline=310.01, h=0, angle=0, error=0, speed=0, ear=0
            )[0],
            "angle",
        )
        self.assertEqual(bound.decisions([0, 0], [1, 1]), ("open", "open"))
        self.assertEqual(align.distance_floors(120, 120, 5, 250), None)
        self.assertEqual(align.distance_floors(0, 180, 0, 250), [0.0, 0.0])

    def test_sine_enclosure(self):
        for i in [0, 1, 3, 5000, 10000, 30000, 59000, 81000, 89999, 90000]:
            a, b = verify.sine(i)
            v = math.sin(math.radians(i / 1000))
            self.assertLessEqual(float(a), v + 1e-15)
            self.assertGreaterEqual(float(b), v - 1e-15)
            self.assertLessEqual(b - a, F(2, 10**9))
        self.assertTrue(verify.sine(30000)[0] <= F(1, 2) <= verify.sine(30000)[1])

    def test_calibration_frame_and_matching(self):
        for dev, stamp in [(384, "20191030"), (384, "20191106"), (705, "20191106")]:
            u = transform(dev, stamp, -82)
            np.testing.assert_allclose(u @ u.T, np.eye(3), atol=1.0e-10)
            self.assertAlmostEqual(np.linalg.det(u), 1.0)
        r = np.random.default_rng(7)
        t = np.cumsum(r.integers(6100, 12800, 70))
        v = np.tile(np.array([1.0, 0.0, 0.0]), (len(t), 1))
        x = match((t, v), (t + 200, v))
        self.assertAlmostEqual(x[0], -200 / 16000)
        self.assertIsNone(match((t[:8], v[:8]), (t[:8] + 100, v[:8])))

    def test_corrupted_witness_is_rejected(self):
        gap = [0.012, 0.153]
        theta = [55, 57]
        answer = bound.example(gap, theta)
        self.assertIsNotNone(answer)
        with self.assertRaises(AssertionError):
            bound.check_example(gap, theta, dict(answer, emission=answer["emission"] - 0.001))

    def test_four_channel_full_scale_rejection(self):
        raw = np.zeros((96, 4))
        raw[40, :] = 1.0
        self.assertIsNone(measure.ray(raw, raw, np.ones((6, 3)), 0))

    def test_synthetic_timing_and_angle_witness(self):
        w = twins.find([0.007, 0.18], [55.0, 55.0], 1, True)
        self.assertTrue(w)
        self.assertLessEqual(abs(w["length"] / 1500 - w["emission"]), 0.015 + 1e-9)
        fixed = twins.find([0.007, 0.18], [55.0, 55.0], "far", True)
        self.assertGreater(fixed["length"] / 1500 - abs(fixed["emission"]), 0.015 + 20.3 / 1500)
        for v in (w, fixed):
            verify.positions(dict(gap=[0.007, 0.18], main=[55.0, 55.0]), v)


if __name__ == "__main__":
    unittest.main()
