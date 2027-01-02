"""Run python -I test_audit.py [OUTPUT_DIR] after audit.py."""
import csv
from pathlib import Path
import runpy
import sys
import unittest

import numpy as np

audit = runpy.run_path(str(Path(__file__).with_name('audit.py')))
OUTPUT = Path(sys.argv.pop()) if len(sys.argv) == 2 else None


class AuditTests(unittest.TestCase):
    def test_roles_and_empty_date(self):
        def case(a, b, marks=()):
            return dict(key=f'A:{a}/B:{a+1}', reference_key=f'A:{b}/B:{b+1}',
                        intervening=marks, starts=[10])

        cases = [case(10, 2), case(20, 10), case(30, 4, [10]),
                 case(40, 6, [11]), case(50, 8)]
        units = list(audit['inventory'](cases, np.array([1, 1, 2, 2, 3])))
        self.assertEqual([r['pair'] for _, r in units][:5], ['2/3', '4/5', '6/7', '8/9', '10/11'])
        self.assertEqual(units[4][0], (0, 1, 2, 3))
        self.assertFalse(units[4][1]['available'])
        self.assertTrue(units[0][1]['available'])
        self.assertEqual(units[3][0], units[-1][0])

    def test_ties_and_threshold(self):
        eps = audit['EPS']
        scores = np.array([[eps, 3, 0], [eps/2, 2, -1], [1, 2, -1]])
        low, pair, n, status = audit['summarize'](scores, ['a', 'b', 'c'], np.array([1, 1, eps]))
        np.testing.assert_array_equal(low, [eps/2, 2, -1])
        self.assertEqual(pair.tolist(), ['a', 'b', 'b'])
        self.assertEqual(n.tolist(), [2, 0, 3])
        self.assertEqual(status.tolist(), ['fragile', 'survives', 'nonpositive'])

    @unittest.skipUnless(OUTPUT, 'Supply output directory for integration checks')
    def test_outputs(self):
        def read(name):
            with (OUTPUT/name).open(newline='') as stream:
                return list(csv.DictReader(stream))

        inventory = read('deletions.csv')
        details = read('2729.csv')
        self.assertEqual([r['pair'] for r in details[1:]], [r['pair'] for r in inventory])
        ids = []
        for batch in range(1, 11):
            rows = read(f'batch-{batch:02d}.csv')
            self.assertEqual(len(rows), 2000)
            ids.extend(int(r['global_id']) for r in rows)
            if batch == 2:
                target = rows[728]
        self.assertEqual(ids, list(range(1, 20001)))
        for mode in ('fixed', 'refit'):
            values = []
            for row in details:
                if not row[mode+'_gain']:
                    continue
                value = float(row[mode+'_gain'])
                self.assertAlmostEqual(value, sum(float(row[mode+'_'+d])
                                                  for d in ('078', '090', '091'))/3)
                if row['pair'] == 'original':
                    self.assertAlmostEqual(value, float(target['original_gain']))
                else:
                    values.append(value)
            self.assertEqual(min(values), float(target[mode+'_min']))
            self.assertEqual(sum(v <= audit['EPS'] for v in values), int(target[mode+'_n']))


if __name__ == '__main__':
    unittest.main()
