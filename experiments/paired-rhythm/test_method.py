"""Small checks of the paired comparison, without recording files."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run import ANCHORS, blocks, contrast, exchange, match, native, votes


class PairedTest(unittest.TestCase):
    def test_match_in_time_without_reuse(self):
        t = np.arange(48) * .5
        # Gap from block 0 to 1 is 35.5 s. Block 2 loses on pace.
        # The best eligible tie is 3 before 4. Block 1 can then take 4.
        rows = np.array([t, t+59, t*1.03+120, t+180, t+240, t*1.07+300])
        np.testing.assert_array_equal(match(rows), [[0, 3], [1, 4], [2, 5]])
        np.testing.assert_array_equal(match(np.array([t, t+59.5])), [[0, 1]])
        self.assertEqual(len(match(np.array([t, 1.06*t+60]))), 0)

    def test_exchange_preserves_anchors(self):
        t = np.arange(48) * .5
        u = t + 80
        u[1] += .125
        u[32:] -= .25
        x = exchange(t, u)
        np.testing.assert_array_equal(x[ANCHORS], t[ANCHORS])
        self.assertEqual(x[1], .625)
        self.assertTrue((np.diff(x) > 0).all())
        np.testing.assert_allclose(exchange(u, x), u)

    def test_skip_is_closed_and_late_wear_is_native(self):
        tag = "sw15_091a"
        self.assertIsNone(native(tag, np.array([6400., 6414.])))
        self.assertIsNone(native(tag, np.array([6443.23+18, 6500.])))
        np.testing.assert_allclose(native(tag, np.array([6500.])), [6488.77])
        times = 6500 + np.arange(48) * .5
        # On the common clock the block would exceed the first wear limit.
        parts, lost = blocks(times, [], 6600, (tag, "b"), (0, 20),
                             {tag: (0, 6561), "b": (0, 6600)})
        self.assertEqual(len(parts[0]), 1)
        self.assertEqual(sum(lost.values()), 0)

    def test_votes_and_shifted_contrast(self):
        # Listing wins on margin. Companion wins on the original score.
        x = np.array([[3, 2, 2], [1, 2, 2]])
        y = np.array([[4, 2, 2], [5, 2, 2]])
        v = votes(x[None, None], np.stack([y, x])[:, None])
        np.testing.assert_array_equal(v[0, 0, :, 0], [1, 0, 1, 0])
        np.testing.assert_array_equal(v[1, 0, :, 0], [1, 1, .5, .5])
        np.testing.assert_array_equal(contrast(v)[:, 0], [1, 0])
        np.testing.assert_array_equal(contrast(votes(y, x)), -1)


if __name__ == "__main__":
    unittest.main()
