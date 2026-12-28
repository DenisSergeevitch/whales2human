"""Do two whales of one recording swim more alike than whales of other days that pass the same place at the same hour? See plan.md.

    python3 hour.py count GROUP          pairs that have a stranger. No drift is multiplied
    python3 hour.py worlds GROUP [N]     made-up courses on the real whales: how often does the rule go wrong?
    python3 hour.py score GROUP          the test
GROUP: inside, south, entrance, or two joined by a comma. The planned test is inside,south

A recorder gives the bearing of a whale and not its distance. So a course is seen only as the drift of the bearing: z, degrees a minute over its error, cut at 3.
Two whales with the same velocity have z of the ratio cos(angle between their bearings). As in ../adeon/far.py."""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "adeon"), str(HERE.parent / "aeon")]
import aeon  # noqa: E402
import far as F  # noqa: E402

GROUPS = dict(inside=("aeon/inner", "aeon/again", "aeon/course", "aeon/third", "aeon/sides"), entrance=("aeon/tracks", "aeon/last", "aeon/sides"),
              south=("adeon/far-first-test", "adeon/far-test"))
CLOCK, NEAR, FAR = 1.5, 3, 15                 # a stranger passes within so many hours of the clock, and so many days away
DAY, HALF_LIFE = 24.0, 4.0                    # h
REPS, WORLDS, SETS = 2000, 4000, 9


def belongs(group, station):
    first = station[:3]
    return dict(inside=station not in ("aeon1", "aeon1-nec") and first == "aeo", entrance=station in ("aeon1", "aeon1-nec"), south=first != "aeo")[group]


def path_of(name):
    return HERE.parent / (name + ("-tracks" if name.startswith("aeon/") and name != "aeon/tracks" else "") + ".csv.gz")


def load(group):
    """every whale: recorder, day, recording, hours, bearing, drift. And the pairs of one recording, as rows of that table"""
    W, P = [], []
    spent = {r["station_day"] for r in csv.DictReader(open(HERE.parent / "adeon/far-spent.csv"))}
    for group, name in [(g, name) for g in group.split(",") for name in GROUPS[g]]:
        for (rec, day), whales in F.read(path_of(name))[0].items():
            if not belongs(group, day[:-8]) or day in spent:
                continue
            s = rec.split(".")[-1]
            hour = (np.datetime64(f"{s[:4]}-{s[4:6]}-{s[6:8]}T{s[9:11]}:{s[11:13]}") - np.datetime64("2017-01-01")) / np.timedelta64(1, "h")
            at = {}
            for i, w in enumerate(whales):
                if len(w) >= 4:
                    at[i] = len(W)
                    W.append((day[:-8] + " " + rec.split(".")[0], day, rec, hour, w[:, 1].mean(), F.drift(w)[0]))
            for i, a in enumerate(whales):
                for j, b in enumerate(whales[:i]):
                    lo, hi = max(a[0, 0], b[0, 0]), min(a[-1, 0], b[-1, 0])
                    if i in at and j in at and hi - lo >= F.OVERLAP and abs(F.turn(W[at[i]][4] - W[at[j]][4])) >= F.APART:
                        if min(((x[:, 0] >= lo) & (x[:, 0] <= hi)).sum() for x in (a, b)) >= 4:
                            P.append((at[i], at[j]))
    return [np.array(v) for v in zip(*W)], np.array(P)


def strangers(d, P, near=NEAR, far=FAR, clock=CLOCK, like=None):
    """rows (pair, the whale that stays, the stranger). like: the stranger lies within so many degrees of the whale it replaces"""
    U, D, R, H, B, Z = d
    out = []
    for k, (i, j) in enumerate(P):
        gap = abs(H - H[i])
        ok = (U == U[i]) & (gap >= near * DAY - clock) & (gap <= far * DAY + clock) & (abs((gap + 12) % DAY - 12) <= clock)
        for a, b in ((i, j), (j, i)):
            m = ok & (abs(F.turn(B - B[a])) >= F.APART)
            if like:
                m &= abs(F.turn(B - B[b])) < like
            out.append(np.column_stack([np.broadcast_to([k, a], (m.sum(), 2)), np.flatnonzero(m)]))
    return np.concatenate(out)


class Test:
    """All sums of the test for drifts Z of shape (whales,) or (worlds, whales)"""

    def __init__(self, d, P, Q):
        U, D, R, H, B, Z = d
        have = np.unique(Q[:, 0])                                                     # pairs with a stranger
        self.pairs, self.k = P[have], np.searchsorted(have, Q[:, 0])
        self.a, self.b, self.n = Q[:, 1], Q[:, 2], np.bincount(self.k)
        self.c = np.cos(np.radians(B[self.pairs[:, 0]] - B[self.pairs[:, 1]]))
        self.s = np.cos(np.radians(B[self.a] - B[self.b]))
        self.day = D[self.pairs[:, 0]]
        self.weeks, self.g = np.unique(aeon.weeks(self.day), return_inverse=True)
        self.h = self.g[self.k]
        self.f = 1.0

    def sums(self, Z):
        """per week: of the pairs, their size, of the strangers, their size. Every pair counts its strangers together once"""
        i, j = self.pairs.T
        x, y = self.c * Z[i] * Z[j], self.s * Z[self.a] * Z[self.b] / self.n[self.k]
        w = len(self.weeks)
        return np.array([np.bincount(self.g, x, w), np.bincount(self.g, abs(x), w), np.bincount(self.h, y, w), np.bincount(self.h, abs(y), w)])

    def score(self, Z, reps=REPS):
        """pairs, strangers, the difference: value and interval, arms as long as few weeks ask for"""
        T = self.sums(Z)
        k = np.random.default_rng(0).multinomial(len(self.weeks), np.full(len(self.weeks), 1 / len(self.weeks)), size=reps)
        t = T @ k.T
        with np.errstate(invalid="ignore", divide="ignore"):
            full = np.array([T[0].sum() / T[1].sum(), T[2].sum() / T[3].sum()])
            draws = np.array([t[0] / t[1], t[2] / t[3]])
        full, draws = np.append(full, full[0] - full[1]), np.vstack([draws, draws[0] - draws[1]])
        lo, hi = np.nanpercentile(draws, [2.5, 97.5], axis=1)
        return full, np.array([full - self.f * (full - lo), full + self.f * (hi - full)]).T

    def widen(self, Z):
        """The arms of an interval from few unequal weeks are too short (#2716). The factor comes from the sizes alone, middle one of nine sets of worlds"""
        w = self.sums(Z)[1]
        w = w[w > 0]
        light = np.minimum(w.mean() / w, 100)
        light /= light.mean()
        k = np.random.default_rng(6).multinomial(len(w), np.full(len(w), 1 / len(w)), size=REPS) * w
        out = []
        for seed in range(SETS):
            rng, worst = np.random.default_rng(seed), 0
            for skewed in (False, True):
                for own in (1, .5, 0):
                    e = rng.normal(size=(WORLDS, len(w)))
                    if skewed:
                        e = (e * (.4 * e + np.sqrt(.84) * rng.normal(size=e.shape)) - .4) / np.sqrt(1.16)
                    e *= np.sqrt(own + (1 - own) * light)
                    m, (lo, hi) = e @ w / w.sum(), np.percentile(e @ (k / k.sum(1, keepdims=True)).T, [2.5, 97.5], axis=1)
                    worst = max(worst, np.quantile(np.where(m > 0, m / np.maximum(m - lo, 1e-12), m / np.minimum(m - hi, -1e-12)), .95))
            out.append(worst)
        self.f, self.worth = max(1.0, float(np.median(out))), w.sum() ** 2 / (w @ w)
        return self


def verdict(v, q):
    if q[2, 0] > 0:
        return "more than the hour"
    return "the hour is enough" if q[0, 0] > 0 and q[1, 0] > v[0] / 2 else "undecided"


# ------------------------------------------------------------------ made-up courses


def wander(t, tau, rng, n):
    """n numbers for every time t, alike for times closer than about tau"""
    o, out = np.argsort(t, kind="stable"), np.empty((len(t), n))
    x = rng.normal(size=n)
    for k, i in enumerate(o):
        if k and t[i] > t[o[k - 1]]:
            r = np.exp(-(t[i] - t[o[k - 1]]) / tau)
            x = r * x + np.sqrt(1 - r * r) * rng.normal(size=n)
        out[i] = x
    return out


def velocity(world, d, rng):
    """east and north for every whale"""
    U, H, v = d[0], d[3], np.zeros((len(d[0]), 2))
    for u in np.unique(U):
        k = U == u
        t, p = H[k], 2 * np.pi * H[k] / DAY
        if world == "hours":                                                          # the finding: whales near in time share a velocity for some hours
            v[k] = wander(t, HALF_LIFE, rng, 2)
        elif world == "place":                                                        # always the same way
            v[k] = rng.normal(size=2)
        elif world.startswith("clock"):                                               # a way for every hour, for good or changing within so many days
            tau = float(world[5:] or 1e9)
            x = wander(np.floor(t / DAY), tau, rng, 4)
            v[k] = np.cos(p)[:, None] * x[:, :2] + np.sin(p)[:, None] * x[:, 2:]
    return v


def made(world, size, d, rng):
    b = np.radians(d[4])
    v = velocity(world, d, rng)
    return np.clip(rng.permutation(d[5]) + size * (v[:, 0] * np.cos(b) - v[:, 1] * np.sin(b)), -F.CUT, F.CUT)


def size_for(world, target, d, test, n=60):
    """so strong that pairs of one recording score the target on average"""
    if world == "nothing":
        return 0.0
    sizes, got = np.array([.4, .7, 1.0, 1.4, 1.9, 2.5, 3.5]), []
    for s in sizes:
        rng = np.random.default_rng(1)
        got.append(np.mean([(lambda T: T[0].sum() / T[1].sum())(test.sums(made(world, s, d, rng))) for _ in range(n)]))
    return float(np.interp(target, got, sizes))


def worlds(d, test, target, n):
    for world in ("nothing", "place", "clock", "clock15", "clock5", "hours"):
        s, rng = size_for(world, target, d, test), np.random.default_rng(2)
        r = [test.score(made(world, s, d, rng), 1000) for _ in range(n)]
        said = [verdict(*x) for x in r]
        v = np.mean([x[0] for x in r], 0)
        print(f"  {world:8s} size {s:.2f}: pairs {v[0]:+.2f}, strangers {v[1]:+.2f}   " + ", ".join(f"{k} {said.count(k) / n:.1%}" for k in ("more than the hour", "the hour is enough", "undecided")), flush=True)


if __name__ == "__main__":
    what, group = sys.argv[1:3]
    d, P = load(group)
    test = Test(d, P, strangers(d, P)).widen(d[5])
    print(f"{group}: {len(d[0])} whales, {len(set(d[0]))} recorders, {len(P)} pairs. {len(test.pairs)} pairs on {len(set(test.day))} days in {len(test.weeks)} weeks have a stranger, "
          f"in the middle {np.median(test.n):.0f}. The weeks count like {test.worth:.0f} equal ones, arms {test.f:.2f} times as long")
    if what == "worlds":
        worlds(d, test, .09 if group == "entrance" else .28, int(sys.argv[3]) if len(sys.argv) > 3 else 1000)
    if what == "score":
        def show(name, t):
            v, q = t.score(d[5], 10000)
            print(f"  {name:52s} " + "   ".join(f"{k} {a:+.2f} ({l:+.2f} to {h:+.2f})" for k, a, (l, h) in zip(("pairs", "strangers", "more by"), v, q)) + f"   {len(t.pairs)} pairs, {len(t.weeks)} weeks")
            return v, q
        print("  ->", verdict(*show("planned", test)))
        for name, kw in (("strangers within 20 degrees of the replaced whale", dict(like=20)), ("strangers within 1 hour", dict(clock=1)), ("strangers 1 to 3 days away", dict(near=1, far=3)), ("strangers 15 to 60 days away", dict(near=15, far=60)),
                         ("strangers 3 to 7 days away", dict(near=3, far=7))):
            show(name, Test(d, P, strangers(d, P, **kw)).widen(d[5]))
        top = test.weeks[np.argsort(-test.sums(d[5])[1])[:2]]
        keep = ~np.isin(aeon.weeks(d[1][P[:, 0]]), top)
        show("without the two heaviest weeks", Test(d, P[keep], strangers(d, P[keep])).widen(d[5]))
