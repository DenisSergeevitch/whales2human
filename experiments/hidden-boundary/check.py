"""Verify every candidate joined segment, allowing all labels, by a separate DP."""
from fractions import Fraction as F
from itertools import chain, product
from math import lcm
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roster import load, chains
from solve import segment


def direct(points, mode, margin):
    # Keep minimum observed changes for each (number added, final ones).
    # Do not assume that an insertion should match either endpoint.
    costs = {(0, points[0][1]): 0}
    for (t, x), (u, y) in zip(points, points[1:]):
        choices = []
        if u-t <= 10:
            choices.append((0, y, int(x != y)))
        if u-t > 10 or (mode != "bridge" and u-t >= 2*margin):
            for b in (0, 1):
                choices.append((1, b+y, (b != x) + (b != y)))
        new = {}
        for (k, a), value in costs.items():
            for spend, bits, delta in choices:
                pos = k+spend, a+bits
                if pos not in new or value+delta < new[pos]:
                    new[pos] = value+delta
        costs = new
    scores = {}
    for (k, a), value in costs.items():
        n = len(points)+k
        h = value - F(2*a*(n-a), n)
        if k not in scores or h < scores[k]:
            scores[k] = h
    return scores


def greedy():
    # 00 | 1 | 0 | 0. Bridge choices as -1 absent, 0 or 1 present.
    def score(x):
        n, a = len(x), sum(x)
        return sum(u != v for u,v in zip(x,x[1:])) - F(2*a*(n-a),n)

    out = {}
    for edits in product((-1,0,1), repeat=3):
        blocks = [[0,0]]
        for q,b in zip(edits, (1,0,0)):
            if q < 0:
                blocks.append([b])
            else:
                blocks[-1].extend([q,b])
        out[edits] = sum(map(score,blocks))
    first = min(h for e,h in out.items() if e.count(-1) == 2)
    assert [e for e,h in out.items() if h == first and e.count(-1) == 2] == [(1,-1,-1)]
    greedy = min(h for e,h in out.items() if e[0] >= 0 and e.count(-1) >= 1)
    optimal = min(h for e,h in out.items() if e.count(-1) >= 1)
    assert (first, greedy, optimal) == (-1, -1, F(-7,5))
    print("00 | 1 | 0 | 0: best one, keep first join, best two", first, greedy, optimal)


def main(raw, register):
    greedy()
    data, _, _ = load(raw, register)
    for mode, spacing in (("rejoin",0),("rejoin",1),("bridge",0)):
        segments = entries = 0
        for runs in data.values():
            for group in chains(runs):
                for j in range(1, len(group)+1):
                    for i in range(j):
                        points = list(chain.from_iterable(group[i:j]))
                        unit = lcm(*range(1, 2*len(points)))
                        start, values = segment(points, mode, spacing, len(points), unit)
                        expected = {k: F(x,unit) for k,x in enumerate(values,start)}
                        assert direct(points, mode, spacing) == expected
                        segments += 1
                        entries += len(values)
        print(mode, "spacing", spacing, "segments", segments, "entries", entries)


if __name__ == "__main__":
    main(*sys.argv[1:])
