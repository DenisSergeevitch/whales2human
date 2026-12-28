"""Exact unit capacity, including the two ends of each block."""
import importlib.util
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import sys
import numpy as np


def lib(file):
    spec = importlib.util.spec_from_file_location(file, Path(__file__).with_name(file+".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


base = lib("bounds")
audit = lib("risk")
T = base.SCALE
INF = 10**15


def costs(n, a, ends, s, m):
    """Minimum at exact m given the two endpoints, composition and switches."""
    assert n+m.shape[1] < 30000
    r = (s+ends)//2
    one = a + r
    zero = n+1+s-one
    lower = np.maximum(0, m-zero)
    upper = np.minimum(m, one)
    size = n+m
    choose = np.clip(size//2-a, lower, upper)

    def cost(c, extra):
        b = a+c
        val = (s+extra)*T + (-2*T*b*(size-b)) // size
        return np.where((c >= 0) & (c <= m) & (s < 10000), val, INF)

    vals = [cost(choose, 0)]
    for i in range(1, ends+1):
        vals.append(cost(lower-i, i))
    for i in range(1, 3-ends):
        vals.append(cost(upper+i, i))
    return np.minimum.reduce(vals)


def limited(w, E, M):
    n = len(w)
    e = min(E, n//2)
    a = np.arange(n+1, dtype=np.int64)[:, None]
    m = np.arange(min(M, n+1)+1, dtype=np.int64)[None, :]
    out = np.full((e+1, m.size), INF, dtype=np.int64)
    for first in (0, 1):
        if (first ^ w[0]) > e:
            continue
        state = np.full((2, e+1, n+1), 10000, dtype=np.int32)
        state[first, first ^ w[0], first] = 0
        for bit in w[1:]:
            nxt = np.full_like(state, 10000)
            for x in (0, 1):
                f = bit ^ x
                best = np.minimum(state[x], state[1-x]+1)
                nxt[x, f:, x:] = best[:e+1-f, :n+1-x]
            state = nxt
        for last in (0, 1):
            for f, s in enumerate(state[last]):
                val = costs(n, a, first+last, s.astype(np.int64)[:, None], m)
                out[f] = np.minimum(out[f], val.min(axis=0))
    return out


def solve(words, e, m):
    dp = np.zeros((e+1, m+1), dtype=np.int64)
    for w in words:
        dp = base.combine(dp, limited(w, e, m))
    return dp


def check():
    cnt = 0
    for n in range(1, 6):
        for w in product((0, 1), repeat=n):
            # Enumerate all insertions in the n+1 distinct slots.
            best = np.full((n+1, n+2), INF, dtype=np.int64)
            for v in product((0, 1), repeat=n):
                f = sum(x != y for x, y in zip(v, w))
                for slots in product((0, 1, None), repeat=n+1):
                    full = [x for pair in zip(slots, v+(None,)) for x in pair if x is not None]
                    length, a = len(full), sum(full)
                    score = base.changes(full)*T - ((2*T*a*(length-a)+length-1)//length)
                    best[f, length-n] = min(best[f, length-n], score)
                    cnt += 1
            got = limited(w, n, n+1)
            assert np.array_equal(got, best[:len(got)])
    print("exhaustive insertions", cnt)


def assess(dp, count):
    assert not np.any((dp <= 0) & (dp > -count))
    end = int(np.argmax(dp[:, 0] <= 0))
    assert end > 0
    points = [(e, int(np.argmax(row <= 0))) for e, row in enumerate(dp[:end+1])
              if row[-1] <= 0]
    print("first E in range, last E, M threshold at first", points[0], end, points[0][1])
    print("first destructive M, starting E", points[0][0])
    print(*(m for e, m in points))
    front = audit.boundary(Path(__file__).with_name("bounds.txt"))
    for d in (4, 2):
        cost, x, y = audit.grid(d, 1, [front[0], front[-1]])
        p, w = audit.risk(x, y, d, 1, points)
        t = 1-Q(y, 1000)*(1-Q(1, d))
        tail = t**dp.shape[1]
        assert tail < Q(1, 20)
        print("q", "1/"+str(d), "axes grid", x/1000, y/1000,
              "worst through 220", round(float(p), 10), w,
              "beyond at most", round(float(tail), 10),
              "safe", max(p, tail) <= Q(1, 20))


if __name__ == "__main__":
    check()
    words = sum(base.data(Path(sys.argv[1])), [])
    assess(solve(words, 104, 220), len(words))
