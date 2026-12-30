"""Focused regression checks for window definitions, membership and shifts."""
import csv
from math import isclose
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from estimate import assess
from rebuild import arrows, change, directions, in_cone, pace
from recount import summary, support


class PaceTests(unittest.TestCase):
    def test_repeat_uses_immediately_preceding_mark(self):
        t = np.array([0., .10, .20, .33, .44])
        v = arrows(np.zeros(len(t)), np.zeros(len(t)))
        np.testing.assert_allclose(in_cone(t, v, v[0]), [0, .33])

    def test_out_of_cone_and_exact_boundary(self):
        b = np.array([0., 2.99, 3., -3.01])
        v = arrows(b, np.zeros(4))
        np.testing.assert_array_equal(in_cone(np.arange(4.), v, v[0]), [0., 1.])

    def test_eight_regular_gaps_required(self):
        self.assertIsNone(pace(np.arange(8.)/2))
        self.assertEqual(pace(np.arange(9.)/2), .5)
        self.assertIsNone(pace(np.arange(12.)*2))

    def test_file_edge_and_jump(self):
        t = np.arange(0.,15.,.5)
        v = arrows(t*0, t*0)
        self.assertEqual(change(t, v, v[0], -.01, .5, 1), ('edge', None))
        self.assertEqual(change(t, v, v[0], 0., .5, 1), ('ok',0.))
        self.assertEqual(change(t, v, v[0], 0., .8, 1)[0], 'jump')
        self.assertEqual(change(t, v, v[0], 11., .5, -1)[0], 'sparse')

    def test_two_log_changes_cancel_middle(self):
        t = np.r_[np.arange(0.,15.,.6), np.arange(32.,47.,.6)]
        v = arrows(t*0, t*0)
        early = change(t, v, v[0], 0., .5, 1)
        late = change(t, v, v[0], 32., .5, -1)
        self.assertLess(early[1], 0)
        self.assertGreater(late[1], 0)
        self.assertAlmostEqual(early[1]+late[1], 0.)

    def test_listener_separation(self):
        t = np.arange(0.,15.,.5)
        v = arrows(t*0, t*0)
        self.assertEqual(len(list(directions(t,v,15.,14.9,0.))), 0)
        self.assertEqual(len(list(directions(t,v,15.,15.,0.))), 1)

    def test_two_directions_cannot_make_one_complete_pair(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)/'support.csv'
            with path.open('w', newline='') as f:
                csv.writer(f).writerows([
                    'encounter row_line direction earlier later X Y'.split(),
                    ['e', 2, 1, 'sparse','ok','',.1],
                    ['e', 2, 2, 'ok','sparse',.1,'']])
            counts, starts, paired = support(path)
            self.assertEqual(counts,(1,1,0))
            self.assertEqual(starts,(1,1,1,0))
            self.assertFalse(paired)

    def test_shift_reference_pools_cases(self):
        cells = np.asarray([[[.2,1], [.1,1]], [[.2,2],[.2,1]], [[0.,1],[.1,1]]])
        s = assess(cells,['a','b'])
        self.assertAlmostEqual(s['ref'],(.2/3+.3/2)/2)
        self.assertAlmostEqual(s['left']['a'],.1-.15)

    def test_release(self):
        counts, starts, values = summary()
        self.assertEqual(counts,(97,96,68))
        self.assertEqual(starts,(69,69,56,53))
        self.assertTrue(isclose(values[2][2],.0285871479388,abs_tol=1e-11))
        self.assertEqual(values[2][-1],123)


if __name__ == '__main__':
    unittest.main()
