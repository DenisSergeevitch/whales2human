"""Second test: codas listed while the whales come up, where tags hear. Fixed window, so the length of the rest gives no advantage.

before.py S06 retag.csv --plan   support and power; cue and ending are never joined
before.py S06 retag.csv          the score
Rules: plan-2.md. Counts only.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import calling_together as m  # noqa: E402

BEFORE, AFTER = 600.0, 60.0


def cue(codas, r, before=BEFORE, after=AFTER):
    return m.called(codas, r[1], r[2] - before, r[2] + after)


def deal(k, y, day):
    """Joint stays with a cue, against all ways to deal the joint departures out within each date (exact)."""
    total, dist = 0, np.array([1.])
    from math import comb
    for d in sorted(set(day)):
        i = day == d
        n, c, j = int(i.sum()), int(k[i].sum()), int(y[i].sum())
        dist = np.convolve(dist, [comb(c, a) * comb(n - c, j - a) / comb(n, j) if j - a >= 0 else 0 for a in range(min(c, j) + 1)])
        total += c * j / n
    s = int((k & y).sum())
    return s, total, dist[s:].sum(), dist[:s + 1].sum()


def show(name, k, y, day):
    s, e, up, down = deal(k, y, day)
    print(f"{name}: together {s} of {y.sum()} with a coda, apart {(k & ~y).sum()} of {(~y).sum()}; joint with a coda by chance {e:.1f}, p as many {up:.4f}, as few {down:.4f}")
    return s, up


def main():
    D, C = m.load(sys.argv[1], sys.argv[2], m.OLD)
    R = m.shared(D, m.OLD)
    y, day = np.array([r[4] < m.TOGETHER for r in R]), np.array([r[0] for r in R])
    k = np.array([cue(C, r) for r in R])
    if sys.argv[3:] == ["--plan"]:
        print(f"known dates: {k.sum()} of {len(R)} stays hold a coda in the window")
        rng = np.random.default_rng(3)
        for a, b in ((.32, .32), (.6, .15), (.8, .1), (.9, .05)):
            p = [deal(rng.random(len(y)) < np.where(y, a, b), y, day)[2] for _ in range(4000)]
            print(f"  a coda before {a:.0%} of joint and {b:.0%} of other stays: shown in {np.mean(np.array(p) <= .05):.0%}")
        return
    s, p = show("C. known dates, coda from 10 min before both are up to 1 min after", k, y, day)
    for d in sorted(set(day)):
        i = day == d
        print(f"   {d}: together {(k & y & i).sum()} of {(y & i).sum()}, apart {(k & ~y & i).sum()} of {(~y & i).sum()}")
    for d in sorted(set(day[y])):
        show(f"   without {d}", k[day != d], y[day != d], day[day != d])
    N, CN = m.load(sys.argv[1], sys.argv[2], m.NEW)
    Q = m.shared(N, m.NEW)
    q = np.array([cue(CN, r) for r in Q])
    print(f"D. new dates: {q.sum()} of {len(Q)} stays with a coda in the window, none of the {len(Q)} ended together")
    print(f"   known share of joint endings after a cue {s} of {k.sum()}; chance of none in {q.sum()}: {m.fail_chance(int(q.sum()), s, int(k.sum())):.4f}")
    print("   by date: " + ", ".join(f"{d} {sum(a for a, r in zip(q, Q) if r[0] == d)} of {sum(r[0] == d for r in Q)}" for d in m.NEW))
    print("no decision")
    for b, a in ((300, 60), (900, 60), (600, 0)):
        show(f"   window {b} s before to {a} s after", np.array([cue(C, r, b, a) for r in R]), y, day)
    # the rival: did they already come up together?
    up = []
    for r in R:
        s0 = [min((x[0] for x in m.rests(t, *D[t], m.OLD) if x[0] <= r[2] + 1 and x[1] >= r[3] - 1), key=lambda v: abs(v - r[2])) for t in r[1]]
        up.append(abs(s0[0] - s0[1]))
    up = np.array(up)
    for w in (60, 120, 300):
        show(f"   rival, came up within {w} s of each other, in place of a coda", up <= w, y, day)
    w = up <= 120
    print(f"   coda among those that came up within 120 s: together {(k & y & w).sum()} of {(y & w).sum()}, apart {(k & ~y & w).sum()} of {(~y & w).sum()}")


if __name__ == "__main__":
    main()
