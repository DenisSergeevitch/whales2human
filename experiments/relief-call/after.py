"""Checks chosen AFTER the score. after.py LAPWING.RData FOLDER_WITH_SANDPIPER_TABLES"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import relief as R
import sandpiper as S
import numpy as np

pct = lambda v: "%+.1f (%+.1f to %+.1f)" % tuple(100 * x for x in v)
a = R.arrays(R.table(R.rows_from(sys.argv[1])))
Z, c, y, L, nest = R.past(a), a["call"], a["exch"], a["length"], a["nest"]


def rates(event, edges):
    """Events per empty minute after a call and after silence; ratio with pair and clock-slice held fixed."""
    print("      minutes empty | after a call: events / min = rate | silent: events / min = rate | ratio (pairs held fixed)")
    for lo, hi in zip(edges, edges[1:]):
        at_risk = L > lo
        time = np.clip(L, None, hi) - lo
        ev = event & (L > lo) & (L <= hi)
        cell = []
        for v in (1, 0):
            k = at_risk & (c == v)
            cell += [ev[k].sum(), time[k].sum()]
        top = bottom = 0.0
        inf = []
        for g in np.unique(nest):
            k = at_risk & (nest == g)
            t1, t0 = time[k & (c == 1)].sum(), time[k & (c == 0)].sum()
            e1, e0 = ev[k & (c == 1)].sum(), ev[k & (c == 0)].sum()
            if t1 + t0 > 0:
                inf.append((e1 * t0 / (t1 + t0), e0 * t1 / (t1 + t0)))
        inf = np.array(inf)
        ratio = inf[:, 0].sum() / inf[:, 1].sum()
        rng = np.random.default_rng(1)
        bs = []
        for _ in range(2000):
            s = inf[rng.integers(0, len(inf), len(inf))].sum(0)
            bs.append(s[0] / s[1] if s[1] else np.inf)
        print("      %5.1f to %5.1f    | %4d / %5.0f = %.3f | %4d / %5.0f = %.3f | %.2f (%.2f to %.2f)" % (
            lo, hi, cell[0], cell[1], cell[0] / cell[1], cell[2], cell[3], cell[2] / cell[3], ratio, *np.percentile(bs, [2.5, 97.5])))


edges = [0, .5, 1, 2, 3, 5, 10, 30]
print("A. HE arrives, per minute of empty nest")
rates(y == 1, edges)
print("B. SHE returns, per minute of empty nest")
rates(y == 0, edges)
print("C. where the extra changes of duty lie: share of departures with him on the nest by minute m")
for m in (.5, 1, 2, 3, 5, 10, 400):
    done = (y == 1) & (L <= m)
    print("   by %5.1f min: call %.1f%%, silent %.1f%%, beyond the past %s" % (m, 100 * done[c == 1].mean(), 100 * done[c == 0].mean(),
          pct(R.band(*R.effect(c, done.astype(float), Z, nest)))))
print("D. nest still empty after m minutes, who comes first (question 3 at other times)")
for m in (1, 2, 3, 5, 10):
    k = L > m
    print("   %4.1f min, n=%d: %s" % (m, k.sum(), pct(R.band(*R.effect(c[k], y[k], Z[k], nest[k])))))
print("E. he was heard of before? only departures with his last turn known, and by time since then")
for lo, hi in ((0, 60), (60, 180), (180, 1e9)):
    s = np.exp(a["since"])
    k = (a["nopartner"] == 0) & (s > lo) & (s <= hi)
    print("   %g to %g min since he left, n=%d: %s" % (lo, hi, k.sum(), pct(R.band(*R.effect(c[k], y[k], Z[k], nest[k])))))
print("F. day (5 to 20 h) only:", pct(R.band(*(lambda k: R.effect(c[k], y[k], Z[k], nest[k]))((a["hour"] > 5 * np.pi / 12) & (a["hour"] < 20 * np.pi / 12)))))
print("G. flying and walking departures apart:", *(pct(R.band(*(lambda k: R.effect(c[k], y[k], Z[k], nest[k]))(a["flew"] == v))) for v in (1, 0)))
print("H. question 2 with other settings")
for close in (10, 20, 30, 45):
    for times in (2, 3, 4):
        R.CLOSE, R.TIMES = close * 60.0, times
        r = R.jump(a)
        print("   within %d min, %d times: close %s | now minus %d x close %s" % (close, times, pct(r[1]), times, pct(r[2])))
R.CLOSE, R.TIMES = 1200.0, 3.0
print("I. plain check without any model: same pair, same 3 h of the day, same way of leaving, same side of 'just relieved him'")
hour3 = (a["hour"] / (2 * np.pi) * 8).astype(int)
key = nest * 1000 + hour3 * 10 + a["flew"].astype(int) * 2 + a["relieved"].astype(int)
w = d = 0.0
per = {}
for q in np.unique(key):
    k = key == q
    n1, n0 = (c[k] == 1).sum(), (c[k] == 0).sum()
    if n1 and n0:
        ww = n1 * n0 / (n1 + n0)
        dd = y[k][c[k] == 1].mean() - y[k][c[k] == 0].mean()
        w, d = w + ww, d + ww * dd
        g = q // 1000
        p = per.setdefault(int(g), [0, 0])
        p[0] += ww * dd
        p[1] += ww
v = np.array(list(per.values()))
rng = np.random.default_rng(2)
bs = [np.divide(*v[rng.integers(0, len(v), len(v))].sum(0)) for _ in range(4000)]
print("   %+.1f points (%+.1f to %+.1f), %d pairs" % (100 * d / w, *(100 * np.percentile(bs, [2.5, 97.5])), len(v)))

print("\nSANDPIPERS")
rows = S.habits(S.load(sys.argv[2]))
v, cc, sex, k = S.take(rows, "xnext")
names = [r["nest"] for r in k]
print("replies in", len({n for n, z in zip(names, cc) if z}), "pairs; pairs with both kinds", len({n for n, z in zip(names, cc) if z} & {n for n, z in zip(names, cc) if not z}))
for s in "fm":
    q = sex == s
    print("  sitter", s, "n=%d replies %d: %+.0f min" % (q.sum(), cc[q].sum(), S.gap(v[q], cc[q])))
one = []
for n in set(names):
    q = np.array([m != n for m in names])
    one.append(S.gap(v[q], cc[q]))
print("  leaving out one pair at a time: %+.0f to %+.0f" % (min(one), max(one)))
rk = np.argsort(np.argsort(v)).astype(float)
print("  ranks instead of minutes: p=%.4f" % S.test(np.random.default_rng(3), rk, cc, sex)[1])
rng = np.random.default_rng(4)
both = [n for n in set(names) if len({z for m, z in zip(names, cc) if m == n}) == 2]
q = np.array([n in both for n in names])
g = np.array([names.index(n) for n in names])
within = lambda x: np.mean([x[(g == h) & (cc == 1)].mean() - x[(g == h) & (cc == 0)].mean() for h in np.unique(g[q])])
print("  inside the pairs with both kinds (%d pairs, %d rows): %+.0f min" % (len(both), q.sum(), within(v)))
means = {n: (np.mean([x for x, m, z in zip(v, names, cc) if m == n]), max(z for m, z in zip(names, cc) if m == n)) for n in set(names)}
start = np.array([(r["on"] / 60) % 24 for r in k])
X = np.column_stack([np.ones(len(v)), cc, sex == "f", np.sin(start * np.pi / 12), np.cos(start * np.pi / 12)])
b, *_ = np.linalg.lstsq(X.astype(float), v, rcond=None)
print("  with sex and hour of the change held: %+.0f min" % b[1])
