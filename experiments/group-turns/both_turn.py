#!/usr/bin/env python3
"""Known and new encounters side by side and together, the counts of plan.md without a vote. python3 both_turn.py known new"""
import sys, time
import numpy as np
import turn as T

F = sys.argv[1:]; g = np.random.default_rng(4)
for name, a in (("net way", ("net",)), ("beyond what the past foretells", ("net", "past_whole", "foretold")), ("without the longest sinking line", ("others",)), ("only steep lines", ("steep",)), ("whales that leave the surface", ("leave",))):
    X = [T.table(f, *a) for f in F]
    for f, x in zip(F, X): T.tell(f"{name}, {f}", x)
    T.tell(f"{name}, together", {(i, c): v for i, x in enumerate(X) for c, v in x.items()}); d = [np.array([v - o.mean() for v, o, _ in x.values()]) for x in X]; b = d[1].mean() - d[0].mean(); q = g.choice(d[1], (20000, len(d[1]))).mean(1) - g.choice(d[0], (20000, len(d[0]))).mean(1); print(f"  {F[1]} less {F[0]}: {b:+.3f}, 95% limits {np.percentile(q, 2.5):+.3f} to {np.percentile(q, 97.5):+.3f}")

print("\nwhales that leave in the quarter hour after the moment, and those of them beyond the first, who may be the caller (T-2886 counted so)")
O = [m for m in T.OTHERS if abs(m) >= 900]
for name, how in (("all", lambda n: n), ("beyond the first", lambda n: max(n - 1, 0)), ("encounters with one or more", lambda n: min(n, 1))):
    X = []
    for f in F:
        x = {}
        for r in T.read(f):
            c = lambda m: float(how(int(((r["leave"] > m) & (r["leave"] <= m + 900)).sum()))); M = [m for m in O if T.whole(r, m - 1140., m + 1080.)]
            if T.whole(r, -1140., 1080.) and len(M) >= T.LEAST: x[f + r["encounter"]] = c(0), np.array([c(m) for m in M]), np.array(M)
        X.append(x)
    for f, x in (*zip(F, X), ("together", {**X[0], **X[1]})): print(f"  {sum(v for v, _, _ in x.values()):.0f} seen, {sum(o.mean() for _, o, _ in x.values()):.1f} at other moments", end=" | "); T.tell(f"{name}, {f}", x)

print("\nnew encounters whose day no known encounter shares (net way)")
K, N = [T.read(f) for f in F]; A = T.table(F[1], "net"); utc = lambda t: time.strftime("%Y%m%d", time.gmtime(t)); day = lambda r: utc(float(r["clock"])); span = lambda r: {utc(float(r["clock"]) + s) for s in (-T.BEFORE, T.LONG - T.BEFORE)}
print("dates are UTC, of the call itself and not of its file; the window of an encounter runs from 68 minutes before the call to 72 after it")
for name, far in (("no known call of any recorder on the date of the call", lambda r: all(day(k) != day(r) for k in K)), ("no date shared by the windows of the two", lambda r: all(not span(k) & span(r) for k in K)), ("no known encounter at the same recorder within 24 hours", lambda r: all(k["deployment"] != r["deployment"] or abs(float(k["clock"]) - float(r["clock"])) > 86400 for k in K)), ("the same, 72 hours", lambda r: all(k["deployment"] != r["deployment"] or abs(float(k["clock"]) - float(r["clock"])) > 259200 for k in K))):
    c = {r["encounter"] for r in N if far(r)}; T.tell(name, {e: v for e, v in A.items() if e in c})
