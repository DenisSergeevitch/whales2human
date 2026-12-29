"""Deliberately challenge the time lower bound on a two-speed water column."""

from pathlib import Path
import sys
import math
import random
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import layers


def direct(x, y, z):
    # Lower 140 m at 1450 m/s. Above this interface the speed is 1550 m/s.
    # Minimize the sum of straight lengths divided by speed over the crossing point.
    R = math.hypot(x, y)
    a, b = 0.0, R
    for _ in range(62):
        r = (a + b) / 2
        first = r / (1450 * math.hypot(r, 140))
        second = (R - r) / (1550 * math.hypot(R - r, z - 140))
        if first > second:
            b = r
        else:
            a = r
    t = math.hypot(r, 140) / 1450 + math.hypot(R - r, z - 140) / 1550
    u = [x * r / R, y * r / R, 140]
    norm = math.hypot(*u)
    return t, [v / norm for v in u]


class Layers(unittest.TestCase):
    def test_refraction(self):
        generator = random.Random(15453901)
        function = generator.uniform
        valid = 0
        positives = 0
        for i in range(140):
            span = function(250, 310)
            a, b = [
                (function(-3500, 3500), function(500, 3500), function(180, 825))
                for _ in range(2)
            ]
            dt = math.dist(a, b) / 1550
            rays = []
            clocks = []
            for x in (0, span):
                ta, u = direct(a[0] - x, a[1], a[2])
                tb, v = direct(b[0] - x, b[1], b[2])
                rays.extend([u, v])
                clocks.extend([0, round((dt + tb - ta) * 16000)])
            if max(map(layers.direction, rays)) > 30:
                continue
            valid += 1
            # A is heard precisely at B's emission. It cannot be ruled out in both directions.
            self.assertLessEqual(layers.test(rays, clocks), 0)
            both = [0, clocks[1] - round(dt * 16000), 0, clocks[3] - round(dt * 16000)]
            floor = layers.test(rays, both)
            self.assertLessEqual(float(floor), dt * 1000)
            positives += floor > 15
        self.assertGreater(valid, 60)
        self.assertGreater(positives, 5)

    def test_outside_elevation_screen(self):
        steep = [0.5, 0, math.sqrt(0.75)]
        self.assertIsNone(layers.test([steep] * 4, [0, 1, 0, 1]))


if __name__ == "__main__":
    unittest.main()
