"""python -I test_loss.py [PATH/paired_rowreset.py OUTPUT_DIR]"""
import csv
from pathlib import Path
import runpy
import sys
import unittest

import numpy as np

audit = runpy.run_path(str(Path(__file__).with_name('run.py')))
slopes = audit['slopes']
args = sys.argv[1:]


class LossTests(unittest.TestCase):
    def test_equal_dates_lower_tie(self):
        dates = np.array([1]*41 + [2])
        y = np.array([9.]*41 + [-2.])[:, None]
        np.testing.assert_equal(slopes(dates, np.ones(42), y), [-2.])
        np.testing.assert_equal(slopes(dates, np.zeros(42), y), [0.])

    def test_loss_at_every_knot(self):
        dates = np.array([1, 1, 2, 2, 2])
        z = np.array([0., -2., 1., -3., 2.])
        y = np.array([100., -2., 3., 6., 8.])
        beta = slopes(dates, z, y[:, None])[0]

        def loss(b):
            errors = abs(y - b*z)
            return errors[:2].mean() + errors[2:].mean()

        self.assertEqual(loss(beta), min(loss(a/b) for a, b in zip(y, z) if b))

    def test_high_residual(self):
        dates = np.array([1, 1, 2, 2])
        y = np.array([1., 1., 1., 101.])
        self.assertEqual(slopes(dates, np.ones(4), y[:, None])[0], 1.)
        self.assertEqual(y.mean(), 26.)  # least squares with unit predictor

    def test_planted_and_floor(self):
        dates = np.repeat([1, 2, 3], 2)
        z = np.ones((6, 1))
        audit['plants'](dates, z)
        y = -np.ones((6, 20))
        pred = audit['lad'](dates, z, np.zeros_like(y), y)
        np.testing.assert_equal(pred[:, :15], 0.)
        np.testing.assert_equal(pred[:, 15:], -.8)

    @unittest.skipUnless(len(args) == 2, 'supply parent script and run directory')
    def test_saved_grid(self):
        code, out = map(Path, args)
        audit['load'](code)
        for number in range(1, 11):
            name = f'batch-{number:02d}.csv'
            with (code.parent/'paired-rowreset-results'/name).open() as src, (out/name).open() as dst:
                pairs = list(zip(csv.DictReader(src), csv.DictReader(dst), strict=True))
            self.assertEqual(len(pairs), 2000)
            for old, new in pairs:
                self.assertEqual(old['global_id'], new['global_id'])
                self.assertEqual(old['verdict'], new['parent_verdict'])
                for key, field in [('gain', 'original_gain'), ('mae_baseline', 'baseline')]:
                    self.assertEqual(float(old[key]), float(format(float(new[field]), '.5g')))
                for method in ('original', 'decoy', 'lad'):
                    values = [float(new[f'{method}_{d}']) for d in ('078', '090', '091')]
                    self.assertAlmostEqual(sum(values)/3, float(new[method+'_gain']), places=13)
                self.assertAlmostEqual(sum(sorted(values)[:2])/2, float(new['worst_two_gain']), places=13)


if __name__ == '__main__':
    unittest.main(argv=sys.argv[:1])
