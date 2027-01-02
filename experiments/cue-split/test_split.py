"""Run with the same four arguments as run.py after generating the tables."""
import csv
from pathlib import Path
import runpy
import sys
import unittest

import numpy as np

audit = runpy.run_path(str(Path(__file__).with_name('run.py')))
check = audit['check']


class SplitTests(unittest.TestCase):
    def test_effects(self):
        bits = (np.arange(8)[:, None] >> np.arange(3)) & 1
        additive = bits @ [3, -4, 2]
        pair = 6*bits[:, 0]*bits[:, 2]
        triple = 9*bits.prod(axis=1)
        shapley = audit['shapley']
        check(shapley(10+additive), [3, -4, 2])
        check(shapley(pair), [3, 0, 3])
        check(shapley(triple), [3, 3, 3])
        check(shapley(np.ones(8)), [0, 0, 0])

    def test_donor_pairing(self):
        c, r, w = np.array([[10, 20, 30], [2, 4, 8], [1, .5, .25]])[:, :, None]
        masks = audit['hybrids'](c, r, w, np.array([[1, 2], [0, 2], [0, 1]]))
        check([masks[i][0, 0] for i in range(8)],
              [23, 8, 24.25, 9.25, 19, 4, 23, 8])

    def test_held_outcomes(self):
        donor, parent, data, masks, _ = audit['prepare'](*paths[:3])
        forecast = donor['forecast']
        original, _ = forecast(parent, data, 2, masks)
        for test in parent['groups'](data[1]).values():
            changed = list(data)
            changed[8] = data[8].copy()
            changed[8][test] += 100
            altered, _ = forecast(parent, changed, 2, masks)
            for key in original:
                np.testing.assert_array_equal(original[key][test], altered[key][test])

    def test_tables(self):
        script, _, _, out = paths
        for n in range(1, 11):
            name = f'batch-{n:02}.csv'
            with (out/name).open() as stream, (script.parent/'results'/name).open() as ref:
                rows, originals = list(csv.DictReader(stream)), list(csv.DictReader(ref))
            self.assertEqual(len(rows), 2000)
            for row, prior in zip(rows, originals, strict=True):
                for key in ('global_id', 'support', 'parent_verdict'):
                    self.assertEqual(row[key], prior[key])
                for k, target in [('g0', 'near_gain'), ('g7', 'authentic_gain')]:
                    self.assertAlmostEqual(float(row[k]), float(prior[target]), delta=1e-10)
                for suffix in ('', '_078', '_090', '_091'):
                    total = sum(float(row[k+suffix]) for k in audit['FACTORS'])
                    self.assertAlmostEqual(total, float(prior['advantage'+suffix]), delta=1e-10)
            if n == 2:
                focal = rows[728]
                self.assertEqual(focal['global_id'], '2729')
                for key in ('dominates', 'dominates_without_078', 'all_c_positive'):
                    self.assertEqual(focal[key], 'True')
        with (out/'omit-2729.csv').open() as stream:
            omitted, = csv.DictReader(stream)
        self.assertEqual(omitted['all_c_positive'], 'False')
        check(float(omitted['g7'])-float(omitted['g0']), .000901913925110523)


if __name__ == '__main__':
    paths = list(map(Path, sys.argv[1:]))
    unittest.main(argv=sys.argv[:1])
