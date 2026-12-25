"""Two more checks chosen after the score. Uses the planned program. NumPy.
    python3 -I experiments/marmoset-call-again/posthoc2.py DATA
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import marmosets as Q  # noqa: E402
S, T = Q.S, Q.T
rng = np.random.default_rng(8)
for name, tags in (("WILD", T.wild(sys.argv[1], "real")), ("CAGE", T.cage(sys.argv[1], "real"))):
    D = T.data(tags)
    X = Q.bank(D, rng, 200)
    print(f"\n=== {name}")
    D.fixed = np.delete(D.fixed, [3, 4], 1)          # the two terms for the silence between her calls
    c = Q.Fast(D, X).effects(D.y)[:, 0]
    print(f"without the terms for the silence: {100 * c[0]:+.1f} points; others moved in time {100 * np.median(c[1:]):+.1f} +- {196 * c[1:].std():.1f}, p {S.pvalue(c[1:], c[0]):.3f}")

    runs = S.sessions(tags)
    ends = [np.array([a.end for a in r if a.own]) for r in runs]
    first = [np.array([(b.start if b else np.inf) for a, b in zip(o, o[1:] + [None])]) for o in ([c for c in r if c.own] for r in runs)]
    span = [(r[0].start, max(c.end for c in r)) for r in runs]
    oth = [np.sort([c.start for c in r if not c.own]) for r in runs]

    def answered(shift, lo, hi):
        n = 0
        for e, f, (a, b), o, s in zip(ends, first, span, oth, shift):
            if len(o) and len(e):
                o = np.sort(a + (o - a + s * (b - a)) % (b - a)) if s else o
                n += np.sum(np.searchsorted(o, np.minimum(e + hi, f)) > np.searchsorted(o, np.minimum(e + lo, f)))
        return n
    calls = sum(map(len, ends))
    for lo, hi in ((0, 1), (1, 3), (3, 10)):
        real = answered(np.zeros(len(runs)), lo, hi)
        null = np.array([answered(rng.uniform(.05, .95, len(runs)), lo, hi) for _ in range(300)])
        print(f"another calls {lo} to {hi} s after her call ends and before her next one: {real} of {calls} calls; others moved in time {null.mean():.0f} ({np.percentile(null, 2.5):.0f} to {np.percentile(null, 97.5):.0f})")
