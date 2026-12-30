#!/usr/bin/env python3
"""After the score, without a vote: what if the wearer is matched as it was BEFORE the coda on its tag, not when the coda had ended?

    python3 early.py clocks RDATA

The question and the two clocks are those of T-4475 (@weals-theater, #4475), written anew on the tags of turns.py. The late
clock is t, the first full minute after the coda. The early one is a, a whole minute before the minute in which the coda
began, or the last full minute before the coda. Alike moments have the same t - a, no coda from a - 30 to t, a known point
of the dive at both and a whole record from a - 30 (or t - 18) to t + 18. The cycle is the one at a. Who made a coda is not known. The lines
that turns.py prints say "calls" for codas recorded on the tag."""
import collections, pathlib, sys
if len(sys.argv) != 3 or "--help" in sys.argv: raise SystemExit(__doc__)
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import turns as M

T = M.ready(M.load(sys.argv[2])); POOL = {}
C = [c for c in M.calls(T) if T[c[0]].state[c[1]] != M.BEFORE and len(M.alike(T, *c[:2])) >= 10]
CLOCKS = {"a whole minute kept free": lambda s: int(np.floor(s)) - 1, "last full minute before the coda": lambda s: int(np.ceil(s)) - 1}


def pool(r, wait):
    if (r.name, wait) not in POOL:
        ok = [a for a in range(30, len(r.p) - 18 - wait) if r.state[a] != M.BEFORE and r.state[a + wait] != M.BEFORE and not np.isnan(r.p[min(a - 30, a + wait - 18):a + wait + 19]).any() and not any(x <= a + wait and z >= a - 30 for x, z in r.codas)]
        POOL[r.name, wait] = np.array(ok, int)
    return POOL[r.name, wait]


def two(name, t, a, own):
    """The alike cycles by the early and by the late clock. own: other cycles of the same tag may serve, as in plan.md."""
    me = T[name]; sides = [], []
    if a < 0 or me.state[a] == M.BEFORE: return None
    for r in T.values():
        if r.day == me.day and not (own and r is me): continue
        i = pool(r, t - a); i = i[(np.abs(i - a) >= M.FAR) & (r.cycle[i] != me.cycle[a])] if r is me else i
        for out, u in zip(sides, (a, t)):
            j = i + u - a; k, age, d = me.state[u], me.age[u], me.p[u]; old = k in (M.REST, M.UNDER) and age >= M.OLD
            ok = (r.state[j] == k) & (r.loud[j] == me.loud[u]) & ((r.age[j] >= M.OLD) if old else (np.abs(r.age[j] - age) <= M.NEAR[k]))
            if k != M.REST: ok &= np.abs(r.p[j] - d) <= max(25., .15 * d)
            if not old and k in (M.REST, M.UNDER): ok &= r.age[j] < M.OLD
            for c in np.unique(r.cycle[i[ok]]):
                q = j[ok & (r.cycle[i] == c)]; out.append((r.name, (q if old else q[[np.argmin(np.abs(r.age[q] - age))]]) + t - u))
    return sides


def told(side):
    """The forecast of T-4475: cycles within their day, then the days, each the same."""
    d = collections.defaultdict(list); [d[T[g].day].append(np.mean([T[g].net(int(q)) for q in j])) for g, j in side]; return np.mean([np.mean(v) for v in d.values()])


for label, clock in CLOCKS.items():
    d = collections.defaultdict(list); X = [], []; up = []
    for n, t, s in C:
        g = two(n, t, clock(s), False)
        if g and all(len(x) >= 10 and len({T[y].day for y, _ in x}) >= 3 for x in g): d[T[n].day].append([T[n].net(t) - told(x) for x in g])
        g = two(n, t, clock(s), True)
        if g and all(len(x) >= 10 for x in g): [x.append((T[n].day, T[n].net(t), [[T[y].net(int(q)) for q in j] for y, j in side])) for x, side in zip(X, g)]; up += [X[0][-1]] if T[n].state[t] in (M.REST, M.RISING) else []
    e = np.mean([np.mean(v, 0) for v in d.values()], 0); print(f"EARLY CLOCK: {label}\n  weights of T-4475: {sum(map(len, d.values()))} codas, {len(d)} days, more by {e[0]:+.5f} early, {e[1]:+.5f} late")
    M.line("weights and lots of plan.md, matched early", X[0], 0); M.line("weights and lots of plan.md, matched late", X[1], 0)
    M.line("matched early, wearers up or coming up when the coda had ended", up, 0)
    rng = np.random.default_rng([M.SEED, 1]); w = {day: M.answer(*M.lot([c for c in X[0] if c[0] != day], rng)[1:], rng)[:2] for day in sorted({c[0] for c in X[0]})}; day = max(w, key=lambda k: w[k][1])
    print(f"  matched early, without one day at a time: chance {min(v[1] for v in w.values()):.4f} to {w[day][1]:.4f} (without {day}, more by {w[day][0]:+.3f})")
print("WHERE THE WEARER WAS, a whole minute before the coda -> when it had ended")
for (x, y), k in collections.Counter((M.NAMES[T[n].state[CLOCKS["a whole minute kept free"](s)]], M.NAMES[T[n].state[t]]) for n, t, s in C).most_common(): print(f"  {k:2d}  {x} -> {y}")
