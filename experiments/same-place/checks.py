"""The checks named in the plan. python checks.py DIR"""
import sys

import numpy as np

import same_place as m


def line(name, Q, z, n=1999):
    if not len(Q.a):
        return print(f"  {name:44s} none")
    s, null, p = Q.test(z, np.random.default_rng(1), n)
    print(f"  {name:44s} {s:+.4f}, chance {null.mean():+.4f} ({np.percentile(null, 2.5):+.4f} to {np.percentile(null, 97.5):+.4f}), p {p:.4f}, p further {(1 + (null >= s).sum()) / (n + 1):.4f}; {len(Q.a)} dive pairs, {Q.v.max() + 1} visit pairs", flush=True)


d = m.load(sys.argv[1])
D = {w: m.dives(*v) for w, v in d.items()}
D = {w: v for w, v in D.items() if len(v) >= 20}
P = m.places(sys.argv[1], D)
z = np.log(np.concatenate([D[w][:, 2] for w in sorted(D)]))
line("as planned", m.Pairs(D, P), z)
for km in (.25, .5, 2, 4):
    line(f"within {km} km", m.Pairs(D, P, near=km), z)
for h in (6, 72, 168):
    line(f"at least {h} h apart", m.Pairs(D, P, apart=h), z)
line("one whale, both visits", m.Pairs(D, P, who="same"), z)
line("two whales", m.Pairs(D, P, who="other"), z)
G = m.pick(d)
shift = {w: int(np.flatnonzero(D[w][:, 0] == G[w][0, 0])[0]) for w in G}
C = np.array([P[x][i + shift[x]] for x, i, y, j in m.cases(G)] + [P[y][j + shift[y]] for x, i, y, j in m.cases(G)])
C = C[np.isfinite(C[:, 0])]
N = {w: np.where((np.hypot(*(v[:, None] - C[None]).transpose(2, 0, 1)).min(1) <= 5)[:, None], v, np.nan) for w, v in P.items()}
line("both visits within 5 km of T-1566", m.Pairs(D, N), z)
Q = m.Pairs(D, N)                                        # after the score: one of the two dives is of 27 to 29 March 2007
t = np.concatenate([D[w][:, 0] for w in sorted(D)])
k = np.minimum(t[Q.a], t[Q.b]) < m.STOP
Q.v = np.unique(Q.v[k], return_inverse=True)[1]
Q.a, Q.b, Q.beside = Q.a[k], Q.b[k], [(p[k], q[k], o[k]) for p, q, o in Q.beside]
line("  and one of them in the days of T-1566", Q, z)
top = np.log(np.concatenate([[v[1][(v[0] >= a) & (v[0] < b)].max() for a, b, _ in D[w]] for w, v in sorted(d.items()) if w in D]))
line("greatest depth", m.Pairs(D, P), top)
for w in sorted(D):
    line(f"without {w}", m.Pairs({k: v for k, v in D.items() if k != w}, P), np.log(np.concatenate([D[k][:, 2] for k in sorted(D) if k != w])), 499)
