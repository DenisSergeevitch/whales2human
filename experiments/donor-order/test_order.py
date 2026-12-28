"""Run with python -I test_order.py OUTPUT_DIR after run.py."""
from pathlib import Path
import runpy
import sys
import unittest

import numpy as np

audit = runpy.run_path(str(Path(__file__).with_name('run.py')))
output = Path(sys.argv.pop(1)) if len(sys.argv) > 1 else None


class OrderTests(unittest.TestCase):
    def test_cancellation(self):
        scores = audit['contrasts'](dict(authentic=0., near=-2., far=2., F=0.), abs)
        self.assertEqual(scores['L'], 2.)
        self.assertEqual(scores['P'], 0.)

    def test_identical(self):
        scores = audit['contrasts'](dict(authentic=1., near=-3., far=-3., F=-3.), abs)
        self.assertEqual(set(scores.values()), {2.})

    def test_rank(self):
        rows = [dict(source_date=d, near_distance_sq=s)
                for d, s in [('091', '2'), ('078', '10'), ('090', '2')]]
        self.assertEqual([r['source_date'] for r in sorted(rows, key=audit['rank'])],
                         ['090', '091', '078'])

    def test_omit_only_third(self):
        groups = {'078': [0, 1, 2], '090': [3], '091': [4]}
        values = np.array([1., 3., 20., 4., 6.])[:, None]
        cols = audit['summarize'](dict.fromkeys('FPL', values), groups)
        for key in 'FPL':
            self.assertEqual(cols[key][0], 6.)
            self.assertEqual(cols['omit_'+key][0], 4.)

    @unittest.skipIf(output is None, 'provide output directory for replay checks')
    def test_saved(self):
        rows = []
        for n in range(1, 11):
            batch = audit['read'](output/f'batch-{n:02}.csv')
            self.assertEqual(len(batch), 2000)
            rows.extend(batch)
        self.assertEqual([int(r['global_id']) for r in rows], list(range(1, 20001)))
        for row in rows:
            daily = sorted(float(row['L_'+d]) for d in audit['DAYS'])
            loss = float(row['L'])
            self.assertAlmostEqual(loss, sum(daily)/3)
            self.assertAlmostEqual(loss, (float(row['near'])+float(row['far']))/2)
            self.assertAlmostEqual(float(row['worst_two']), sum(daily[:2])/2)
            self.assertGreaterEqual(loss+audit['EPS'], float(row['P']))
        endpoint, = audit['read'](output/'omit-2729.csv')
        for key, value in rows[2728].items():
            self.assertEqual(endpoint[key], value)
        # Post-run regression values, in metres.
        keys = 'F P L near far omit_F omit_P omit_L'.split()
        np.testing.assert_allclose([float(endpoint[k]) for k in keys],
                                   [.026994172325, .025880968650, .031565380742,
                                    .040707011176, .022423750308, -.001241051084,
                                    -.002910856596, .005177588637], atol=1e-10, rtol=0)


if __name__ == '__main__':
    unittest.main()
