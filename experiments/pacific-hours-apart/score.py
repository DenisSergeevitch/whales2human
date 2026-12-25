"""Pace of sperm whales heard hours apart at Pacific places. Every rule is in plan.md.

    python3 -I score.py count  pieces.csv     numbers only, no pace is compared
    python3 -I score.py power  pieces.csv     paces drawn anew for these pieces
    python3 -I score.py score  pieces.csv     the planned test

The measure (likeness, weights, weeks drawn) is that of @abarsegov in T-2666, written again for this table."""
import csv
import datetime as dt
import sys

import numpy as np

EAST = dict(hawaii=-156.0, tinian=145.6, pagan=145.7, palmyra=-162.1, howland=-176.6, kingman=-162.4, equator=-168.0, laddsm=-155.9, crosssm=-158.3)
NEAR, DAYS = (0.9, 3.1), (24.0, 72.0)                      # hours apart
FAR = 0.30                                                 # ms, spacings that differ by this much
START = dt.datetime(2005, 1, 1)


def solar(t, place):
    return ((t - START).total_seconds() / 3600 + EAST[place] / 15) % 24


class Table:
    def __init__(self, path, all_months=False):
        R = []
        for r in csv.DictReader(open(path)):
            if not r["pace"] or not float(r["pace"]) < 1.2:
                continue
            t = dt.datetime.fromisoformat(r["utc"])
            place = r["deployment"].split("_")[0]
            if place == "crosssm" or (place == "hawaii" and t.month in (12, 1, 2, 3, 4) and not all_months):
                continue
            R.append((r, t, place))
        R.sort(key=lambda q: (q[0]["deployment"], q[1]))
        f = lambda k: np.array([float(q[0][k] or "nan") for q in R])
        self.dep = np.array([q[0]["deployment"] for q in R])
        self.place = np.array([q[2] for q in R])
        self.h = np.array([(q[1] - START).total_seconds() / 3600 for q in R])
        self.sun = np.array([solar(q[1], q[2]) for q in R])
        self.y, self.clicks, self.sounds, self.noise, self.level = np.log(f("pace")), f("clicks"), f("sounds"), f("noise"), f("level")
        self.spacing, self.clear = f("spacing"), f("clear") == 1
        self.rec = np.unique(self.dep, return_inverse=True)[1]
        self.week = np.unique(self.rec * 100000 + (self.h // 168).astype(int), return_inverse=True)[1]

    def usual(self, y, columns=()):
        """less the mean of the deployment, and less what the columns explain inside deployments"""
        n = np.bincount(self.rec)
        off = lambda v: v - (np.bincount(self.rec, v) / n)[self.rec]
        z = off(y)
        if len(columns):
            X = np.column_stack([off(np.asarray(c, float)) for c in columns])
            z = z - X @ np.linalg.lstsq(X, z, rcond=None)[0]
        return z

    def conditions(self):
        a = self.sun * np.pi / 12
        return [np.log(self.sounds), self.noise, self.level, self.clicks / self.sounds, np.cos(a), np.sin(a), np.cos(2 * a), np.sin(2 * a)]

    def pairs(self, lags, keep=None):
        I, J = [], []
        for r in range(self.rec.max() + 1):
            k = np.flatnonzero(self.rec == r)
            for i in k:
                j = k[(self.h[k] - self.h[i] >= lags[0]) & (self.h[k] - self.h[i] <= lags[1])]
                if keep is not None:
                    j = j[keep(i, j)]
                I += [i] * len(j)
                J += list(j)
        return np.array(I, int), np.array(J, int)

    def differ(self, i, j):
        return self.clear[i] & self.clear[j] & (abs(self.spacing[j] - self.spacing[i]) >= FAR)

    def sums(self, z, p):
        i, j = p
        n = np.bincount(np.r_[i, j], minlength=len(z))
        w, m, u = 1 / np.sqrt(n[i] * n[j]), self.week.max() + 1, self.week[i]
        return np.bincount(u, w * z[i] * z[j], m), np.bincount(u, w * (z[i] ** 2 + z[j] ** 2) / 2, m)


def like(T, z, p, q=None, reps=4000, seed=0):
    """likeness of the pairs p, or that less the likeness of q; whole weeks of a deployment are drawn"""
    rng, m = np.random.default_rng(seed), T.week.max() + 1
    D = rng.multinomial(m, np.ones(m) / m, size=reps).astype(float)
    f = lambda s: (s[0].sum() / s[1].sum(), (D @ s[0]) / (D @ s[1]))
    a, A = f(T.sums(z, p))
    if q is not None:
        b, B = f(T.sums(z, q))
        a, A = a - b, A - B
    return a, *np.nanpercentile(A, [2.5, 97.5])


def say(T, name, z, p, q=None):
    if len(set(T.week[p[0]])) < 5:
        print(f"{name:62s} too few: {len(p[0])} pairs in {len(set(T.week[p[0]]))} weeks")
        return None
    r = like(T, z, p, q)
    print(f"{name:62s} {r[0]:+.2f} ({r[1]:+.2f} to {r[2]:+.2f}), {len(p[0])} pairs, {len(set(p[0]) | set(p[1]))} pieces, {len(set(T.week[p[0]]))} weeks")
    return r


def count(T):
    p, q, s = T.pairs(NEAR), T.pairs(DAYS), T.pairs(NEAR, T.differ)
    print(f"{len(T.y)} pieces with a pace, {int(T.clear.sum())} with a clear spacing, {T.week.max() + 1} weeks of a deployment")
    print(f"near pairs {len(p[0])} in {len(set(T.week[p[0]]))} weeks, day pairs {len(q[0])}, near pairs of unlike spacing {len(s[0])} in {len(set(T.week[s[0]]))} weeks")
    w = np.bincount(T.week[p[0]])
    print(f"heaviest week {w.max() / w.sum():.0%} of the near pairs")
    for g in np.unique(T.place):
        print(f"  {g}: {(T.place == g).sum()} pieces, {(T.place[p[0]] == g).sum()} near pairs in {len(set(T.week[p[0]][T.place[p[0]] == g]))} weeks")


def power(T, reps=200):
    p, q = T.pairs(NEAR), T.pairs(DAYS)
    rng = np.random.default_rng(3)
    dt_ = np.r_[1e9, np.diff(T.h)]
    dt_[np.r_[True, np.diff(T.rec) != 0]] = 1e9
    e4 = np.exp(-dt_ / 4)                                  # fades in four hours, as T-2666 drew it
    for hour, week in ((0, 0), (0, .10), (.05, 0), (.10, 0), (.15, 0), (.20, 0), (.30, 0), (.20, .10)):
        v = []
        for k in range(reps):
            e, x = rng.normal(size=len(T.h)), np.empty(len(T.h))
            for i in range(len(x)):
                x[i] = e[i] if e4[i] == 0 or i == 0 else e4[i] * x[i - 1] + np.sqrt(1 - e4[i] ** 2) * e[i]
            z = T.usual(np.sqrt(hour) * x + np.sqrt(week) * rng.normal(size=T.week.max() + 1)[T.week] + np.sqrt(1 - hour - week) * rng.normal(size=len(x)))
            a, b = like(T, z, p, reps=300, seed=k), like(T, z, p, q, reps=300, seed=k)
            v.append((a[0], a[1] > 0, b[0], b[1] > 0, a[1] > 0 and b[1] > 0))
        v = np.array(v, float).mean(0)
        print(f"share of the hours {hour:.2f}, of the week {week:.2f}: A {v[0]:+.2f} held {v[1]:.0%} | B {v[2]:+.2f} held {v[3]:.0%} | both {v[4]:.0%}", flush=True)


def score(T, path):
    z, bare = T.usual(T.y), T.usual(T.y, T.conditions())
    p, q = T.pairs(NEAR), T.pairs(DAYS)
    a = say(T, "A  0.9 to 3.1 h apart", z, p)
    b = say(T, "B  that less 1 to 3 days apart", z, p, q)
    print("VERDICT", "HELD" if a[1] > 0 and b[1] > 0 else "NOT CONFIRMED", "| A", "held" if a[1] > 0 else "not", "| B", "held" if b[1] > 0 else "not")
    print("Without a vote")
    say(T, "C  A with sounds, noise, loudness, purity and hour taken out", bare, p)
    s, d = T.pairs(NEAR, T.differ), T.pairs(DAYS, T.differ)
    say(T, "S  whales of unlike spacing, 0.9 to 3.1 h apart", z, s)
    say(T, "   that less unlike spacing 1 to 3 days apart", z, s, d)
    for lo, hi in ((.4, .9), (.9, 1.6), (1.6, 3.1), (3.1, 6.1), (6.1, 12), (12, 24), (24, 72), (72, 240)):
        say(T, f"   {lo} to {hi} h apart", z, T.pairs((lo, hi)))
    for g in np.unique(T.place):
        say(T, f"   only {g}", z, tuple(v[T.place[p[0]] == g] for v in p))
        m, n = T.place[p[0]] != g, T.place[q[0]] != g
        say(T, f"   without {g}: A", z, tuple(v[m] for v in p))
        say(T, f"   without {g}: B", z, tuple(v[m] for v in p), tuple(v[n] for v in q))
    f = T.y < np.log(.8)
    say(T, "   both paces below 0.8 s", z, tuple(v[f[p[0]] & f[p[1]]] for v in p))
    U = Table(path, all_months=True)
    say(U, "   with the humpback months of Hawaii", U.usual(U.y), U.pairs(NEAR))


if __name__ == "__main__":
    T = Table(sys.argv[2])
    {"count": lambda: count(T), "power": lambda: power(T), "score": lambda: score(T, sys.argv[2])}[sys.argv[1]]()
