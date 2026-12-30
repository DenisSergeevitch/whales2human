import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tags import US, Tag, Link, copied, regular, starts
from grid import labels


class Inputs(unittest.TestCase):
    def setUp(self):
        z = np.full(1501, 500.0, dtype=float)
        z[0] = np.nan
        self.b = Tag("B", 0, np.arange(11, 1462, 5, dtype=np.int64) * US, z.copy(), (0, 1500))
        self.z = z

    def link(self, second):
        return Link(
            Tag("A", 0, np.r_[np.arange(453, 461, dtype=np.int64) * US, second], self.z, (0, 1500)),
            self.b,
        )

    def test_edge(self):
        exact = self.link(490 * US)
        later = self.link(490 * US + 1)
        self.assertEqual(exact.age(np.asarray([490]))[0][0], -1)
        self.assertEqual(later.age(np.asarray([490]))[0][0], 30 * US)

    def test_rise(self):
        z = self.z.copy()
        z[700:] = 500 - np.minimum(np.arange(len(z) - 700), 60) * 0.5
        self.assertEqual(list(starts(z)), [700])
        self.assertEqual(
            list(labels(np.array([579, 580, 690, 691]), starts(z))), [-1, 700, 700, -1]
        )
        z[740] = np.nan
        self.assertEqual(len(starts(z)), 0)

    def test_prefix(self):
        a = self.link(490 * US + 1)
        x = a.grid()
        k = list(x[0]).index(500)
        b = Link(
            Tag("A", 0, a.a.t[a.a.t <= 490 * US], self.z[:491], (0, 490)),
            Tag("B", 0, a.b.t[a.b.t <= 500 * US], self.z[:501], (0, 500)),
        )
        y = b.grid()
        t = list(y[0]).index(500)
        for one, other in zip(x[:-1], y[:-1], strict=True):
            np.testing.assert_array_equal(one[k], other[t])

    def test_copies(self):
        x = np.arange(8) * US
        self.assertTrue(copied(x, x + 2000))
        self.assertFalse(copied(x, x + 10 * US))
        self.assertTrue(regular(x)[-1])
        self.assertFalse(regular(np.r_[x, 7 * US + 1])[-1])


if __name__ == "__main__":
    unittest.main(verbosity=2)
