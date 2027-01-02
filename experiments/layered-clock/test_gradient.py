"""Post-score positive controls, using the analytic metric of a linear velocity gradient."""

from pathlib import Path
import math
import random
from types import SimpleNamespace
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from layer import Model, bound
from rival import layered_bad


def leg(a, b, g):
    # metres, seconds. The unrestricted linear profile has circular rays.
    ca, cb = (1475 + g * z[2] for z in (a, b))
    dist = math.dist(a, b)
    assert dist > 0
    length = 2 / g * math.asinh(g * dist / (2 * math.sqrt(ca * cb)))
    tangent = [ca * (u - v) / dist for u, v in zip(b, a)]
    tangent[2] += g * dist / 2
    ray = [q / math.sqrt(ca * cb + (g * dist / 2) ** 2) for q in tangent]
    assert math.isclose(math.hypot(*ray), 1, rel_tol=1.0e-12)
    return length, ray


def trials(n=64):
    rng = random.Random(95224535)
    for step in range(n):
        g = [0.1, -0.1, 0.15, -0.15][step % 4]

        def draw():
            return [rng.randint(-400, 400), rng.randint(-400, 400), rng.randint(45, 125)]

        stations = [draw() for _ in range(4)]
        x, y = draw(), draw()
        gap = leg(x, y, g)[0]
        pairs = [[leg(p, z, g) for z in (x, y)] for p in stations]
        marks = [
            [round(1e6 * (line[j][0] + (gap if j else 0))) for line in pairs] for j in range(2)
        ]
        row = SimpleNamespace(
            times=marks, motion=[0] * 4, positions=[tuple(1000 * a for a in p) for p in stations]
        )
        yield row, [math.dist(a[1], b[1]) for a, b in pairs]


class Gradient(unittest.TestCase):
    def test_curved(self):
        m = Model(position=0, pick=1)
        for row, chords in trials():
            self.assertEqual(bound(row.positions, row.motion, row.times, m)[0], "open")
            for j, d in enumerate(chords):
                obs = math.floor(d * 10**6), math.ceil(d * 10**6)
                self.assertIsNot(layered_bad(row, j, obs, m), True)

    def test_horizontal(self):
        t, n = leg([0, 0, 50], [300, 0, 50], 0.1)
        self.assertLess(t, 300 / 1480)
        self.assertGreater(n[2], 0)
        self.assertAlmostEqual(t, leg([300, 0, 50], [0, 0, 50], 0.1)[0])


if __name__ == "__main__":
    unittest.main()
