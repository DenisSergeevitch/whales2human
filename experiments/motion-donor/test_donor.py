"""Run with python -I test_donor.py paired_rowreset.py path-check/results INPUT_DIR."""
from pathlib import Path
import runpy
import sys
import unittest

import numpy as np

audit = runpy.run_path(str(Path(__file__).with_name('run.py')))


class TestDonor(unittest.TestCase):
    def test_planted(self):
        dates = np.array(list('abbccb'))
        motion = np.zeros((6, 4))
        motion[:, 3] = [0, 1, -1, 2, 2, 3]
        x = np.arange(60).reshape(6, 10)
        variants, records = audit['donors'](dates, motion, x)
        self.assertEqual([(r['near_index'], r['far_index']) for r in records[:2]],
                         [(1, 5), (3, 3)])
        self.assertEqual(records[0]['far_distance_sq'], 9)
        np.testing.assert_array_equal(variants['near'][0], (x[1]+x[3])/2)
        np.testing.assert_array_equal(variants['far'][0], (x[5]+x[3])/2)
        np.testing.assert_array_equal(variants['mean'][0],
                                      (x[[1, 2, 5]].mean(0)+x[[3, 4]].mean(0))/2)

    def test_recovery_and_invariance(self):
        parent = audit['load'](code)
        motion, data = audit['recover'](parent, root)
        dates, x = data[1:3]
        np.testing.assert_array_equal(abs(motion), data[3][:, [1, 0, 4, 3]])
        variants, records = audit['donors'](dates, motion, x)
        self.assertEqual(len(records), 136)
        for r in records:
            for key in ('near_index', 'far_index'):
                self.assertNotEqual(dates[r['index']], dates[r[key]])
                self.assertEqual(dates[r[key]], r['source_date'])
        forecast = audit['forecast']
        for n in range(1, 11):
            table = results/f'batch-{n:02d}.csv'
            audit['batch'](parent, data, n, variants, table)
            ref, _ = forecast(parent, data, n, dict(variants, identity=x))
            np.testing.assert_array_equal(ref['identity'], ref['authentic'])
            for test in parent['groups'](dates).values():
                changed = list(data)
                for k in (2, 8):
                    changed[k] = data[k].copy()
                    changed[k][test] += 1000
                substitutes, _ = audit['donors'](dates, motion, changed[2])
                altered, _ = forecast(parent, changed, n, substitutes)
                for key in variants:
                    np.testing.assert_array_equal(substitutes[key][test], variants[key][test])
                    np.testing.assert_array_equal(altered[key][test], ref[key][test])


if __name__ == '__main__':
    code, results, root = map(Path, sys.argv[1:])
    unittest.main(argv=sys.argv[:1])
