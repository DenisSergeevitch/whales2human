#!/usr/bin/env python3
"""Counts asked for by the independent check, after everything else, without a vote.   python3 extra.py DATA A.csv B.csv"""
import io, contextlib, pathlib, sys
exec(open(pathlib.Path(__file__).parent / "attack.py").read().split('sets("as counted")')[0])
UP = [q for q in OLD if q["up"]]; GROUPS = (("first count", UP), ("fresh", NEW), ("together", ALL))


def split(s):
    """Ridges with a mirror in the sound turned round (click and echo are both loud enough to lead) and ridges without. For those with one also the score there."""
    k = np.zeros(len(s.r), bool); g = np.full(len(s.r), np.nan)
    for i, r in enumerate(s.r):
        q = np.flatnonzero((np.abs(s.b[:, 0] - r[0]) <= 8) & (np.abs(s.b[:, 1] - r[1]) <= 15))
        if len(q): k[i] = True; g[i] = s.b[q, 3].max()
    return k, g


H = {id(s): split(s) for s in [*C.values(), *B.values()]}
def part(s, m, mirror): t = s.r[:, 0]; q = (t > m + FROM) & (t <= m + TO) & (H[id(s)][0] == mirror); return L.net(s.r[q, 2], K)
print("-- ridges with and without a mirror in the sound turned round")
for mirror in (True, False):
    w = "with a mirror" if mirror else "forward only"; P["part"] = np.array([part(B[n], m, mirror) for n, m in zip(P["block"], P["m"])])
    for q in ALL: q["part"] = part(q["s"], q["m"], mirror)
    for name, Q in GROUPS: go(f"{w} | {name}", Q, F=none, what="part")
print("   the same turned round, planned, mirror images left in")
for q in ALL: q["whole_back"] = q["s"].way(q["m"] + FROM, q["m"] + TO, q["s"].b)
P["whole_back"] = np.array([B[n].way(m + FROM, m + TO, B[n].b) for n, m in zip(P["block"], P["m"])])
for name, Q in GROUPS: go(f"turned round, all | {name}", Q, F=none, what="whole_back")
print("\n-- is a line with a mirror an echo? An echo is fainter than its click, so the line should stand out more forward than turned round. Equal clicks of a train would stand out alike.")
for name, Q in GROUPS:
    d, n = [], 0
    for q in Q:
        s, t = q["s"], q["s"].r[:, 0]; k, g = H[id(s)]; w = (t > q["m"] + FROM) & (t <= q["m"] + TO) & k & (s.r[:, 2] >= L.TURN - 1e-4)
        if w.sum() >= 4: d.append((s.r[w, 3] - g[w]).mean()); n += int(w.sum())
    d = np.array(d); print(f"{name}: {n} sinking ridges in {len(d)} cases, score forward less turned round {d.mean():+.2f} (+- {1.96 * d.std() / len(d) ** .5:.2f}), forward stronger in {np.mean(d > 0):.0%} of the cases")
give(ALL, P, ok, S); print("\n-- of 100 lines (ridges added up over cases)")
for name, Q in GROUPS:
    Q = [q for q in Q if len(q["with"]) >= FEWEST]; f = lambda s, m: (lambda w: np.array([(w >= .3 - 1e-4).sum(), (w <= -.3 + 1e-4).sum(), len(w)]))(s.r[(s.r[:, 0] > m + FROM) & (s.r[:, 0] <= m + TO), 2]); a_ = sum(f(q["s"], q["m"]) for q in Q); b_ = sum(f(B[P["block"][i]], P["m"][i]) for q in Q for i in q["with"]); print(f"{name}: after calls {100 * a_[0] / a_[2]:.0f} sink and {100 * a_[1] / a_[2]:.0f} rise, after like moments {100 * b_[0] / b_[2]:.0f} and {100 * b_[1] / b_[2]:.0f}")
    d = np.array([q["y"] - P["y"][q["with"]].mean() for q in Q]); print(f"   single cases: median {np.median(d):+.3f}, above zero {np.mean(d > 0):.0%}")
print("\n-- like moments with marks")
def marks(lo, hi): return np.array([((B[n].codas[:, 0] > m + lo) & (B[n].codas[:, 0] < m + hi)).any() for n, m in zip(P["block"], P["m"])])
for w, k in (("none before, whatever comes after", ~marks(-2400, 0)), ("any, but the same minute", ~marks(-60, 60))):
    for name, Q in GROUPS: go(f"{w} | {name}", Q, ok=k, F=fit(P, k))
print("\n-- nothing within a day of the call")
match0 = Z.match
def far(q, P, ok, S): return match0(q, P, ok & (np.abs(P["clock"] - q["clock"]) > 86400), S)
Z.match = far; [go(f"more than a day away | {name}", Q) for name, Q in GROUPS]; Z.match = match0
print("\n-- calls of no kind: the loudest minute of every block without a mark near, in place of a call")
M = []
for n, s in B.items():
    i = np.flatnonzero((P["block"] == n) & ok)
    if len(i): j = i[np.argmax([s.loud[(s.half >= P["m"][t] - 30) & (s.half < P["m"][t] + 30)].sum() for t in i])]; M.append(dict(clock=P["clock"][j], date=P["date"][j], place=P["place"][j], x=P["x"][j], up=P["up"][j], y=P["y"][j]))
Z.match = far; go("loudest minute", M); go("loudest minute after an ascent", [q for q in M if q["up"]]); Z.match = match0
