"""Exact grid calculation for an all-clean audit of one binary list."""
from functools import lru_cache
from fractions import Fraction as Q
from itertools import product
from math import prod
from pathlib import Path
import sys

G = 1000


def boundary(path):
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    assert lines[0].startswith("all dates N blocks changes 2888 221 1278")
    assert lines[2].startswith("first destructive")
    front = list(map(int, lines[3].split()))
    assert front[0] == 211 and front[-1] == 0 and len(front) == 105
    assert all(0 <= b < a for a, b in zip(front, front[1:]))
    return list(enumerate(front))


def packed(m, cap):
    k = cap or max(1, m)
    s, r = divmod(m, k)
    return [(k, s), (r, int(r != 0))]


@lru_cache(maxsize=1024)
def clean(y, d, k):
    """No detection in a single slot with k missed starts, q = 1/d."""
    den = G * d**k
    return den - y*(d**k-1), den


def terms(y, d, cap, points):
    # Numerator still needs (G-x)**e. The 20 tests a risk of 1/20.
    result = []
    for e, m in points:
        a, b = 20, G**e
        for k, s in packed(m, cap):
            if s:
                u, v = clean(y, d, k)
                a *= u**s
                b *= v**s
        result.append((e, a, b))
    return result


def ok(x, t):
    return all((G-x)**e * a <= b for e, a, b in t)


def grid(d, cap, points):
    """For each y keep the least feasible x, monotone as y increases."""
    best = None
    x = G
    for y in range(G+1):
        if not ok(G, terms(y, d, cap, points[:1])):
            continue
        t = terms(y, d, cap, points)
        assert ok(x, t)
        while x > 0 and ok(x-1, t):
            x -= 1
        key = 2888*x + 3109*y, x, y
        if best is None or key < best:
            best = key
    return best


def risk(x, y, d, cap, points):
    raw = terms(y, d, cap, points)
    return max((Q((G-x)**e * a, 20*b), (e, m))
               for (e, a, b), (_, m) in zip(raw, points))


def exhaustive():
    count = 0
    for cap in (1, 2, 3, 0):
        for d in (1, 2, 4):
            for y in (0, 40, 500, 989, G):
                for v in product(range((cap or 4)+1), repeat=4):
                    m = sum(v)
                    value = prod(Q(*clean(y, d, k)) for k in v)
                    target = prod(Q(*clean(y, d, k))**s for k, s in packed(m, cap))
                    assert value <= target
                    count += 1
    print("exhaustive allocations", count)


if __name__ == "__main__":
    points = boundary(sys.argv[1])
    exhaustive()
    for d in (4, 2, 1):
        for cap in (1, 3, 0):
            best = grid(d, cap, points)
            print("q 1/"+str(d), "cap", cap or "none")
            if best is None:
                print("infeasible")
                continue
            cost, x, y = best
            p, worst = risk(x, y, d, cap, points)
            print("x y expected", x/G, y/G, cost/G, "risk and active pair",
                  format(float(p), ".12g"), worst)
            a, b, c = grid(d, cap, [points[0], points[-1]])
            p, w = risk(b, c, d, cap, points)
            print("endpoints only", b/G, c/G, a/G, "joint risk and active pair",
                  format(float(p), ".12g"), w, "safe", p <= Q(1, 20))
