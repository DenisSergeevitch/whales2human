"""The checks named in plan.md. python checks.py DIR"""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from dive_in_turns import *

H = 3600


def cut_out(bs, a, b):
    """drop the dives that touch the hours a to b, splitting bouts"""
    r = []
    for x in bs:
        for y in (x[x[:, 1] <= a], x[x[:, 0] >= b]):
            if len(y) >= 3:
                r.append(y)
    return r


def count_up(k_of):
    def f(xs):
        m = np.all([x > 0 for x in xs], 0)
        return 100 * k_of(np.sum([x[m] == 2 for x in xs], 0)).mean() if m.any() else np.nan
    return f


def job(a):
    name, B, t0, t1, shift, f = a
    s, null, lo, hi = test(B, np.random.default_rng(5), 1999, t0, t1, shift, {None: None, "none": count_up(lambda n: n == 0), "three": count_up(lambda n: n >= 3), "two": count_up(lambda n: n >= 2)}[f])
    return f"{name:44s} {s:+7.2f}  chance {np.nanmean(null):+6.2f} ({np.nanpercentile(null, 2.5):+.2f} to {np.nanpercentile(null, 97.5):+.2f})  p low {lo:.4f} high {hi:.4f}"


def main():
    d = load(sys.argv[1])
    g = lambda ws=GROUP, t0=T0, t1=T1, deep=DEEP, surf=SURF, rest=REST: [bouts(dives(*d[w], deep, surf), t0, t1, rest) for w in ws]
    B = g()
    J = [("as planned", B, T0, T1, SHIFT, None)]
    for day, a in (("28 March", 1175072400), ("29 March", 1175158800)):
        J.append((f"without 09-18 UTC on {day}", [cut_out(b, a, a + 9 * H) for b in B], T0, T1, SHIFT, None))
    for w in GROUP:
        J.append((f"without {w}", g([x for x in GROUP if x != w]), T0, T1, SHIFT, None))
    for i in range(4):
        for j in range(i + 1, 4):
            J.append((f"only {GROUP[i]} and {GROUP[j]}", [B[i], B[j]], T0, T1, SHIFT, None))
    J.append(("without the first six hours", g(t0=T0 + 6 * H), T0 + 6 * H, T1, SHIFT, None))
    J.append(("deep from 200 m", g(deep=200), T0, T1, SHIFT, None))
    J += [(f"surface at {s} m", g(surf=s), T0, T1, SHIFT, None) for s in (5, 20)]
    J += [(f"rests up to {r} min", g(rest=60 * r), T0, T1, SHIFT, None) for r in (15, 30)]
    J += [(f"shift {s} min", B, T0, T1, 60 * s, None) for s in (20, 60)]
    three = [B[0], B[1], B[3]]
    J += [(f"% of time {n}, the three whales", three, T0, T1, SHIFT, k) for n, k in (("nobody up", "none"), ("two or more up", "two"), ("all three up", "three"))]
    for w in FAR:
        t0, t1 = max(d[w][0][0], d["4405963"][0][0]), min(d[w][0][-1], d["4405963"][0][-1])
        J.append((f"control 963 with {w}, far apart", g(["4405963", w], t0, t1), t0, t1, SHIFT, None))
    with ProcessPoolExecutor(6) as x:
        for r in x.map(job, J):
            print(r)


if __name__ == "__main__":
    main()
