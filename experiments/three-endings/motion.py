"""Spacing, assignment checks and movement descriptions on primary support."""
from collections import Counter
from itertools import combinations, product
from math import floor

import numpy as np

from cohort import movement
from triples import key


TIE = 1e-13


def select(calls, kept):
    def apart(i, j):
        return calls[i].tag != calls[j].tag or abs(calls[i].s-calls[j].s) > 18
    pool = [r for r in kept if all(apart(i, j) for i, j in combinations(r.ids, 2))]
    pool.sort(key=lambda r: (-floor(1e8*r.m), key(calls, r.ids)))
    chosen, seen = [], []
    for r in pool:
        if all(apart(i, j) for i in r.ids for j in seen):
            chosen.append(r)
            seen.extend(r.ids)
    assert len(set(seen)) == 3*len(chosen)
    common = set.intersection(*(set(key(calls, r.ids)) for r in kept))
    print("Lines in every qualifying triple", *sorted(common))
    print("Date | primary | within >18s | disjoint | same REC+Bout")
    for d in sorted({x.date for x in calls}):
        sets = [[r for r in subset if calls[r.ids[0]].date == d] for subset in (kept, pool, chosen)]
        print(d, *map(len, sets), sum(len({calls[i].bout for i in r.ids}) == 1 for r in sets[-1]))
    print("Triple, date, distinct event and group counts")
    for label, subset in zip(("primary", "spaced", "disjoint"), (kept, pool, chosen)):
        idx = {i for r in subset for i in r.ids}
        print(label, len(subset), len({calls[i].date for i in idx}), len(idx),
              len({calls[i].group for i in idx}))
    print("Lost to internal and external proximity", len(kept)-len(pool), len(pool)-len(chosen))
    for r in chosen:
        print("Selected lines", *key(calls, r.ids), "margin", f"{r.m:.10g}")
    return chosen


class Study:
    def __init__(self, calls, chosen):
        self.records = chosen
        self.calls = calls
        self.ids = np.array([r.ids for r in chosen])
        self.first = first = [calls[i] for i in self.ids[:, 0]]
        counts = Counter(x.date for x in first)
        self.days = sorted(counts)
        self.groups = sorted({x.group for x in first})
        self.day = np.array([self.days.index(x.date) for x in first])
        self.group = np.array([self.groups.index(x.group) for x in first])
        self.by_day = np.eye(len(self.days))[self.day]
        self.by_group = np.eye(len(self.groups))[self.group]
        self.signs = np.array(list(product((-1, 1), repeat=len(self.groups)))).T
        self.exclude = 1 - np.eye(len(self.days))
        n = np.array([counts[x.date] for x in first])
        m = np.array([r.m for r in chosen])
        self.weights = np.stack([r.w for r in chosen]) * (m/n)[:, None, None]
        self.den = (3*m*m/n) @ self.by_day
        self.total = self.den.sum()
        self.structure = len(chosen)*3 >= 100 and np.all(self.den @ self.exclude > 0)

    def values(self, y):
        return -np.einsum("tjk,...tjqk->...tq", self.weights, y)

    def score(self, y):
        """Axes ~, triple, position, post/pre, k. Ties on raw numerators."""
        contrib = self.values(y)
        parts = contrib.sum(axis=-2)/self.total
        delta = contrib[..., 0]-contrib[..., 1]
        days = delta @ self.by_day
        cyc = [delta @ self.by_group]
        for j in (1, 2):
            sides = self.values(np.roll(y, j, axis=-3))
            cyc.append((sides[..., 0]-sides[..., 1]) @ self.by_group)
        cyc = np.stack(cyc, axis=-1)
        assert np.max(abs(cyc.sum(axis=-1))) < TIE
        assert np.all(np.var(cyc, axis=-1) >= cyc[..., 0]**2/2 - TIE)
        observed = cyc[..., 0].sum(axis=-1)
        pos = observed > 0
        post = parts[..., 0] > 0
        g = (np.ptp(cyc, axis=-1) > TIE).sum(axis=-1)
        tail = ((cyc[..., 0] @ self.signs) >= observed[..., None]-TIE).sum(axis=-1)
        lodo = np.all(days @ self.exclude > 0, axis=-1)
        passed = self.structure & (g >= 5) & pos & post & lodo & (tail <= .05*self.signs.shape[1])
        assert np.isfinite(parts).all()
        return (pos, post, passed), (parts, days, cyc, tail)


def describe(study, traces):
    v = traces[study.ids.ravel()]
    def read(channel=0, shift=0):
        return movement(v, channel, shift).reshape(-1, 3, 2, 61)
    y = read()
    (_, _, passed), (parts, days, cyc, tail) = study.score(y)
    print("M post pre difference", *(f"{a:.8f}" for a in (*parts, parts[0]-parts[1])))
    print("Date numerator denominator deletion")
    num, den = (b @ study.exclude for b in (days, study.den))
    for i, d in enumerate(study.days):
        drop = f"{num[i]/den[i]:.8f}" if den[i] > 0 else "undefined"
        print(d, f"{days[i]:.10g} {study.den[i]:.10g}", drop)
    print("Group s0 s1 s2 sum spread variance s0^2/2")
    for g, row in zip(study.groups, cyc):
        vals = (*row, sum(row), np.ptp(row), np.var(row), row[0]**2/2)
        print(g, *(f"{a:.9g}" for a in vals))
    totals = np.array([sum(x) for x in product(*cyc)])
    obs = cyc[:, 0].sum()
    print("Cyclic upper tail", np.sum(totals >= obs-TIE), "of", len(totals),
          "including ties", np.sum(abs(totals-obs) <= TIE))
    print("Sign upper tail", tail, "of", study.signs.shape[1], "full pass", bool(passed))
    acc = study.score(read(channel=1))[1][0]
    print("A post pre difference", *(f"{a:.8f}" for a in (*acc, acc[0]-acc[1])))
    tags = sorted({x.tag for x in study.first})
    by_tag = np.array([[x.tag == t for t in tags] for x in study.first])
    grid = []
    for shift in range(-10, 11):
        values = study.values(read(shift=shift))
        grid.append((values[:, 0]-values[:, 1]) @ by_tag / study.total)
    grid = np.asarray(grid)
    print("Common shifts -1 to 1 s by .1", *(f"{z:.7f}" for z in grid.sum(1)))
    print("Individual shift range", f"{grid.min(0).sum():.8f} {grid.max(0).sum():.8f}")
    return y


def raw_check(root, study, traces):
    """Direct half-angle calculation on the unresampled 10 Hz files used here."""
    from math import atan2, degrees, dist, fsum, hypot, log1p
    from scipy.io import loadmat

    selected = {}
    for x in study.first:
        if x.tag not in selected:
            path = root / "S06" / ("sw"+x.date+x.tag[-1]+"prh10.mat")
            mat = loadmat(path, variable_names=["M", "A", "fs"])
            assert mat["fs"].item() == 10
            selected[x.tag] = mat

    def unit(x):
        size = hypot(*x)
        return tuple(t/size for t in x)

    def angle(raw, i):
        u = unit(raw[i-5])
        v = unit(raw[i+5])
        return log1p(degrees(2*atan2(dist(u, v), dist(u, tuple(-t for t in v)))))

    for channel, name in enumerate(("M", "A")):
        diffs = []
        v = traces[study.ids.ravel()]
        for shift in range(-10, 11):
            ref = movement(v, channel, shift).reshape(-1, 3, 2, 61)
            for j, r in enumerate(study.records):
                for i, idx in enumerate(r.ids):
                    arm = study.calls[idx]
                    raw = selected[arm.tag][name]
                    start = int(10*arm.s)+shift
                    for side, direction in enumerate((1, -1)):
                        val = fsum(w*angle(raw, start+k*direction)
                                   for k, w in enumerate(r.w[i], 15))
                        diffs.append(abs(val - r.w[i] @ ref[j, i, side]))
        print("Raw half-angle check, max score error over 21 shifts", name, f"{max(diffs):.3g}")
        assert max(diffs) < 1e-9
