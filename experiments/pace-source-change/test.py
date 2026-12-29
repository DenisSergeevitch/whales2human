"""Offline regression and boundary checks for check.py."""
import math
from pathlib import Path
import runpy
import unittest

import numpy as np


api = runpy.run_path(str(Path(__file__).with_name("check.py")))
Click, chain = api["Click"], api["chain"]
generate, measure = api["generate"], api["measure"]


class Methods(unittest.TestCase):
    def test_skip(self):
        points = [Click(0., 22., 1), Click(1.5, 22., 1)]
        answer = chain(points, 1., .75)
        self.assertEqual(answer.gaps, (.75,))
        self.assertAlmostEqual(answer.value, 5.5 - 3.)

    def test_level_cut(self):
        one = Click(0., 18., 1)
        self.assertIsNone(chain([one, Click(.75, 27.01, 1)], 1., .75))
        self.assertIsNotNone(chain([one, Click(.75, 27., 1)], 1., .75))

    def test_gap_cut(self):
        one = Click(0., 18., 1)
        self.assertIsNone(chain([one, Click(.299, 18., 1)], 1., .75))
        self.assertIsNone(chain([one, Click(4.01, 18., 1)], 1., .75))

    def test_one_seam(self):
        whole = generate(0, .7725, True, ())
        anchored = tuple(x for x in whole if x.time >= -.75)
        self.assertEqual(len(anchored), 23)
        for rho in [1., .6, .2]:
            answer = chain(anchored, rho, .75)
            self.assertEqual(answer.indices, tuple(range(23)))
            self.assertAlmostEqual(answer.value, 21*5.5 + 10*(rho-.45)
                                   - 200*math.log(1.03)**2)

    def test_first_and_last_phase(self):
        for i in [0, 73]:
            for delta in [False, True]:
                t = generate(i, .7725, delta, ())
                self.assertEqual(api["numbers"](t, 0), (20, 20))
                self.assertEqual(measure(t, 0, 1.), .02956)
                self.assertEqual(measure(t, -16.5, 1.), 0.)
                self.assertEqual(measure(t, -16.5, 1., .5), 0.)

    def test_loss_before_six_pairs(self):
        t = generate(0, .75, False, range(6))
        self.assertTrue(math.isnan(measure(t, 0, 1.)))

    def test_no_coverage(self):
        zero = np.zeros(2)
        self.assertIsNone(api["chances"](zero, np.full(2, np.nan), zero))

    def test_six_lost_over_first_control(self):
        t = generate(73, .75, False, range(6))
        self.assertEqual(api["numbers"](t, -16.5, .5), (20, 14))
        self.assertEqual(api["balance"]([t]), .5)


if __name__ == "__main__":
    unittest.main()
