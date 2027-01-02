"""Construct adverse tables and replay every proposed change without exporting rows."""
from fractions import Fraction as Q
import importlib.util
from pathlib import Path
import sys
import numpy as np


def module(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(name+".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


base = module("bounds")
audit = module("risk")
E, M = 60, 180
INF = 10**15
T = base.SCALE


def layers(w):
    n = len(w)
    e = min(E, n//2)
    a = np.full((n+1, 2, e+1, n+1), 10000, dtype=np.int16)
    a[0, :, 0, 0] = 0
    for i, bit in enumerate(w):
        for v in (0, 1):
            f = bit ^ v
            t = np.minimum(a[i, v], a[i, 1-v]+1)
            a[i+1, v, f:, v:] = t[:e+1-f, :n+1-v]
    return a


def options(w, k):
    n = len(w)
    best = layers(w)[-1].min(axis=0).astype(np.int64)
    units = np.arange(M//k+1, dtype=np.int64)[None, :]
    size = n + k*units
    minor = np.minimum(np.arange(n+1), np.arange(n, -1, -1))[:, None]
    b = minor + k*units
    cost = (-2*T*b*(size-b)) // size
    results, indices = [], []
    for s in best:
        # Either one chunk next to a constant word at its endpoint, or
        # chunks matching the less numerous bit, at most one per slot.
        limit = np.where(minor == 0, 1, minor + (s[:, None]+1)//2)
        bonus = (minor == 0) & (units > 0)
        feasible = (units <= limit) & (s[:, None] < 10000)
        total = np.where(feasible, (s[:, None]+bonus)*T + cost, INF)
        results.append(total.min(axis=0))
        indices.append(total.argmin(axis=0))
    return np.array(results), np.array(indices)


def realize(w, f, ones, groups, k):
    a = layers(w)
    n = len(w)
    left = ones
    edits = f
    v = int(a[-1, :, f, ones].argmin())
    switches = a[-1, v, f, ones]
    rev = []
    for i in range(n, 0, -1):
        rev.append(v)
        cost = a[i, v, edits, left]
        left -= v
        edits -= int(w[i-1] != v)
        if a[i-1, v, edits, left] != cost:
            v = 1-v
            assert a[i-1, v, edits, left]+1 == cost
    kept = tuple(rev[::-1])
    assert sum(kept) == ones and base.changes(kept) == switches
    assert sum(x != y for x, y in zip(kept, w)) == f
    add = int(ones <= n//2)
    slots = [j for j in range(n+1)
             if (j and kept[j-1] == add) or (j < n and kept[j] == add)]
    if not slots:
        slots = [0]
    assert len(slots) >= groups
    chosen = set(slots[:groups])
    full, observed = [], []
    for i in range(n+1):
        if i in chosen:
            full.extend([add]*k)
        if i < n:
            observed.append(len(full))
            full.append(kept[i])
    assert tuple(full[i] for i in observed) == kept
    assert len(full) == n + k*groups and len(chosen) == groups
    return base.changes(full) - Q(2*sum(full)*(len(full)-sum(full)), len(full))


def exact_join(dp, opt):
    result = np.full_like(dp, INF)
    for f, row in enumerate(opt):
        for u in np.flatnonzero(row < INF):
            part = result[f:, u:]
            np.minimum(part, dp[:part.shape[0], :part.shape[1]]+row[u], out=part)
    return result


def build(words, k):
    dp = np.full((E+1, M//k+1), INF, dtype=np.int64)
    dp[0, 0] = 0
    history = [dp]
    opts = []
    for w in words:
        values, idx = options(w, k)
        opts.append((values, idx))
        history.append(exact_join(history[-1], values))
    assert not np.any((history[-1] <= 0) & (history[-1] > -len(words)))
    return history, opts


def witness(words, k, history, opts, e, m):
    assert m % k == 0
    u = m//k
    target = history[-1][e, u]
    assert target <= -len(words)
    score = Q(0)
    for i in reversed(range(len(words))):
        values, idx = opts[i]
        chosen = None
        for f in range(min(e+1, len(values))):
            a = values[f, :u+1]
            b = history[i][e-f, u::-1]
            hits = np.flatnonzero(a+b == history[i+1][e, u])
            if len(hits):
                chosen = f, int(hits[0])
                break
        assert chosen is not None
        f, units = chosen
        s = realize(words[i], f, int(idx[f, units]), units, k)
        assert s*T // 1 == values[f, units]
        score += s
        e -= f
        u -= units
    assert e == u == 0 and score < 0
    assert int(target) <= score*T < int(target)+len(words)
    return score


def run(k, words, front):
    h, opts = build(words, k)
    coords = [(int(e), int(u*k)) for e, u in zip(*np.where(h[-1] <= -len(words)))]
    print("cap", k, "grouped construction at (41,105)", (41, 105) in coords)
    for d in (4, 2):
        _, x, y = audit.grid(d, k, [front[0], front[-1]])
        risk, (e, m) = audit.risk(x, y, d, k, coords)
        score = witness(words, k, h, opts, e, m)
        exact = Q(1000-x, 1000)**e * (1-Q(y, 1000)*(1-Q(1, d**k)))**(m//k)
        assert risk == exact
        print("q", "1/"+str(d), "x y", x/1000, y/1000, "rows misses", e, m,
              "score", round(float(score), 9), "pass", round(float(risk), 10),
              "exceeds .05", risk > Q(1, 20))


if __name__ == "__main__":
    words = sum(base.data(Path(sys.argv[1])), [])
    front = audit.boundary(Path(__file__).with_name("bounds.txt"))
    for k in (1, 3):
        run(k, words, front)
