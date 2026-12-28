"""Checks chosen after the score. Uses the planned program. NumPy.
    python3 -I experiments/marmoset-call-again/posthoc.py DATA
"""
import os
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import marmosets as Q  # noqa: E402
S, T = Q.S, Q.T
root = sys.argv[1]
rng = np.random.default_rng(7)
J = S.JOINT


def by_units(F, f):
    """f(keep) for all, then without each unit: value and 95% half width."""
    us = sorted(set(F.u))
    j = np.array([f(F.u != d) for d in us])
    m = len(j)
    return f(np.ones(F.D.n, bool)), Q.t975(m) * np.sqrt((m - 1) / m * np.sum((j - j.mean()) ** 2))


for name, tags in (("WILD", T.wild(root, "real")), ("CAGE", T.cage(root, "real"))):
    D = T.data(tags)
    X = Q.bank(D, rng, 200)
    F = Q.Fast(D, X)
    y, quiet = D.y, X[0][:, 0] == 1
    gap = np.array([q[5] for q in D.pairs])
    print(f"\n=== {name}")

    print("1. What takes the plain difference away? Terms put in step by step")
    fx, k = D.fixed, len(D.types)
    kinds, days = fx[:, 7:7 + k], fx[:, 7 + k:]
    steps = [("nothing but the date", [days]), ("and the first call's kind", [kinds]), ("and whether she had just repeated", [fx[:, [0, 2]]]),
             ("and the silence", [fx[:, 3:5]]), ("and her own and the others' calls of the last minute", [fx[:, 5:6], X[0][:, 5:6]]),
             ("and overlaps", [X[0][:, 3:5]]), ("and the neighbours (as planned)", [fx[:, 1:2], fx[:, 6:7], X[0][:, 1:3]])]
    Z = []
    for what, more in steps:
        Z += more
        M = np.c_[(quiet * 1.)[:, None], np.hstack(Z)]
        e, w = by_units(F, lambda keep: (np.linalg.pinv(M[keep])[0] @ y[keep]))
        print(f"   {what:55s} {100 * e:+5.1f} ({100 * (e - w):+.1f} to {100 * (e + w):+.1f})")
    keep = lambda *drop: np.delete(np.c_[X[0], fx], drop, 1)
    for what, cols in (("all planned terms but the silence", (6 + 3, 6 + 4)), ("all planned terms but the others' last minute", (5,)),
                       ("all planned terms but the two neighbours", (1, 2))):
        M = keep(*cols)
        e, w = by_units(F, lambda q: (np.linalg.pinv(M[q])[0] @ y[q]))
        print(f"   {what:55s} {100 * e:+5.1f} ({100 * (e - w):+.1f} to {100 * (e + w):+.1f})")

    print("2. By silence: same type unanswered / answered")
    for a, b in ((0, 1.5), (1.5, 3), (3, 6), (6, 12), (12, 30)):
        i = (gap > a) & (gap <= b)
        print(f"   {a:>4} to {b:>4} s  {int(y[i & quiet].sum())}/{(i & quiet).sum()} ({100 * y[i & quiet].mean():.0f}%)   {int(y[i & ~quiet].sum())}/{(i & ~quiet).sum()} ({100 * y[i & ~quiet].mean():.0f}%)")

    print("3. Parts of the table, planned model")
    first = np.array([q[2].type for q in D.pairs])
    for what, i in [(f"first call {t}", first == t) for t, n in Counter(first).most_common(3)] + [("silence up to 10 s", gap <= 10), ("silence over 10 s", gap > 10)]:
        c = F.effects(y, i)[:, 0]
        e, w = by_units(F, lambda q: F.effects(y, i & q, slice(0, 1))[0, 0])
        print(f"   {what:22s} {i.sum():6d} pairs {100 * e:+5.1f} ({100 * (e - w):+.1f} to {100 * (e + w):+.1f}), chance {100 * np.median(c[1:]):+.1f} +- {196 * c[1:].std():.1f}, p {S.pvalue(c[1:], c[0]):.3f}")

    print("4. Her real calls with a difference planted: does the planned rule find it?")
    for d in (0, .05, .08, .10, .15, -.05, -.08, -.10, -.15):
        r = [F.judge(S.plant(y, X[0][:, 0], d, rng)) for _ in range(40 if d else 1)]
        c = Counter(x[1] for x in r)
        print(f"   {100 * d:+4.0f} points: " + ", ".join(f"{k} {100 * v / len(r):.0f}%" for k, v in c.most_common())
              + f"; above 5 points {100 * sum(x[3] == 'above 5' for x in r) / len(r):.0f}%; mean {100 * np.mean([x[2] for x in r]):+.1f}")

    print("5. Does the KIND of the answer matter? Last call of another before her second one")
    runs = S.sessions(tags)
    others = [[c for c in run if not c.own] for run in runs]

    def last_kind(shift=None):
        out = np.full(D.n, "", object)
        for i, q in enumerate(D.pairs):
            a, b, o = q[2], q[3], others[q[0]]
            if shift is None:
                z = [c.type for c in o if a.start + J < c.start < b.start - J]
            else:
                lo, hi = D.span[q[0]]
                z = [(t, c.type) for c in o for t in [lo + (c.start - lo + shift[q[0]] * (hi - lo)) % (hi - lo)] if a.start + J < t < b.start - J]
                z = [k for _, k in sorted(z)]
            out[i] = z[-1] if z else ""
        return out

    def split(kind):
        same, other = kind == first, (kind != first) & (kind != "")
        M = np.c_[same * 1., other * 1., X[0][:, 1:], fx]
        return lambda q: np.linalg.pinv(M[q])[:2] @ y[q], same, other
    f, same, other = split(last_kind())
    for what, i in (("nobody", quiet), ("same kind as hers", same), ("another kind", other)):
        print(f"   answered by {what:18s} repeats {int(y[i].sum())}/{i.sum()} ({100 * y[i].mean():.0f}%)")
    null = []
    for _ in range(100):
        g, _, _ = split(last_kind(rng.uniform(.05, .95, len(runs))))
        null.append(g(np.ones(D.n, bool)))
    null = np.array(null)
    for j, what in enumerate(("same kind against nobody", "another kind against nobody")):
        e, w = by_units(F, lambda q: f(q)[j])
        print(f"   {what:28s} {100 * e:+5.1f} ({100 * (e - w):+.1f} to {100 * (e + w):+.1f}), chance {100 * np.median(null[:, j]):+.1f} +- {196 * null[:, j].std():.1f}, p {S.pvalue(null[:, j], e):.3f}")
