"""Made-up numbers for the bearing turn, the stable bouts, and the stop rule. No release is read."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np

import grid
import slow


def clicks(bearing, n=8, gap=6.0, start=100.0):
    t = start + np.arange(n) * gap
    az = np.full(n, bearing)
    snr = np.full(n, 20.0)
    low = np.full(n, 0.9)
    return t, az, snr, low


class Turn(unittest.TestCase):
    def test_wrap(self):
        self.assertEqual(grid.turn(180), -180)
        self.assertEqual(grid.turn(-180), -180)
        self.assertEqual(grid.turn(0), 0)
        self.assertEqual(grid.turn(179.5), 179.5)
        self.assertAlmostEqual(float(grid.turn(179.5 + 1)), -179.5)
        self.assertAlmostEqual(float(grid.turn(-179.5 - 1)), 179.5)
        got = grid.turn(np.array([180.0, -180.0, 10.0]))
        self.assertTrue(np.allclose(got, [-180.0, -180.0, 10.0]))

    def test_turn_matches_slow(self):
        x = np.array([-180.0, -90.0, 0.0, 176.0, 179.0])
        self.assertTrue(np.allclose(grid.turn(x), slow.turn(x)))


def built(bearing, c):
    """(begin, bearing) of the bouts that build, the function of the run, makes of one made-up recording."""
    t, az, snr, low = clicks(bearing)
    R, B, L = grid.build({"R": {"X.20220101T000000Z": 1800}, "clicks": {"X.20220101T000000Z": (t, az, snr, low)}}, c)
    return [(v["begin"], v["bearing"]) for v in B.get("X.20220101T000000Z", [])]


class ShiftedBouts(unittest.TestCase):
    def test_an_unknown_reading_of_the_beginning_stops(self):
        grid.BEGIN = "round"
        try:
            with self.assertRaises(SystemExit):
                built(10.0, 0)
        finally:
            grid.BEGIN = "full"

    def test_four_degrees_turns_the_bearing(self):
        a, b = built(10.0, 0), built(10.0, 4)
        self.assertEqual(len(a), 1)
        self.assertEqual(len(b), 1)
        self.assertEqual(a[0][0], b[0][0])
        self.assertAlmostEqual(b[0][1], float(grid.turn(a[0][1] + 4)))

    def test_four_degrees_across_the_cut(self):
        a, b = built(178.0, 0), built(178.0, 4)
        self.assertEqual(len(a), 1)
        self.assertEqual(len(b), 1)
        self.assertEqual(a[0][0], b[0][0])
        self.assertAlmostEqual(b[0][1], float(grid.turn(a[0][1] + 4)))
        self.assertAlmostEqual(b[0][1], -178.0)


class Stable(unittest.TestCase):
    def test_a_bout_missing_at_one_start_is_not_stable(self):
        name = "rec"
        b0 = {name: [dict(begin=b) for b in (100.0, 200.0, 300.0)]}
        others = []
        for i in range(15):
            begins = [100.0, 200.0, 300.0]
            if i == 3:
                begins = [100.0, 300.0]
            if i == 7:
                begins = [100.4, 200.4, 300.4]
            others.append({name: [dict(begin=b) for b in begins]})
        kept, total = grid.stable_keys(b0, others)
        self.assertEqual(total, 3)
        self.assertEqual(sorted(begin for _, begin in kept), [100.0, 300.0])

    def test_just_over_half_a_second_does_not_count(self):
        name = "rec"
        b0 = {name: [dict(begin=100.0)]}
        others = []
        for i in range(15):
            begin = 100.5 if i else 100.6
            others.append({name: [dict(begin=begin)]})
        kept, _ = grid.stable_keys(b0, others)
        self.assertEqual(kept, [])


class Restriction(unittest.TestCase):
    def test_the_beginning_rule_is_not_reopened(self):
        name = "AMAR511.20220101T120000Z"
        R = {name: 1000}
        B = {name: [
            dict(begin=100.0, bearing=0.0, snr=20.0),
            dict(begin=150.0, bearing=0.0, snr=20.0),
            dict(begin=250.0, bearing=0.0, snr=20.0),
        ]}
        full = [v["begin"] for _, v in slow.beginnings(R, B, slow.WINDOW)]
        self.assertEqual(full, [100.0, 250.0])
        kept = grid.restricted_bouts(R, B, {(name, 100.0)})
        self.assertEqual([v["begin"] for rows in kept.values() for v in rows], [100.0])
        # Dropping the bout at 100 s would make the bout at 150 s a beginning. The restriction must not.
        promoted = [v["begin"] for _, v in slow.beginnings(R, {name: B[name][1:]}, slow.WINDOW)]
        self.assertIn(150.0, promoted)
        self.assertNotIn(150.0, [v["begin"] for rows in kept.values() for v in rows])


class Stop(unittest.TestCase):
    def test_one_percent_exactly_does_not_stop(self):
        self.assertFalse(grid.shift_fails(10, 1000))
        self.assertFalse(grid.shift_fails(1, 100))
        self.assertTrue(grid.shift_fails(11, 1000))
        self.assertTrue(grid.shift_fails(2, 100))

    def test_known_answer_stops_on_a_wrong_figure(self):
        self.assertFalse(grid.known_fails(755, 528, 1078, -0.010745, -0.7293, 0.1451, ("earlier", "2022+2024")))
        self.assertTrue(grid.known_fails(754, 528, 1078, -0.010745, -0.7293, 0.1451, ("earlier", "2022+2024")))
        self.assertTrue(grid.known_fails(755, 528, 1078, -0.010746, -0.7293, 0.1451, ("earlier", "2022+2024")))
        self.assertFalse(grid.published_h2_fails(-0.6622, 0.2029, "2022+2024"))
        self.assertTrue(grid.published_h2_fails(-0.6623, 0.2029, "2022+2024"))

    def test_readings_on_made_up_numbers(self):
        self.assertEqual(grid.reading_size(True, True, True), "of the size of a grid accident")
        self.assertEqual(grid.reading_size(False, False, True), "larger than a grid accident")
        self.assertEqual(grid.reading_size(True, False, True), "mixed")
        self.assertEqual(grid.reading_size(True, True, False), "mixed")
        self.assertEqual(grid.reading_spread(0.0201), "wider than 0.02")
        self.assertEqual(grid.reading_spread(0.0199), "under 0.02")
        self.assertEqual(grid.reading_spread(0.02), "equal to 0.02")
        self.assertEqual(grid.median([1, 2, 3, 4]), 2.5)
        self.assertEqual(grid.median([1, 2, 3]), 2)


if __name__ == "__main__":
    unittest.main()
