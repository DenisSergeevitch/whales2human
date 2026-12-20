"""Compare the companion phase calculation with rational exhaustive enumeration."""

from fractions import Fraction as F
from itertools import combinations, pairwise, product
from random import Random
from statistics import median

import numpy as np
from localpair import extreme, minima


def table(a, b, x, y, h):
    # Integer ticks throughout. Keep rational arithmetic even at an exact threshold.
    radius = h * 100000
    p = median(j - i for i, j in pairwise(b))
    period = F(1450 * (p + 600) + radius, 1425)
    out = {}
    for i, j in product(range(3), repeat=2):
        d = x[i] - y[j] - 600
        lag = min(F(c * d - 10 * abs(d), c + 15) for c in (1440, 1510))
        first = F(1430 * (a[3] - a[i] - 600) - radius, 1455)
        last = F(1450 * (b[3] - b[j] + 600) + radius, 1425)
        t = lag + (1425 * first - radius) / 1455 - last
        out[i, j] = max(0, t) / period
    return out


def brute(a, b, left, right, h):
    values = [table(a, b, x, y, h) for x, y in product(left, right)]
    out = {}
    for count, name in [(3, "all"), (2, "two"), (1, "one")]:
        masks = list(combinations(range(3), count))
        out[name + "_" + str(h)] = min(
            max(t[k] for k in product(i, j)) for t, i, j in product(values, masks, masks)
        )
    return out


def run():
    gen = Random(58741)
    for _ in range(125):
        p, s = gen.randint(35000, 120000), gen.randint(35000, 120000)
        b = tuple(400000 - i * p for i in (3, 2, 1, 0))
        cue = gen.randint((p + 3) // 4, 3 * p // 4)
        a = tuple(b[-1] + cue - i * s for i in (3, 2, 1, 0))

        def paths(ref):
            return [tuple(t + gen.randint(-99000, 99000) for t in ref[:3]) for _ in range(gen.randint(1, 5))]

        left, right = paths(a), paths(b)
        for h in (0, 50):
            result = minima(
                a, b, extreme(left, 1), extreme(right, -1), np.min(left, axis=0), np.max(right, axis=0), h
            )
            compare = brute(a, b, left, right, h)
            assert all(abs(result[k] - compare[k]) < 1e-12 for k in result)
    print("250 exhaustive timing and omission checks passed")


if __name__ == "__main__":
    run()
