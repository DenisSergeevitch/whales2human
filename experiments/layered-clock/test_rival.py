import math
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_layer import CROSS, A, B, ZERO, pair
from rival import layered_bad, chord, triples, GRID


class Rivals(unittest.TestCase):
    def test_envelope(self):
        a = (0, 19, 19)
        b = tuple(-v for v in a)
        self.assertEqual(chord([a], [a], 0), (0, 0))
        self.assertEqual(chord([], [a], 0), (0, 2 * GRID))
        self.assertGreater(chord([a], [b], 0)[0], 2 * GRID)
        self.assertEqual(chord([a], [a, b], 0), (0, chord([a], [b], 0)[1]))

    def test_closure(self):
        opts = {(0, 1): {0}, (0, 2): {19}, (0, 3): {19}, (1, 2): {19}, (1, 3): {19}, (2, 3): {0}}
        self.assertEqual(list(triples(opts, "primary", 187000)), [(0, 19, 19)])
        opts[2, 3] = {3}
        self.assertEqual(list(triples(opts, "primary", 187000)), [])
        self.assertEqual(list(triples(opts, "relaxed", 281000)), [(0, 19, 19)])

    def test_feasible_chords(self):
        r = SimpleNamespace(positions=CROSS, times=pair(A, B, CROSS, 435000), motion=ZERO)
        for j, p in enumerate(CROSS):

            def ray(source):
                return [(x - y) / math.dist(p, source) for x, y in zip(source, p)]

            d = GRID * math.dist(ray(A), ray(B))
            self.assertIsNot(layered_bad(r, j, (math.floor(d), math.ceil(d))), True)


if __name__ == "__main__":
    unittest.main()
