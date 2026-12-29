"""Compare subset bounds, strict interval sweeps and block maxima with enumeration."""
from fractions import Fraction
from itertools import product
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from envelope import exposure, intervals, sweep, widest


def binary():
    tables = 0
    for n in range(9):
        for k in range(n + 1):
            heard = [[] for _ in range(n + 1)]
            for mask in product([False, True], repeat=n):
                heard[sum(mask)].append(sum(mask[:k]))
            for h, values in enumerate(heard):
                assert exposure(n, k, h) == (min(values), max(values))
                tables += 1
            if k:
                need = n - (3*k // 10)
                assert 10*min(heard[need]) >= 7*k > 10*min(heard[need-1])
                assert exposure(n, k, n) == (k, k)
    return tables


def test(arrivals, anchors, small, large):
    low, high = -6, 8
    blocks = np.arange(len(arrivals)) // 3
    events = [intervals(arrivals, anchors, width, low, high) for width in [small, large]]
    g, at, (m, n) = sweep(blocks, events, low, high)
    each = []
    for block in sorted(set(blocks)):
        data = []
        for delta in range(low, high + 1):
            row = tuple(sum(any(abs(x + delta - b) < radius for b in anchors)
                            for x in arrivals[blocks == block]) for radius in [small, large])
            i = np.flatnonzero((g == block) & (at <= delta))[-1]
            assert row == (m[i], n[i])
            data.append(row)
        each.append(set(data))
    possible = [(sum(u), sum(v)) for row in product(*each) for u, v in [zip(*row)]]
    feasible = [Fraction(a, b) for a, b in possible if b]
    if not feasible:
        assert not n.any()
        return
    num, den, empty = widest(g, m, n)
    assert (num, den) in possible
    assert Fraction(num, den) == max(feasible)
    assert empty == ((0, 0) in possible)


def delay_control():
    """Synthetic marks in milliseconds. One actual trigger, one exact boundary."""
    sent = [0, 250, 750, 1015, 1250, 1750, 2250, 2750, 3250, 3750]
    original = list(range(0, 4001, 500))

    def make(heard, effect):
        out = [0]
        for gap in np.diff(original):
            y = out[-1]
            near = any(abs(t-y) < 15 for t in heard)
            out.append(y + gap + (effect if near and 250 < gap < 1500 else 0))
        return out

    assert make(sent, 0) == original
    assert make(sent[1:], 30) == original
    assert make(sent, 30)[1] == 530
    print("90% audible with no trigger heard, 100% with a delayed next click")


if __name__ == "__main__":
    delay_control()
    print("binary tables checked", binary())
    fixed = np.array([0, 1, 3, 4, 8, 15, 17, 19])
    for example in [[], [3], [0, 5, 11, 18], [3, 13, 23], [0, 1, 3, 4, 8, 9]]:
        test(fixed, np.array(example, dtype=np.int64), 3, 5)
    rng = np.random.default_rng(3901)
    for i in range(100):
        x, y = [np.sort(rng.choice(50, size=8, replace=False)) for _ in range(2)]
        test(x, y, 1 + i % 4, 6)
    print("105 interval and block checks passed")
