"""Examples for T-4014. No data files needed."""
from fractions import Fraction as F
from math import log
from pathlib import Path
import runpy

import numpy as np

score = runpy.run_path(str(Path(__file__).with_name("score.py")))


def trace(times, strength):
    x = np.zeros((2, 301, 3))
    x[:, :, 1] = (-1.)**np.arange(301)/4
    for t, p in zip(times, strength):
        x[:, int(10*t), 0] = p
    return x


def check(left, right, a, b, target, sign):
    timing = score["timing"]
    energy = score["energy"]
    y, q, _ = timing(left, right)
    assert (y, q) == timing([3+2*t for t in left], [5+7*t for t in right])[:2]
    x = energy(b, right, q) - energy(a, left, q)
    assert sign == y
    assert abs(x[0, 1]-target) < 1e-12 and (x[0, 1]*y > 0)
    assert np.max(np.abs(x[:, [0, 2]])) < 1e-12
    print("sign, q, measured X, projected X", y, q, *np.round(x[0, [1, 3]], 6))


if __name__ == "__main__":
    # Straight paths from 75 / 225 / 75 m between stations 300 m apart.
    send = [F(199, 20), F(299, 20), F(399, 20)]
    pos = [75, 225, 75]
    left = [t+F(p, 1500) for t, p in zip(send, pos)]
    right = [t+F(300-p, 1500) for t, p in zip(send, pos)]
    check(left, right, trace(left, [2, 1, 2]), trace(right, [1, 2, 1]), 2*log(29/14), 1)
    # The middle first mark on the right was missed, the sensor energy was not.
    common = [F(10), F(15), F(20)]
    marked = [F(10), F("15.2"), F(20)]
    x = trace(common, [1, 1, 1])
    check(common, marked, x, x, -log(14/9), -1)
