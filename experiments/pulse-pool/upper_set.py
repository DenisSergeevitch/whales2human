"""Exact integer upper sets for the finite score and margin partial order."""

import sys
from fractions import Fraction as F
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bounds
import monotone


class Grid:
    def __init__(self, data):
        rows, self.den = data
        self.x = sorted({r[0] for r in rows}, reverse=True)
        self.y = sorted({r[2] for r in rows})
        ix = {s: i for i, s in enumerate(self.x)}
        iy = {s: i for i, s in enumerate(self.y)}
        tab = np.zeros((3, len(ix), len(iy) + 1), dtype=np.int64)
        for s, _, v, _, _, k, w in rows:
            tab[bounds.FIELDS.index(k), ix[s], iy[v]] += w
        self.cells = tab[:, :, ::-1].cumsum(axis=2)[:, :, ::-1]

    def rectangle(self):
        c, h, f = self.cells.cumsum(axis=1)
        keep = (h * 20 <= self.den) & (f * 10 <= self.den)
        i, j = np.unravel_index((c * keep).argmax(), f.shape)
        return self.x[i], self.y[j], int(c[i, j]), int(h[i, j]), int(f[i, j])

    def optimize(self, price, wrong=F(0)):
        from math import lcm

        b = lcm(price.denominator, wrong.denominator)
        a = int(price * b)
        e = int(wrong * b)
        c, h, f = self.cells
        assert (a + b + e) * self.den < 2**62
        gain = c * b - f * a - h * e
        # For decreasing scores the minimum accepted margin can only rise.
        optim = np.zeros_like(gain)
        prev = np.zeros(gain.shape[1], dtype=np.int64)
        for i, row in enumerate(gain):
            optim[i] = np.maximum.accumulate(prev) + row
            prev = optim[i]
        j = optim.shape[1] - 1
        path = []
        for i in reversed(range(optim.shape[0])):
            j = int(np.argmax(optim[i, : j + 1]))
            path.append(j)
        path = path[::-1]
        assert path == sorted(path)
        coords = []
        for i, j in enumerate(path):
            if j < len(self.y) and (i + 1 == len(path) or path[i + 1] > j):
                coords.append((self.x[i], self.y[j]))
        mass = tuple(
            int(x) for x in self.cells[:, np.arange(len(path)), path].sum(axis=1)
        )
        assert mass[0] * b - mass[2] * a - mass[1] * e == int(np.max(prev))
        return mass, coords


def cross(grid):
    high = grid.optimize(F(0))
    low = grid.optimize(F(16))
    assert 10 * high[0][2] > grid.den and 10 * low[0][2] <= grid.den
    for _ in range(500):
        p = F(high[0][0] - low[0][0], high[0][2] - low[0][2])
        r = grid.optimize(p)
        if r[0] in (high[0], low[0]):
            return high, low, p
        if r[0][2] * 10 > grid.den:
            high = r
        else:
            low = r
    raise AssertionError()


def show(d):
    data = monotone.lamps(bounds.read(d))
    grid = Grid(data)
    den = grid.den
    print("Denominator", den)
    print("Best two simultaneous cutoffs", grid.rectangle())
    high, low, p = cross(grid)
    print("Crossing price on missing", p)
    for (c, b, f), corners in (high, low):
        print(len(corners), "corners", c, b, f, "rates", c / den, b / den, f / den)
    alpha = F(den - 10 * low[0][2], 10 * (high[0][2] - low[0][2]))
    mix = [
        (alpha * h + (1 - alpha) * l) / den
        for h, l in zip(high[0], low[0], strict=True)
    ]
    print("Weight for higher false", alpha)
    print("Mixture", *mix, *(float(k) for k in mix))
    cap = monotone.certificate(d, monotone.pair(data, p, F(0)))
    assert cap == mix[0] and mix[1] <= F(1, 20) and mix[2] <= F(1, 10)
    with (d / "corners.tsv").open("w") as out:
        print("rule", "weight", "score_ticks", "margin_ticks", sep="\t", file=out)
        for rule, prob, vertices in (
            ("high", alpha, high[1]),
            ("low", 1 - alpha, low[1]),
        ):
            for x, y in vertices:
                print(rule, prob, x, y, sep="\t", file=out)
    print("Matching upper and lower bounds.")


if __name__ == "__main__":
    show(Path(sys.argv[1]))
