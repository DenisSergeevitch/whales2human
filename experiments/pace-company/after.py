"""Looks after the score. Uses score.py. The first four were named in plan.md, the others came afterwards.

Usage: python3 -I experiments/pace-company/after.py pacific_coda_data.csv"""
import importlib.util
import pathlib
import sys
from collections import defaultdict

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
F = importlib.util.module_from_spec(spec)
spec.loader.exec_module(F)          # score.py refuses a file with another SHA-256
DEALS = 2000


def look(name, D, i, j, k, s, rng, p=True):
    if s.sum() < 8:
        return print(f"{name}: {s.sum()} pairs, too few")
    r, q, _ = F.test(D, i[s], j[s], k[s], rng, DEALS if p else 1)
    print(f"{name}: {s.sum()} pairs, link {r:+.3f}" + (f", p {q:.4f}" if p else ""))
    return r


def main():
    calls = F.load(sys.argv[1])
    days, _ = F.ordered(calls)
    rng = np.random.default_rng(F.SEED)
    far = lambda D, i, j, least=2: np.abs(D.clicks[i] - D.clicks[j]) >= least
    print("NAMED IN THE PLAN")
    for size in (10, 40):
        F.BLOCK = size
        D = F.Data(days)
        i, j, k, _ = D.ks(D.tables())
        look(f"blocks of {size}", D, i, j, k, far(D, i, j), rng)
    F.BLOCK = 20
    D = F.Data(days)
    T = D.tables()
    i, j, k, n = D.ks(T)
    f = far(D, i, j)
    clan = [days[d][0]["clan"] for d, _, _ in D.days]
    print("days by clan", {c: clan.count(c) for c in sorted(set(clan))})
    for c in sorted(set(clan)):
        a, b, m, _ = D.ks([t for t, x in zip(T, clan) if x != c])
        look(f"without {c}", D, a, b, m, far(D, a, b), rng)
    for c in sorted(set(clan)):
        a, b, m, _ = D.ks([t for t, x in zip(T, clan) if x == c])
        look(f"only {c}", D, a, b, m, far(D, a, b), rng)
    r = [(F.link(k[s], D.pace, D.clicks, i[s], j[s], False), D.types[t]) for t in sorted(set(i[f]) | set(j[f])) for s in [f & (i != t) & (j != t)]]
    print(f"without any one type: {min(r)[0]:+.3f} (without {min(r)[1]}) to {max(r)[0]:+.3f}")
    boot = []
    for _ in range(300):
        a, b, m, _ = D.ks([T[x] for x in rng.integers(0, len(T), len(T))])
        s = far(D, a, b)
        boot.append(F.link(m[s], D.pace, D.clicks, a[s], b[s], False))
    print("days drawn anew: {:+.3f} to {:+.3f}".format(*np.quantile(boot, [.025, .975])))

    print("THOUGHT OF AFTERWARDS")
    look("three clicks apart or more", D, i, j, k, far(D, i, j, 3), rng)
    look("four clicks apart or more", D, i, j, k, far(D, i, j, 4), rng)
    # A call that lost its first or last clicks keeps its pace. Leave out pairs in which the shorter could be a piece of the longer.
    gaps = defaultdict(list)
    for r in F.csv.DictReader(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8-sig").splitlines()):
        m = int(r["nclicks"])
        if r["coda_type"] in D.types:
            gaps[r["coda_type"]].append([float(r[f"ICI{x}"]) for x in range(1, m)])
    med = {}
    for t, v in gaps.items():
        size = max(sorted({len(g) for g in v}), key=lambda q: sum(len(g) == q for g in v))
        med[t] = np.median([g for g in v if len(g) == size], axis=0)
    for limit in (.15, .25, .4):
        piece = []
        for a, b in zip(i, j):
            x, y = sorted((med[D.types[a]], med[D.types[b]]), key=len)
            off = [np.abs(np.log(x / y[s:s + len(x)])).max() for s in range(len(y) - len(x) + 1)]
            piece.append(min(off) < limit)
        piece = np.array(piece)
        look(f"without pairs in which every gap of the shorter fits a stretch of the longer within {limit:.2f} in log", D, i, j, k, f & ~piece, rng)
    even = np.array([np.ptp(np.log(med[t])) < .25 for t in D.types])
    look("pairs with at least one uneven type", D, i, j, k, f & ~(even[i] & even[j]), rng)
    look("both types uneven", D, i, j, k, f & ~even[i] & ~even[j], rng)
    long = np.array([np.log(med[t].sum()) for t in D.types])
    x = np.abs(long[i] - long[j])[f]
    y = np.abs(D.pace[i] - D.pace[j])[f]
    print(f"link of K with the difference in whole length {F.corr(F.rank(k[f]), F.rank(x)):+.3f}, with pace {F.corr(F.rank(k[f]), F.rank(y)):+.3f}, between the two {F.corr(F.rank(x), F.rank(y)):+.3f}")
    q = np.quantile(y, [1 / 3, 2 / 3])
    for word, s in (("alike in pace", y <= q[0]), ("between", (y > q[0]) & (y <= q[1])), ("unlike", y > q[1])):
        print(f"pairs {word}: {s.sum()}, factor in pace {np.exp(np.median(y[s])):.2f}, middle K {np.median(k[f][s]):+.2f}")


if __name__ == "__main__":
    main()
