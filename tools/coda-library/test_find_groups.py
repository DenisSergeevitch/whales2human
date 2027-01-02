import unittest

import numpy as np

from find_groups import proposals


class MinuteScreen(unittest.TestCase):
    def test_isolated_uneven_group(self):
        x = np.zeros(60000)
        marks = [25000, 26100, 26900, 27700, 28900]
        x[marks] = 1
        self.assertEqual([p.tolist() for p in proposals(x)], [marks])

    def test_silence_regular_train_and_edge(self):
        for marks in ([], [25000, 26000, 27000, 28000, 29000],
                      [1000, 2100, 2900, 3700, 4900]):
            with self.subTest(marks=marks):
                x = np.zeros(60000)
                x[marks] = 1
                self.assertEqual(list(proposals(x)), [])
