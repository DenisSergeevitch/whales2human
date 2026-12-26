"""After the review: which couples of calls fill the steps before and after an arrival?   python3 -I after_review.py FOLDER
A call of the listener that falls s seconds from an arrival is also seen from the other whale, about -(s + 2 x travel time) from the arrival there."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import panama as P

folder = sys.argv[1]
tr = P.tracks(P.places(folder))
sec = lambda s: P.DAY - 43200 + sum(int(a) * m for a, m in zip(s.split(":"), (3600, 60, 1)))
CLEAR = [(1, "15:36:02"), (0, "15:59:15"), (1, "16:20:12"), (1, "16:45:01"), (0, "17:18:15"), (1, "17:22:50"), (0, "17:34:52"), (2, "18:22:38"), (0, "18:59:53")]
WEAK = [(1, "16:24:26"), (0, "17:10:11"), (2, "18:50:26"), (0, "19:15:59"), (0, "20:26:02")]


def back(F):
    return [tuple(np.array(sorted([*zip(*tr[i])] + [(sec(s), np.interp(sec(s), tr[i][0], tr[i][1]), np.interp(sec(s), tr[i][0], tr[i][2])) for k, s in F if k == i])).T) for i in range(3)]


def views(T):
    """(s from the arrival, couple, earlier than sound travels) for every call of a listener within 70 s of an arrival, same entry rules as panama.rows"""
    out = []
    for i in range(3):
        for j in range(3):
            if i != j:
                (ta, xa, ya), (tb, xb, yb) = T[i], T[j]
                for u, x, y in zip(tb, xb, yb):
                    d = np.hypot(np.interp(u, ta, xa) - x, np.interp(u, ta, ya) - y)
                    a = u + d / P.C
                    n = lambda t, lo, hi: ((t >= lo) & (t < hi)).sum()
                    if P.KM[0] <= d < P.KM[1] and a - P.EDGE >= ta[0] and a + P.EDGE <= ta[-1] and n(ta, a - P.EDGE, a + P.EDGE) < 8 and n(tb, u - P.EDGE, u + P.EDGE) < 9:
                        out += [(t - a, tuple(sorted(((i, round(t, 1)), (j, round(u, 1))))), -2 * d / P.C <= t - a < 0) for t in ta if -70 <= t - a < 60]
    return out


for name, F in (("the list alone", []), ("with the 9 clear finds", CLEAR), ("with all 14 finds", CLEAR + WEAK)):
    v = views(back(F))
    print(name)
    k = [c for s, c, w in v if w]
    print(f"   neither whale can have heard the other: {len(k)} counts, {len(set(k))} couples of calls")
    for lo, hi in ((-60, -30), (-30, 0), (0, 10), (-30, 10), (10, 40), (40, 60)):
        k = [c for s, c, w in v if lo <= s < hi]
        print(f"   {lo} to {hi} s from the arrival: {len(k)} counts, {len(set(k))} couples")
