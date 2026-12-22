"""Synthetic checks for the recipient-clock analysis. No research files needed."""
import io
import unittest
from contextlib import redirect_stdout
from fractions import Fraction

import join_advance as j
import numpy as np


def call(i, start, wearer=True, duration=100):
    return j.Call(i, "999x", "test", "1" if wearer else "2", str(float(wearer)), 2,
                  (start*j.MS, (start+duration)*j.MS), (start+duration)*j.MS, True)


def steps(end, cue=4600, gap=400, unsafe=(), sensor=lambda t: (0., 0., 0.)):
    rows = [call(2, 0), call(3, 3000), call(4, end), call(5, cue, False, gap)]
    with redirect_stdout(io.StringIO()):
        return j.flatten(j.windows(rows, unsafe, sensor, {}, None))


class ClockTest(unittest.TestCase):
    def test_edges_and_deadline(self):
        self.assertFalse(steps(4199))
        self.assertTrue(steps(4200)[0].event)
        self.assertTrue(steps(5799)[-1].event)
        self.assertFalse(any(s.event for s in steps(5800)))
        self.assertEqual([s.t//j.MS for s in steps(5000)], [4200, 4400, 4600, 4800, 5000])
        self.assertTrue(steps(5000, 4200)[-1].cues)
        self.assertFalse(steps(5000, 4199)[-1].cues)
        self.assertTrue(steps(5000, 4600)[-2].cues)
        self.assertFalse(steps(5000, 4601)[-2].cues)

    def test_prearrival_inputs_and_exclusions(self):
        early, late = steps(5000), steps(6800)
        for s, t in zip(early, late):
            self.assertEqual((s.history, s.cues, s.second), (t.history, t.cues, t.second))
        self.assertNotEqual(early[-1].event, late[len(early)-1].event)
        self.assertFalse(steps(5000, unsafe={5}))
        self.assertFalse(steps(5000, sensor=lambda t: None if t == 4800*j.MS else (0.,)*3))
        self.assertTrue(steps(5000, gap=385)[-1].second)
        self.assertFalse(steps(5000, gap=386)[-1].second)
        self.assertFalse(steps(5000, gap=14)[-1].second)

    def test_pulse_grid(self):
        raw = [{}, {}, {}, {"IPI1": "3.3", "IPI2": "3.4"}]
        q = call(5, 4600, False)
        self.assertTrue(j.contrast(q, Fraction(3), raw))
        self.assertFalse(j.contrast(q, Fraction(32, 10), raw))
        raw[-1]["IPI2"] = "65535"
        self.assertFalse(j.contrast(q, Fraction(3), raw))

    def test_direct_clock_rotation(self):
        b = j.Block(3100*j.MS, 5900*j.MS, [4600*j.MS, 5700*j.MS], steps(5000))
        width = b.right-b.left
        shifts = np.random.default_rng(j.SEED).integers(0, width, 999)
        direct = [[any(s.t-4*j.BIN <= (q+v-b.left) % width+b.left <= s.t-j.BIN
                       for q in b.starts) for v in shifts] for s in b.steps]
        np.testing.assert_array_equal(j.rotate(b, np.random.default_rng(j.SEED)), direct)
        b.left = 4100*j.MS
        with self.assertRaises(ValueError):
            j.rotate(b, np.random.default_rng(j.SEED))

    def test_update_constrained(self):
        self.assertIsNone(j.train(steps(5800), 13))
        self.assertGreater(j.train(steps(5000)+steps(5800, 5700), 13)[-1], 0)
        self.assertEqual(j.train(steps(5000, 5700)+steps(5800, 4800), 13)[-1], 0)
