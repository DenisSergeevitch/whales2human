#!/usr/bin/env python3
"""What could this study detect? Planted answers: the real times of the calls, callers put in by lot after a rule, likenesses drawn from the calls of the Gulf. No voice of the test is opened.

    python3 plant.py calls.csv [looks.csv]      a table with the times of the calls of the test, and the words of the blind look: recorders that lost their vote are left out
"""
import sys, types
import numpy as np
import next as nx

RULES = (("as off Dominica", .31, .67), ("as there, half of the calls missed", .34, .62), ("half of that step", .40, .58), ("no step", .55, .55), ("as in the Gulf", .58, .45))
TRIES, DRAWS = 200, 600


def times(calls, out=()):
    """Pairs of calls up to five minutes apart: encounter, silence, whether one follows the other."""
    R = sorted((r["deployment"], float(r["clock"]), sum(map(float, r["gaps"].split())) / 1e3) for r in nx.tables(calls) if r["deployment"] not in out); e, of, q, one = -1, [], [], []
    for i, (d, a, long) in enumerate(R):
        if not i or R[i - 1][0] != d or a - R[i - 1][1] >= nx.APART: e += 1
        for j in range(i + 1, len(R)):
            if R[j][0] != d or R[j][1] - a - long >= nx.LATER[1]: break
            of.append(e); q.append(R[j][1] - a - long); one.append(j == i + 1)
    return e + 1, len(R), np.array(of), np.array(q), np.array(one)


def main(table, looks=None):
    n, calls, of, q, one = times(table, nx.no_vote(nx.tables(looks)) if looks else ()); G = nx.Calls("gulf.csv", "gulf-voices-1.csv,gulf-voices-2.csv"); A = nx.Alone("gulf-alone.csv"); keeps = A.keeps(); g = np.random.default_rng(0); later = {e: np.flatnonzero(G.near(nx.LATER) & (G.of == e)) for e in range(G.n)}; mine = {e: np.flatnonzero(G.at == e) for e in range(G.n)}; good = [e for e in range(G.n) if len(mine[e]) >= 5 and len(later[e]) >= 10]
    a, b = (np.bincount(of[one & (q >= x[0]) & (q < x[1])], minlength=n) for x in (nx.SHORT, nx.LONG)); print(f"{calls} calls in {n} encounters: {a.sum()} next calls after {nx.SHORT[0]} to {nx.SHORT[1]} s in {(a > 0).sum()} encounters, {b.sum()} after {nx.LONG[0]} to {nx.LONG[1]} s in {(b > 0).sum()}, both in {((a > 0) & (b > 0)).sum()}")
    use = ((a > 0) & (b > 0))[of] & ((one & (q >= nx.SHORT[0]) & (q < nx.LONG[1])) | ((q >= nx.LATER[0]) & (q < nx.LATER[1]))); of, q, one = of[use], q[use], one[use]; kept = keeps[np.minimum(np.searchsorted([c[1] for c in nx.CLASSES], q, "right"), len(keeps) - 1)]
    for name, s, l in RULES:
        W, X = [], []
        for t in range(TRIES):
            from_ = g.choice(good, n); like, top = np.zeros(len(q)), np.zeros(len(q)); same = one & (g.random(len(q)) < np.where(q < nx.SHORT[1], s, l))
            for e in np.unique(of):
                k = np.flatnonzero(of == e); c = g.choice(mine[from_[e]], len(k)); o = g.choice(later[from_[e]], len(k)); like[k] = np.where(same[k], G.half[c] * kept[k], G.like[o]); top[k] = np.where(same[k], G.half[c], G.top[o])
            F = types.SimpleNamespace(n=n, of=of, quiet=q, next=one, like=like, top=top, near=lambda p: (q >= p[0]) & (q < p[1])); r = nx.step(F, A, DRAWS); W.append(nx.verdict(r).split(",")[0]); X.append((r["step"][0], *nx.limits(r["step"][1:])))
        X = 100 * np.array(X); print(f"   {name + ':':36} true step {100 * (l - s):+.0f}, found {X[:, 0].mean():+.0f} (scatter {X[:, 0].std():.0f}, limits {np.diff(X[:, 1:]).mean() / 2:.0f} either way); " + ", ".join(f"{w.lower()} {W.count(w) / TRIES:.0%}" for w in sorted(set(W))))


if __name__ == "__main__": main(*sys.argv[1:3])
