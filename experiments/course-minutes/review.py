"""After an internal review: short windows, single dates and the width of the link, on whole compasses. review.py S06"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import heading_turn as h


def windows(a):
    R, w = a
    rng, todo = np.random.default_rng(21), h.mates(R)
    T = h.tables(h.news(R, w)[0], todo, w)
    out = []
    say = lambda name, X: out.append("  %s: %+.3f, by chance %+.3f, p %.4f, %d moments" % ((name,) + (lambda q: (q[0], q[2], q[1]))(h.test(X, rng, 4999)) + (sum(x[4] for x in X),)))
    say(f"{w // 60} min, all six pairs", T)
    dates = sorted({x[0][:8] for x in T})
    if w in (120, 600):
        for d in dates:
            say(f"{w // 60} min, without {d}", [x for x in T if not x[0].startswith(d)])
    if w == 600:
        for d in dates:
            only = [x for x in T if x[0].startswith(d)]
            say(f"{w // 60} min, only {d}", only)
            if len(only) == 1:                                                   # one pair: every alignment once, repeated draws make p too small
                r = only[0][1] / np.sqrt(only[0][2] * only[0][3])
                out.append(f"    each of its {len(r) - 1} other alignments once: {(r[1:] >= r[0]).sum()} as large, p {(1 + (r[1:] >= r[0]).sum()) / len(r):.3f}")
        say("10 min, 090 and 091 together", [x for x in T if x[0][:8] in ("sw15_090", "sw15_091")])
    if w >= 600:
        N, row = h.news(R, w)[0], []
        for lag in (0, 300, 600, 900, 1200, 1800):
            d = np.zeros(3)
            for a, b, _ in todo:
                for x, y in ((a, b), (b, a)):
                    k = [t for t in N[x] if t + lag in N[y]]
                    if k:
                        A, B = np.array([N[x][t] for t in k]), np.array([N[y][t + lag] for t in k])
                        d += (A * B).sum(), (A * A).sum(), (B * B).sum()
            row.append(f"{lag // 60}: {d[0] / np.sqrt(d[1] * d[2]):+.2f}")
        out.append(f"  {w // 60} min windows, minutes between the whales: " + ", ".join(row))
    return "\n".join(out)


if __name__ == "__main__":
    R = {k: v for k, v in h.load(sys.argv[1]).items() if k not in ("sw14_119b", "sw16_133b")}
    with ProcessPoolExecutor(4) as ex:
        for s in ex.map(windows, [(R, w) for w in (60, 120, 180, 600, 1200, 1800)]):
            print(s)
