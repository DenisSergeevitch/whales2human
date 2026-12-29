"""Small exact controls, including bins shared across starts. No data downloads."""
from collections import Counter
from itertools import combinations, product
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bounds import alternatives, candidates, components, positive
from compare import clean_pairs, heterogeneous, point, thinning
from sample import COS8, File, RULES, links, merge
from enclosure import enclose, gap_range


def fixture(t, az=None, starts=(12,)):
    times = np.array(t, dtype=float)
    s = np.array(starts)
    meta = ("20220502T180110Z", 500*s, s, {}, np.empty((0, 3)), 300)
    return File(meta, times, np.rint(times * 16000).astype(int), [130]*len(t),
                np.tile([1., 0., 0.], (len(t), 1)),
                np.array(az) if az is not None else np.zeros(len(t)))


class Checks(unittest.TestCase):
    def test_strict_edges(self):
        h = np.array([[1., 0, 0], [COS8, np.sqrt(1-COS8**2), 0], [1., 0, 0]])
        self.assertEqual(links(np.array([0, 128, 400]), h), [])
        # A link can jump over a row with a different direction.
        self.assertEqual(links(np.array([0, 128, 399]), h), [(0, [(2, 399)])])

    def test_survivors(self):
        graph = [(0, [(1, 128)]), (1, [(2, 150)])]
        self.assertEqual(merge(3, graph, [130, 190, 200]).tolist(), [True, False, True])
        self.assertEqual(merge(3, graph, [130, 191, 200]).tolist(), [False, True, False])
        self.assertTrue(merge(3, graph, [200]*3, 128).all())
        # Directly visit all live rows, without the precomputed graph.
        rng = np.random.default_rng(8)
        for _ in range(80):
            tick = rng.integers(128, 411, 20).cumsum()
            deg = np.deg2rad(rng.integers(-12, 12, 20) + rng.random(20))
            h = np.stack([np.cos(deg), np.sin(deg), np.zeros(20)], axis=1)
            levels = rng.integers(120, 240, 20)
            cut = int(rng.integers(128, 401))
            for rule in RULES:
                live = np.ones(20, bool)
                for j in range(20):
                    if live[j]:
                        pos = np.flatnonzero(live & (tick >= tick[j]) & (tick < tick[j]+cut)
                                             & (np.rad2deg(abs(deg-deg[j])) < 8))
                        best = {"six": np.argmax(levels[pos] >= max(levels[pos])-60),
                                "first": 0, "last": -1, "loudest": levels[pos].argmax()}[rule]
                        live[pos] = False
                        live[pos[best]] = True
                got = merge(20, links(tick, h), levels.tolist(), cut, rule)
                np.testing.assert_array_equal(live, got)

    def test_suppression(self):
        t = np.r_[np.arange(31)*0.1, 10 + np.arange(30)*0.5, 40 + np.arange(30)*0.5]
        f = fixture(t)
        # Force a winner without the required gaps. Distance 12 is blocked, 13 survives.
        f.index = [np.array([], dtype=int) for _ in range(360)]
        f.index[0], f.index[12], f.index[13] = np.split(np.arange(91), [31, 61])
        f.count = np.array(list(map(len, f.index)))
        self.assertEqual(f.select(f.all), [-167])
        self.assertEqual(fixture(np.arange(30)*0.25).select(np.ones(30, bool)), [])
        g = fixture(np.arange(30)*0.5, np.full(30, 179.5))
        self.assertEqual(g.select(g.all), [-180])
        h = fixture([10, 11, 12], [-6, 0, 6])
        self.assertEqual(h.index[180].tolist(), [1])

    def test_shared_bins(self):
        f = fixture([96, 97, 102, 103], starts=(12, 31))
        old = f.score(f.all, [0])
        # Each physical bin appears after one start and before another.
        losses = []
        for i, j in combinations(range(4), 2):
            keep = f.all.copy()
            keep[[i, j]] = False
            losses.append(int(old[0].sum()-f.score(keep, old)[0].sum()))
        self.assertAlmostEqual(thinning(f, old, [True, False, True, False]), np.mean(losses))
        g = fixture([59.99, 60, 61, 65])
        old = g.score(g.all, [0])
        self.assertEqual(np.flatnonzero(old[0]).tolist(), [12])
        g.events = np.array([[6000, 6450, 2]])
        self.assertEqual(clean_pairs(g, old, old), [11, 0, 0, 0, 0])

    def test_link_across_a_bin_edge(self):
        f = fixture([56, 59.99, 60.003, 61])
        group = {0: 0, 1: 1, 2: 1, 3: 2}
        cells = dict(candidates(f, {0: None}, group, [1, 2, 1], Counter()))
        self.assertEqual(set(alternatives(cells, group, [1, 2, 1])),
                         {(False, False), (True, False), (False, True)})

    def test_exact_vs_all_subsets(self):
        rng = np.random.default_rng(24)
        for _ in range(80):
            f = fixture(np.sort(rng.choice(np.arange(1000, 15000, 150), 8, replace=False))/100)
            labels = rng.integers(0, 5, 8)
            sets = components(range(8), ((i, j) for i, j in combinations(range(8), 2)
                                         if labels[i] == labels[j]))
            group = {i: j for j, items in enumerate(sets) for i in items}
            size = list(map(len, sets))
            old = f.score(f.all, [0])
            cells = dict(candidates(f, old, group, size, Counter()))

            def bits(keep):
                return f.score(keep, old)[0].tobytes()

            brute, got = {}, {}
            for mask in product((True, False), repeat=8):
                keep = np.array(mask)
                if all(keep[g].any() for g in sets):
                    key = bits(keep)
                    brute[key] = min(brute.get(key, 9), 8-sum(mask))
            for gone in alternatives(cells, group, size).values():
                keep = f.all.copy()
                keep[list(gone)] = False
                got[bits(keep)] = len(gone)
            self.assertEqual(got, brute)
        opts = [("a", {0: (), 1: (1,), 2: (2, 3, 4)}), ("b", {0: (), 1: (0,)})]
        self.assertEqual(positive(-1, opts), (("a", 1), ("b", 0)))
        self.assertIsNone(positive(-3, opts))

    def test_gap_relaxation(self):
        # Interleaving two required groups can make an invalid path look possible.
        # The permitted extra paths must never exclude a real one.
        t = [0, .01, .25, .26, .5, .51, 1.85, 1.86, 3.5]
        labels = [0, 1, 0, 1, 2, 3, 4, 4, 5]
        for sizes in ([2, 2, 1, 1, 2, 1], [2, 3, 2, 2, 2, 2]):
            lo, hi = gap_range(t, labels, sizes)
            for keep in product((0, 1), repeat=len(t)):
                lost = Counter(g for j, g in enumerate(labels) if not keep[j])
                if all(lost[g] < n for g, n in enumerate(sizes)):
                    d = np.diff([x for x, k in zip(t, keep) if k])
                    self.assertTrue(lo <= np.count_nonzero((d > .25) & (d < 1.6)) <= hi)

    def test_every_reselection(self):
        rng = np.random.default_rng(17)
        rosters, varied = set(), 0
        for r in range(24):
            # Two or three competing sectors near the signed-angle seam.
            angles = rng.choice([-179.9, 179, -172, -166, -162, -154], size=104)
            angles += rng.uniform(-1.5, 1.5, size=len(angles))
            t = np.cumsum(rng.choice([.1, .25, .4, .52, .7], size=len(angles))) + 65
            f = fixture(t, angles, (12, 31))
            f.aligned += .68
            indices = rng.choice(len(t), 8, replace=False)
            sets = components(range(len(t)), zip(indices[::2], indices[1::2]))
            ids = {i: k for k, g in enumerate(sets) for i in g}
            m, M, a, b, x, y = enclose(f, ids, list(map(len, sets)), Counter())
            local = set()
            for choices in product((-1, 0, 1), repeat=4):
                keep = f.all.copy()
                for j, pick in enumerate(choices):
                    if pick >= 0:
                        keep[indices[2*j+pick]] = False
                centres = f.select(keep)
                rosters.add(tuple(centres))
                local.add(tuple(centres))
                self.assertTrue(m <= len(centres)*2 <= M)
                for at_t, low, high in [(False, a, b), (True, x, y)]:
                    scores = f.score(keep, centres, at_t)
                    d = sum(int(s[:, 12:].sum()-s[:, :12].sum()) for s in scores.values())
                    self.assertTrue(low <= d <= high)
            varied += len(local) > 1
        self.assertGreater(len(rosters), 4)
        self.assertGreater(varied, 0)

    def test_ratio_interval(self):
        w = np.array([1, 1, 3])
        grid = np.array([[[1, 5, 3], [2, 1, 3]], [[2, 2, 5], [1, 2, 4]],
                         [[3, 2, 0], [1, 4, 6]]])[:, None, :, :]
        _, _, _, _, k, low, high, left, right = heterogeneous(w, grid)
        self.assertEqual(k, 2)
        for choices in product(range(2), repeat=3):
            *_, avg, lo, hi, small = point(w, grid[np.arange(3), 0, choices])
            self.assertTrue(low <= avg <= high and left <= lo <= hi <= right)
            self.assertFalse(small)


if __name__ == "__main__":
    unittest.main()
