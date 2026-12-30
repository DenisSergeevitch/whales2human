"""Synthetic checks for the T-1741 baseline sensitivity."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import offset


class TestOffset(unittest.TestCase):
    def test_shift(self):
        x = np.zeros(2000)
        x[1260] = .125
        self.assertEqual(offset.screen(x, 1200)[:2], (True, True))
        self.assertEqual(offset.screen(x + .25, 1200)[:2], (False, True))
        self.assertEqual(offset.screen(x - .25, 1200)[:2], (False, True))
        self.assertEqual(offset.screen(x, 1199)[:2], (False, False))
        self.assertFalse(any(offset.screen(np.zeros_like(x), 1200)))

    def test_window(self):
        x = np.zeros(2000)
        j = len(x)-61
        x[j-1200:j-300] = [.25, 0.] * 450
        x[j-300] = 1
        x[j-61] = 1
        x[j-60] = .75
        self.assertEqual(offset.screen(x, j)[:2], (False, True))
        x[j-60] = np.nextafter(.75, 0)
        self.assertFalse(offset.screen(x, j)[1])
        x[j+60] = 1
        self.assertTrue(offset.screen(x, j)[2])
        self.assertFalse(any(offset.screen(x, j+1)))

    def test_common_reference(self):
        x = np.zeros(2000)
        x[:900] = [-.125, .125] * 450
        x[1140:1261] = .75
        self.assertTrue(offset.screen(x, 1200)[1])
        x[:] = .25
        x[900] = .5
        x[1260] += .001
        self.assertEqual(offset.screen(x, 1200)[:2], (False, True))

    def test_screen_edges(self):
        x = np.zeros(2500)
        j = 1400
        x[200:1100] = .125
        x[j-60] = -.625
        self.assertEqual(offset.screen(x, j), (True, True, False, True))
        x[:] = 0
        x[j+61] = 1.
        self.assertEqual(offset.screen(x, j), (False,)*4)
        x[j+60] = .99
        self.assertEqual(offset.screen(x, j), (True, True, True, False))
        x[:] = 0.
        x[1259] = 1.
        self.assertEqual(offset.screen(x, 1199), (False,)*4)
        x[:] = 0.
        x[200:1100] = [.08, .12] * 450
        x[j+60] = .9
        self.assertEqual(offset.screen(x, j), (True, True, False, False))

    def test_physical_rows_and_both_clocks(self):
        class Sheet:
            def row_values(self, index, start, stop):
                return self.rows[index][start:stop]

        sheet = Sheet()
        sheet.rows = [
            ['', '', '', '', -.2, -.1, -.05],
            ['', '', '', '', .020024983333333333, .050025, .9],
            ['', '', '', '', .125, .15499998, .9],
            ['', '', '', '', .1875, .91, .92],
            ['', '', '', '', .2, .21, .22],
        ]
        self.assertEqual(offset.positions(sheet, [2, 3, 4]), ([1201, 3002, 7500, 9300, 11250], True))
        sheet.rows[1][4:6] = [.020024949, .050024851]
        self.assertTrue(offset.positions(sheet, [2, 3, 4])[1])
        sheet.rows[2][5] = .1549999
        self.assertFalse(offset.positions(sheet, [2, 3, 4])[1])
        sheet.rows[2][5] = ""
        with self.assertRaises(ValueError):
            offset.positions(sheet, [2, 3, 4])

    def test_shifted_controls(self):
        x = np.zeros(4000)
        x[3000] = 1.
        flags, covered = offset.shifted(x, [1200, 2139, 2140, 3000, 3940])
        np.testing.assert_array_equal(covered, [4, 2, 2])
        self.assertEqual(np.argwhere(flags[:, :, 0]).tolist(), [[0, 3], [1, 0]])

    def test_limits(self):
        values = [-2., 3., -1., 2.]
        np.testing.assert_allclose(offset.limits(values, 2), [-1.5, 2.5])
        np.testing.assert_allclose(offset.limits(values, 4), [.5, .5])
        with self.assertRaises(ValueError):
            offset.limits(values, 0)
        with self.assertRaises(ValueError):
            offset.limits(values, 5)

    def test_equal_weight(self):
        dates = np.array(["2018-05-20", "2018-05-23", "2018-05-23"])
        y = np.zeros(3)
        p = np.array([[1., 0.], [0., .5], [0., .5]])
        self.assertAlmostEqual(offset.results(dates, y, p, np.ones(3, bool))[1], .375)
        self.assertIsNone(offset.results(dates, y, p, dates == dates[0]))


if __name__ == "__main__":
    unittest.main()
