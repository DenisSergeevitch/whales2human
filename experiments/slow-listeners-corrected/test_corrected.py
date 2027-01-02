"""Unit tests on made-up numbers for the turn, the case match, the 15 degree line and the stage A stop."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corrected as c


class Map(unittest.TestCase):
    def test_turn_and_inverse(self):
        T_c = np.array([[1.0, 0.2, 0.0], [0.0, 1.1, 0.3], [0.1, -0.2, 0.9]])
        T_e = np.array([[0.8, -0.4, 0.2], [0.3, 0.7, 0.1], [-0.2, 0.2, 1.2]])
        s = np.array([0.2, -0.1, 0.4])
        v_c = s @ T_c.T
        v_e = s @ T_e.T
        got = c.map_direction(v_c, T_c, T_e)
        self.assertTrue(np.allclose(got, v_e))
        self.assertTrue(np.allclose(c.map_direction(got, T_e, T_c), v_c))
        self.assertTrue(np.allclose(c.map_direction(v_e, T_e, T_e), v_e))

    def test_reflection(self):
        mirror = np.diag([1.0, -1.0, 1.0])
        self.assertLess(np.linalg.det(mirror), 0)
        v = np.array([0.3, 0.4, -0.5])
        got = c.map_direction(v, np.eye(3), mirror)
        self.assertTrue(np.allclose(got, v @ mirror.T))
        self.assertTrue(np.allclose(c.map_direction(got, mirror, np.eye(3)), v))


class Match(unittest.TestCase):
    def test_boundary_and_wrap(self):
        self.assertTrue(c.same_bout(0.5, 10.0, 14.0))
        self.assertTrue(c.same_bout(-0.5, 10.0, 6.0))
        self.assertFalse(c.same_bout(0.5 + 1e-9, 0.0, 0.0))
        self.assertFalse(c.same_bout(0.0, 0.0, 4.0 + 1e-9))
        self.assertTrue(c.same_bout(0.0, 359.0, 1.0))
        self.assertFalse(c.same_bout(0.0, 0.0, 180.0))
        self.assertEqual(c.angular_distance(0.0, 180.0), 180.0)

    def test_greedy_closer_time_wins(self):
        cands = [
            (0.4, 1.0, "s", 10.0, 10.4, 0, 0),
            (0.1, 3.0, "s", 20.0, 20.1, 1, 0),
        ]
        self.assertEqual(c.greedy(cands), [(1, 0)])

    def test_one_rebuilt_cannot_take_two_published(self):
        cands = [
            (0.1, 0.0, "s", 1.0, 1.1, 0, 0),
            (0.2, 0.0, "s", 2.0, 1.1, 1, 0),
            (0.2, 0.0, "s", 2.0, 2.2, 1, 1),
        ]
        self.assertEqual(c.greedy(cands), [(0, 0), (1, 1)])

    def test_beginnings_use_the_rounded_begin(self):
        kept = (5, 5.0, 0.01, 0.0, 12.0, 0.9)
        self.assertEqual(c.beginnings_of([(59.996, 80.0, *kept)], 200), [0])
        self.assertEqual(c.beginnings_of([(59.994, 80.0, *kept)], 200), [])
        self.assertEqual(c.beginnings_of([(100.0, 120.0, *kept), (190.0, 210.0, *kept)], 400), [0])
        self.assertEqual(c.beginnings_of([(100.0, 120.0, *kept), (190.02, 210.0, *kept)], 400), [0, 1])


class Line(unittest.TestCase):
    def test_fifteen_degrees_at_the_boundary(self):
        self.assertFalse(c.beyond_line(15, 0))
        self.assertFalse(c.beyond_line(-15, 0))
        self.assertFalse(c.beyond_line(345, 0))
        self.assertTrue(c.beyond_line(15.01, 0))
        self.assertTrue(c.beyond_line(180, 0))
        self.assertTrue(c.crosses(15, 15.01))
        self.assertFalse(c.crosses(15, 15))
        self.assertFalse(c.crosses(15.01, 20))
        self.assertTrue(c.crosses(14, 16))

    def test_angle_just_over_fifteen(self):
        ua = np.array([1.0, 0.0, 0.0])
        on_line = np.array([np.cos(np.radians(15.0)), np.sin(np.radians(15.0)), 0.0])
        ang = c.angle_deg(ua, c.map_unit(on_line, np.eye(3)))
        self.assertLess(abs(ang - 15.0), 1e-8)
        over = np.array([np.cos(np.radians(15.01)), np.sin(np.radians(15.01)), 0.0])
        self.assertGreater(c.angle_deg(ua, over), 15.0)


class Median(unittest.TestCase):
    def test_component_wise_then_normalise(self):
        u = np.array([[1.0, 0.0, 0.0], [1.0, 0.2, 0.0], [1.0, -0.2, 0.0]])
        self.assertTrue(np.allclose(c.median_unit(u), [1.0, 0.0, 0.0]))
        self.assertIsNone(c.median_unit(np.zeros((3, 3))))
        self.assertIsNone(c.median_unit(np.zeros((0, 3))))


class Loss(unittest.TestCase):
    def test_first_class_that_holds(self):
        t = np.array([10.0, 11.0])
        az = np.array([0.0, 10.0])
        self.assertEqual(c.bout_loss(50, 60, 0, t, az), "no clicks in the window")
        self.assertEqual(c.bout_loss(10, 12, 90, t, az), "none within 6°")
        self.assertEqual(c.bout_loss(10, 12, 3, t, az), "the screen")


class Stop(unittest.TestCase):
    def test_constants(self):
        self.assertEqual(c.FLOOR_CASES["2022+2024"], (943, 1047))
        self.assertEqual(c.FLOOR_CASES["2023"], (476, 559))
        self.assertEqual(c.FLOOR_SCORE["2022+2024"], (-0.010, 0.015))
        self.assertEqual(c.FLOOR_SCORE["2023"], (-0.011, 0.020))

    def test_floors_at_the_boundary(self):
        self.assertTrue(c.floors_pass(943, 476, -0.010, -0.011))
        self.assertTrue(c.floors_pass(1047, 559, -0.010 + 0.015, -0.011 - 0.020))
        self.assertFalse(c.floors_pass(942, 476, -0.010, -0.011))
        self.assertFalse(c.floors_pass(943, 475, -0.010, -0.011))
        self.assertFalse(c.floors_pass(943, 476, -0.010 + 0.015 + 1e-6, -0.011))
        self.assertFalse(c.floors_pass(943, 476, -0.010, -0.011 + 0.020 + 1e-6))

    def test_stop_when_stage_a_fails(self):
        called = []
        with self.assertRaises(SystemExit) as caught:
            c.commit_outputs(False, lambda: called.append(1))
        self.assertEqual(caught.exception.code, 2)
        self.assertEqual(called, [])

    def test_pass_writes(self):
        called = []
        c.commit_outputs(True, lambda: called.append(1))
        self.assertEqual(called, [1])


class AfterTheReview(unittest.TestCase):
    def test_the_line_takes_an_array_of_bearings(self):
        got = c.beyond_line(np.array([15.0, -15.0, 15.01, 345.0, 180.0, 0.0]), 0.0)
        self.assertEqual(got.tolist(), [False, False, True, False, True, False])

    def test_a_value_stored_on_a_gate_under_both_readings(self):
        import tempfile
        import pyarrow as pa
        import pyarrow.parquet as pq

        f4 = lambda v: pa.array(np.array(v, dtype="f4"))
        table = pa.table({
            "recording": pa.array(["20220101T000000Z"] * 3),
            "second": pa.array([1.0, 2.0, 3.0]),
            "loud": f4([11.8, 11.9, 11.7]), "low": f4([0.55, 0.56, 0.54]), "alike": f4([0.40, 0.41, 0.39]),
            "x": f4([1, 0, 0]), "y": f4([0, 1, 0]), "up": f4([0, 0, 1]),
            "echo": pa.array([False, False, False]),
        })
        kept = c.TIES
        try:
            with tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / "made-up.parquet"
                pq.write_table(table, path)
                c.TIES = "admit"
                got = c.load_year(path)["20220101T000000Z"]
                self.assertEqual((got["loud"] > 11.8).tolist(), [True, True, False])
                self.assertEqual((got["alike"] > 0.4).tolist(), [True, True, False])
                self.assertEqual((got["low"] > 0.55).tolist(), [True, True, False])
                c.TIES = "reject"
                got = c.load_year(path)["20220101T000000Z"]
                self.assertEqual((got["loud"] > 11.8).tolist(), [False, True, False])
                self.assertEqual((got["alike"] > 0.4).tolist(), [False, True, False])
                self.assertEqual((got["low"] > 0.55).tolist(), [False, True, False])
        finally:
            c.TIES = kept

    def test_read_and_onset_write_nothing_after_a_failed_check(self):
        import tempfile

        kept = c.prepare, c.compute, c.stage_a_summary
        c.prepare = lambda data: {}
        c.compute = lambda blob, which, data: []
        c.stage_a_summary = lambda results, blob: (False, "stage A: FAIL\n", {})
        try:
            with tempfile.TemporaryDirectory() as folder:
                out = Path(folder)
                for argv in (["corrected.py", "read", "DATA", str(out / "reading.txt"), str(out / "cases.csv")],
                             ["corrected.py", "onset", "DATA", str(out / "onset.txt")]):
                    with self.assertRaises(SystemExit) as caught:
                        c.main(argv)
                    self.assertEqual(caught.exception.code, 2)
                self.assertEqual(list(out.iterdir()), [])
                self.assertEqual(c.main(["corrected.py", "check", "DATA", str(out / "check.txt")]), 0)
                self.assertEqual((out / "check.txt").read_text(), "stage A: FAIL\n")
        finally:
            c.prepare, c.compute, c.stage_a_summary = kept


if __name__ == "__main__":
    unittest.main()
