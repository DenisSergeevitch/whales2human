"""Checks for pairing, nearest-neighbor definitions and record-level decisions."""

from itertools import combinations, permutations
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import matched as study


def match(a, b):
    gaps = np.r_[a, b]
    first = np.arange(len(gaps)) < len(a)
    out = study.match(gaps, first, ~first)
    return [(i, j-len(a)) for i, j in out]


def exhaustive(a, b):
    """Allow crossing pairs too. Return cardinality and minimum cost."""
    for size in range(min(len(a), len(b)), -1, -1):
        possible = []
        for left in combinations(a, size):
            for right in permutations(b, size):
                distances = [abs(x-y) for x, y in zip(left, right, strict=True)]
                if all(d <= study.LIMIT for d in distances):
                    possible.append(sum(distances))
        if possible:
            return size, min(possible)


class MatchingTests(unittest.TestCase):
    def test_local_nearest_can_lose_a_pair(self):
        self.assertEqual(match([.3004, .3009], [.3000, .3006]), [(0, 0), (1, 1)])

    def test_optimum_against_exhaustive_search(self):
        points = [.300, .3002, .3006, .301, .303]
        cases = [x for n in range(4) for x in combinations(points, n)]
        for a in cases:
            for b in cases:
                pairs = match(a, b)
                n, cost = exhaustive(a, b)
                self.assertEqual(len(pairs), n)
                self.assertAlmostEqual(sum(abs(a[i]-b[j]) for i, j in pairs), cost, places=14)

    def test_limit_and_tie_breaks(self):
        self.assertEqual(match([0.], [study.LIMIT]), [(0, 0)])
        self.assertEqual(match([0.], [np.nextafter(study.LIMIT, 1.)]), [])
        self.assertEqual(match([.31], [.31, .31]), [(0, 1)])
        self.assertEqual(match([.31, .31], [.31]), [(1, 0)])

    def test_same_side_and_isolated_interval(self):
        pairs, counts, _, _, _ = study.design(np.array([[0., .31, 1., 1.31]]))
        np.testing.assert_array_equal(pairs[0], [[1, 3]])
        np.testing.assert_array_equal(pairs[1], [[0, 2]])
        np.testing.assert_array_equal(pairs[2], [[0, 2]])
        np.testing.assert_array_equal(counts, np.ones((3, 3)))
        values = np.array([[[3., 7., 2., 4.]], [[8., 4., 1., 1.]]])
        np.testing.assert_array_equal(study.paired(values, pairs[2], interval=True), [2., 5.])

    def test_neighbor_tie_goes_to_earlier_and_chain_is_not_isolated(self):
        pairs, counts, _, _, _ = study.design(np.array([[0., .3125, .625]]))
        np.testing.assert_array_equal(pairs[0], [[1, 2]])
        self.assertEqual(counts[2, 2], 0)

    def test_nearest_may_not_define_membership(self):
        _, _, _, other, _ = study.design(np.array([[0., .315, .625]]))
        np.testing.assert_array_equal(other, [1, 0])

    def test_exclude_upper_gap_boundary_and_respect_blocks(self):
        _, counts, nearest, _, _ = study.design(np.array([[0., .32], [.33, .65]]))
        np.testing.assert_allclose(nearest, .32)
        self.assertFalse(counts.any())

    def test_missing_pairs_and_control(self):
        pos = np.tile([1., 0.], (32, 1))
        self.assertEqual(study.verdict(pos, True), "supported")
        self.assertEqual(study.verdict(-pos, True), "contradicted")
        self.assertEqual(study.verdict(pos, False), "inconclusive")
        self.assertEqual(study.verdict(np.ones_like(pos), True), "unresolved")
        pos[0] = study.paired(None, [])
        self.assertEqual(study.verdict(pos, True), "inconclusive")

    def test_replay_checks_all_four_counts(self):
        with self.assertRaises(AssertionError):
            study.replay(np.array([664, 13362, 61238, 4519]), {})


if __name__ == "__main__":
    unittest.main()
