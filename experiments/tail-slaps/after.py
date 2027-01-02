"""Looked at after the score. Which effects fit, and the first five minutes. python3 -I after.py PHOTOGRAPHS (slaps.py beside it)"""
import importlib.util, os, sys
import numpy as np
spec = importlib.util.spec_from_file_location("slaps", os.path.join(os.path.dirname(os.path.abspath(__file__)), "slaps.py")); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
log, rng = m.Log(sys.argv[1]), np.random.default_rng(1)


def spread(L, Q, w, tries=4000):
    """Ratio of departures after slaps to those expected from quiet acts. Range: whole days drawn again."""
    A, B = [[(x["day"], x["before"], log.others(x, 0, w)) for x in X] for X in (L, Q)]; days = sorted({d for d, *_ in A + B}); at = {d: i for i, d in enumerate(days)}
    a, b = [np.array([(at[d], z, n) for d, z, n in X]) for X in (A, B)]; out = []
    for t in range(tries + 1):
        k = np.bincount(rng.integers(0, len(days), len(days)), minlength=len(days)) if t else np.ones(len(days)); u, v = k[a[:, 0]], k[b[:, 0]]; e = 0
        for z in (0, 1):
            q = b[:, 1] == z; e += (u * (a[:, 1] == z)).sum() * (v[q] * b[q, 2]).sum() / max(v[q].sum(), 1)
        out.append((u * a[:, 2]).sum() / e if e else np.nan)
    return out[0], *np.nanquantile(out[1:], [.025, .975])


for w in (300, 600, 900, 1800):
    L, Q = m.cases(log, w); n, a, e, p = m.minutes(log, L, rng, w); r = spread(L, Q, w)
    print(f"{w // 60:2d} min: against quiet acts {r[0]:.2f} (95% range {r[1]:.2f} to {r[2]:.2f}); against random minutes of the day {a} left, {e:.1f} expected, ratio {a / e:.2f}, p {p:.3f}")
L, Q = m.cases(log); print("\nminutes after the bout began    others that left after slaps, and expected from quiet acts")
for a, z in ((0, 5), (5, 10), (10, 15), (15, 20), (20, 25), (25, 30)):
    f = lambda x: len({k for t, k, _ in log.lift[x["day"]] if a * 60 < t - x["s"] <= z * 60 and k not in x["who"]}); X = L + Q
    see, e, p = m.shuffle([f(x) for x in X], [True] * len(L) + [False] * len(Q), [x["before"] for x in X], rng); print(f"  {a:2d} to {z:2d}: {see:3.0f}, {e:5.1f}, p {p:.3f}")
g = [x["end"] - x["s"] for x in L]; print(f"\nlength of a bout of slaps: middle {np.median(g):.0f} s, over 5 min in {sum(v > 300 for v in g)} of {len(g)}")
h = [sum(0 < t - x["s"] <= 300 for t in log.time[x["day"]]) for x in L]; k = [sum(0 < t - x["s"] <= 300 for t in log.time[x["day"]]) for x in Q]
print(f"some photograph 5 to 15 min later: slaps {np.mean([any(300 < t - x['s'] <= 900 for t in log.time[x['day']]) for x in L]):.2f}, quiet {np.mean([any(300 < t - x['s'] <= 900 for t in log.time[x['day']]) for x in Q]):.2f}; photographs in the first 5 min, middle: {np.median(h):.0f}, {np.median(k):.0f}")
near = []
for x in log.bouts(m.SIDE, m.W):
    if len(x["who"]) == 1 and m.named(w := next(iter(x["who"]))):
        near.append(next((r["part"] for r in log.rows if r["day"] == x["day"] and r["whale"] == w and 0 < r["s"] - x["end"] <= 300), None))
print(f"is SF a dive? {len(near)} side-fluke bouts of one numbered whale: {sum(v is not None for v in near)} followed by another photograph of it within 5 min, {sum(v in m.DIVE for v in near if v)} of these a dive")

# asked for in review by @DenisSergeevitch: quiet acts alone, and the range against random minutes of the same day
rng = np.random.default_rng(3); mu = [np.mean([log.others(x, 0, m.W) for x in Q if x["before"] == b]) for b in (0, 1)]; seen = sum(log.others(x, 0, m.W) for x in L); alone = sum(mu[x["before"]] for x in L)
print(f"\n15 min, quiet acts alone would give {alone:.1f}, ratio {seen / alone:.2f}. The 28.6 of the score has slaps and quiet acts dealt out together")
noise, days = log.bouts(m.SLAP | m.LEAP, m.W), {}
for x in L:                                                               # the same random minutes as in slaps.py
    t, c = log.time[x["day"]], []
    for s in range(t[0] + 60, t[-1], 60):
        y = dict(day=x["day"], s=s, who=set(), cluster="")
        if log.watched(y) and not any(v["day"] == y["day"] and v["s"] <= s + m.W and v["end"] >= s - m.W for v in noise) and min(log.others(y, -m.W - 1, -1), 1) == x["before"]:
            c.append(log.others(y, 0, m.W))
    if len(c) >= 20:
        v = days.setdefault(x["day"], [0, 0, 0]); v[0] += log.others(x, 0, m.W); v[1] += np.mean(c); v[2] += 1
V = np.array(list(days.values())); d = V[rng.integers(0, len(V), (20000, len(V)))].sum(1); lo, hi = np.quantile(d[:, 0] / d[:, 1], [.025, .975])
print(f"15 min, random minutes of the same day: {V[:, 2].sum():.0f} bouts on {len(V)} days, {V[:, 0].sum():.0f} left, {V[:, 1].sum():.1f} expected, ratio {V[:, 0].sum() / V[:, 1].sum():.2f} (95% range {lo:.2f} to {hi:.2f}, whole days drawn again)")

# after a second review by @DenisSergeevitch: the same range at 5 and 10 minutes
for w in (300, 600):
    days, rng = {}, np.random.default_rng(4)
    for x in m.cases(log, w)[0]:
        t, c = log.time[x["day"]], []
        for s in range(t[0] + 60, t[-1], 60):
            y = dict(day=x["day"], s=s, who=set(), cluster="")
            if log.watched(y) and not any(v["day"] == y["day"] and v["s"] <= s + m.W and v["end"] >= s - m.W for v in noise) and min(log.others(y, -w - 1, -1), 1) == x["before"]:
                c.append(log.others(y, 0, w))
        if len(c) >= 20:
            v = days.setdefault(x["day"], [0, 0, 0]); v[0] += log.others(x, 0, w); v[1] += np.mean(c); v[2] += 1
    V = np.array(list(days.values())); d = V[rng.integers(0, len(V), (20000, len(V)))].sum(1); lo, hi = np.quantile(d[:, 0] / d[:, 1], [.025, .975])
    print(f"{w // 60} min, random minutes of the same day: {V[:, 2].sum():.0f} bouts on {len(V)} days, {V[:, 0].sum():.0f} left, {V[:, 1].sum():.1f} expected, ratio {V[:, 0].sum() / V[:, 1].sum():.2f} (95% range {lo:.2f} to {hi:.2f}, whole days drawn again)")
