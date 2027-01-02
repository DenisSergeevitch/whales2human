"""Small checks without the original recordings."""
import sys
import unittest
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run


class RhythmTest(unittest.TestCase):
    def test_bootstrap_matches_exhaustive_pair_resampling(self):
        a = np.array([-.5, 1.])
        b = np.array([-.25, 0., .5])
        draws = [50 * (np.mean(x) + np.mean(y))
                 for x in product(a, repeat=2) for y in product(b, repeat=3)]
        low, high = np.percentile(draws, [2.5, 97.5], method="inverted_cdf")
        np.testing.assert_allclose(run.pair_interval([a, b]), [low, high, np.std(draws)])

    def test_balanced_exchanges_stay_together(self):
        paired = np.array([[1., -1.], [-1., 1.]]).mean(axis=1)
        self.assertEqual(run.pair_interval([paired, paired]), (0., 0., 0.))

    def test_scorer_pin_accepts_checkout_line_endings_only(self):
        raw = run.SCORER.read_bytes().replace(b"\r\n", b"\n")
        with TemporaryDirectory() as folder:
            path = Path(folder) / "score.py"
            for data in (raw, raw.replace(b"\n", b"\r\n")):
                path.write_bytes(data)
                run.check_scorer(path)
            path.write_bytes(raw + b"# different scorer\n")
            with self.assertRaises(ValueError):
                run.check_scorer(path)

    def test_native_clocks(self):
        b = np.array([16000., 30000.])
        a = run.transfer(b, 1, "line")
        np.testing.assert_allclose(a-b, [1449.739148304, 1449.663865670], atol=1e-9, rtol=0)
        for name in run.MAPS:
            there = run.transfer(b, 1, name)
            np.testing.assert_allclose(run.transfer(there, 0, name), b, rtol=0, atol=1e-10)

    def test_match_uses_each_block_once(self):
        rows = np.arange(48.) + np.array([0, 82, 83, 200, 300])[:, None]
        # Block 2 begins only 35 s after block 1 ends. Block 3 clears 36 s.
        np.testing.assert_array_equal(run.match(rows), [[0, 2], [1, 3]])

    def test_exchange_both_ways(self):
        late = np.arange(48.) + np.array([20000., 20500.])[:, None]
        late[1, 4] += .125
        actual, other = run.schedules(late, np.array([[0, 1]]), 1).transpose(1, 0, 2)
        np.testing.assert_array_equal(actual, late - 1449.72)
        np.testing.assert_array_equal(actual[:, run.ANCHORS], other[:, run.ANCHORS])
        np.testing.assert_array_equal((other - actual)[:, 4], [.125, -.125])

    def test_padded_training_boundary(self):
        train = [np.array([[17000.]])]
        times = np.full((1, 2, 48), 17036.)
        with self.assertRaises(AssertionError):
            run.choices(None, None, times, 0, train)

    def test_identical_candidates_split_credit(self):
        d = np.zeros((180500, 3))
        times = np.broadcast_to(18000 + np.arange(48)*.5, (1, 2, 48))
        votes = run.choices(d, np.ones(15), times, 0, [np.array([[15000.]])])
        np.testing.assert_array_equal(votes, [[.5, .5, .5]])


if __name__ == "__main__":
    unittest.main()
