"""Is anything shared finer than a day (UTC)? Chosen after the score; corrects the reading of one check of after.py. Run beside the table."""
import numpy as np
from score import FAR, NEAR, Trains, like, say
T = Trains(); n = len(T.y)
day = np.unique(T.rec * 100000 + (T.h // 24).astype(int), return_inverse=True)[1]
dm = lambda y: y - (np.bincount(day, y) / np.bincount(day))[day]
same = lambda p: tuple(x[day[p[0]] == day[p[1]]] for x in p)
near, late = same(T.pairs(NEAR, FAR)), same(T.pairs((6, 24), FAR))
z, zd = T.usual(T.y), dm(T.y)
for lab, v in (("pace less deployment mean", z), ("pace less day mean", zd)):
    print(lab)
    say("  same day, 0.5 to 3.1 h apart", like(T, v, near))
    say("  same day, 6 to 24 h apart", like(T, v, late))
    say("  the first less the second", like(T, v, near, late))
# made-up paces on the real times: what does taking out the day's mean give?
rng = np.random.default_rng(3)
o = np.lexsort((T.h, T.rec)); dt = np.r_[1e9, np.diff(T.h[o])]; dt[np.r_[True, np.diff(T.rec[o]) != 0]] = 1e9
a = np.exp(-dt / 4); P = T.pairs(NEAR, FAR)
print("made-up paces, means of 100 runs: A raw, A less day mean, same-day near less late (less day mean)")
for hour, d in ((0, 0), (0, .2), (.1, .1), (.2, 0), (.3, 0)):
    out = []
    for _ in range(100):
        x = np.empty(n); e = rng.normal(size=n)
        for k in range(n):
            x[o[k]] = e[k] * np.sqrt(1 - a[k] ** 2) + (a[k] * x[o[k - 1]] if k else 0)
        y = np.sqrt(hour) * x + np.sqrt(d) * rng.normal(size=day.max() + 1)[day] + np.sqrt(1 - hour - d) * rng.normal(size=n)
        u, ud = T.usual(y), dm(y)
        f = lambda v, p: like(T, v, p, reps=1)[0]
        out.append((f(u, P), f(ud, P), f(ud, near) - f(ud, late)))
    m, s = np.mean(out, 0), np.std(out, 0)
    print(f"  shared over hours {hour:.1f}, over the whole day {d:.1f}: {m[0]:+.3f}, {m[1]:+.3f} (sd {s[1]:.3f}), {m[2]:+.3f} (sd {s[2]:.3f})", flush=True)
