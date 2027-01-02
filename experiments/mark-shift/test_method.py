"""Synthetic cue, control and denominator checks, without field data."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check as c


class CueTest(unittest.TestCase):
    def test_half_frame_mark(self):
        t = 60000.5 / c.FS
        x = np.zeros(c.FS)
        x[60001] = 0.5
        cue = c.ipi.click(x, c.FS, t)
        self.assertEqual(c.peak_frame(cue, t), 60001)
        held = c.click_at_peak(x, t, 60001)
        np.testing.assert_array_equal(held["ac"], cue["ac"])

    def test_force_peak_outside_shifted_search(self):
        x = np.zeros(c.FS)
        x[59800], x[60100] = 0.7, 0.2
        x.flags.writeable = False
        free = c.ipi.click(x, c.FS, .501)
        held = c.click_at_peak(x, .501, 59800)
        self.assertGreater(round(free["time"] * c.FS), 60000)
        self.assertEqual(round(held["time"] * c.FS), 59800)

    def test_zero_and_other_marks(self):
        x = np.random.default_rng(53).normal(0, .0001, c.FS)
        for i in (24000, 60000, 96000):
            x[i:i+1600:400] = [.4, .25, .2, .1]
        marks = [.2, .5, .8]
        cues = [c.ipi.click(x, c.FS, t) for t in marks]
        for t in (.499, .5, .501):
            full, res = c.ipi.measure(x, c.FS, [.2, t, .8], 3)
            cached = c.recalc(cues, 1, c.ipi.click(x, c.FS, t))
            self.assertEqual(cached, (c.reading(full, res, 1), res["ipi"], res["conf"]))
            self.assertIsNotNone(cached[0])
        self.assertTrue(all("ipi" not in v for v in cues))

    def test_missing(self):
        self.assertEqual(c.transition({"base": (3,), "held": (None,)}, "held"), "lost")
        self.assertEqual(c.transition({"base": (None,), "normal": (3,)}, "normal"), "gained")
        self.assertEqual(c.transition({"base": (None,), "normal": (None,)}, "normal"), "absent")
        self.assertIsNone(c.reading([{"ipi": .003}], {"ipi": None}, 0))

    def test_equal_weight(self):
        a = dict(base=(3,), normal=(3.1,), held=(3,), coda="a")
        b = dict(base=(3,), normal=(3,), held=(3,), coda="b")
        self.assertEqual(c.summary([a, a, a, b])["rates"], [.5, 0, .5])


if __name__ == "__main__":
    unittest.main()
