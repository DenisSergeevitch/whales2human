"""Apply certified filters at the originally specified weights."""
from collections import Counter
from itertools import product

import numpy as np

from cohort import movement, UNIT
from guard import K, shapes
from check import challenge, direct


class Score:
    def __init__(self, calls, pairs):
        self.ids = sorted({i for r in pairs for i in (r.i, r.j)})
        self.calls = [calls[i] for i in self.ids]
        self.d = np.array([x.d/UNIT for x in self.calls])
        self.tags = [np.flatnonzero([x.tag == key for x in self.calls])
                     for key in sorted({x.tag for x in self.calls})]
        counts = Counter(calls[r.i].date for r in pairs)
        self.days = sorted(counts)
        self.counts = counts
        self.which = np.array([self.days.index(x.date) for x in self.calls])
        labels = {x.date: x.group for x in self.calls}
        self.groups = sorted(set(labels.values()))
        self.membership = np.array([[labels[d] == g for g in self.groups] for d in self.days])
        self.signs = np.array(list(product((-1., 1.), repeat=len(self.groups))))
        self.den = np.zeros(len(self.days))
        self.W = np.zeros((len(self.ids), len(K)))
        for r in pairs:
            i, j = self.ids.index(r.i), self.ids.index(r.j)
            n = counts[calls[r.i].date]
            self.W[i] += r.m * r.w / n
            self.W[j] -= r.m * r.w / n
            self.den[self.which[i]] += 2 * r.m**2 / n
        self.total = self.den.sum()
        self.support = (len(self.ids) >= 100 and len(self.groups) >= 5 and
                        np.all(self.total - self.den > 0))

    def by_event(self, y):
        # Last axes events, post/pre, k. Negative sign turns a dip into a gain.
        return -np.einsum("nk,...nck->...nc", self.W, y)

    def status(self, y):
        events = self.by_event(y)
        daily = (events[..., 0]-events[..., 1]) @ np.eye(len(self.days))[self.which]
        coeff = events.sum(axis=-2)/self.total
        primary = daily.sum(axis=-1)
        flips = daily @ self.membership @ self.signs.T
        tail = np.mean(flips >= primary[..., None]-1e-10, axis=-1)
        lodo = (primary[..., None]-daily > 0).all(axis=-1) & np.all(self.total-self.den > 0)
        passed = (primary > 0) & (coeff[..., 0] > 0) & (tail <= .05) & lodo
        return coeff, daily, tail, passed


def adverse(design, calls, pairs):
    rng = np.random.default_rng(3381)
    for r in pairs:
        a, b = calls[r.i], calls[r.j]
        challenge(r.m, r.w, a.d, b.d, a.p, b.p, rng)
    worst, near, gains = [], [], []
    for row, call in zip(design.W, design.calls):
        h = shapes(call.d)[1]
        values = h @ row
        worst.append(h[np.argmin(values)])
        near.append(h[np.flatnonzero(values <= values.min()+1e-10)[0]])
        gains.append(values.min()/design.total)
    half = (len(gains)+1)//2
    assert sum(gains) >= 1-1e-7
    assert (np.array(worst)*design.W).sum()/design.total >= 1-1e-7
    print("Unit dip guarantee, all and worst half", f"{sum(gains):.8f}",
          half, f"{sum(sorted(gains)[:half]):.8f}")
    print("Independent unit Y noise SD", f"{np.linalg.norm(design.W)/design.total:.8f}")
    print("100 random challenges per pair passed", len(pairs)*100)
    print("Gain grid, each row varies center offset")
    for widths, offsets in [([1, 1.37, 2, 2.63, 3], [-.15, -.073, 0., .081, .15]),
                             ([.8, 3.2], [-.35, .35])]:
        print("offsets", *offsets)
        for width in widths:
            g = [np.sum(design.W*direct(3+design.d+v, width))/design.total for v in offsets]
            if 1 <= width <= 3:
                assert min(g) >= 1-1e-7
            print("width", width, *(f"{z:.8f}" for z in g))
    return np.array(worst), np.array(near)


def observations(design, calls, pairs, traces):
    y = movement(traces)
    (post, pre), daily, tail, passed = design.status(y[design.ids])
    print("Supported", bool(design.support), "conditional pass", bool(passed))
    print("M post pre difference", *(f"{v:.8f}" for v in (post, pre, post-pre)))
    print("Tail", round(tail*len(design.signs)), "/", len(design.signs))
    print("Date group events pairs numerator denominator deletion coefficient")
    for day in sorted({x.date for x in calls}):
        group = next(x.group for x in calls if x.date == day)
        if day in design.days:
            i = design.days.index(day)
            n, num, den = sum(design.which == i), daily[i], design.den[i]
        else:
            n, num, den = 0, 0., 0.
        drop = (daily.sum()-num)/(design.total-den) if design.total > den else np.nan
        print(day, group, n, design.counts[day], f"{num:.10g} {den:.10g} {drop:.8f}")
    a, b = design.status(movement(traces, channel=1)[design.ids])[0]
    print("A post pre difference", *(f"{v:.8f}" for v in (a, b, a-b)))
    bout = [r for r in pairs if calls[r.i].bout == calls[r.j].bout]
    if bout:
        sub = Score(calls, bout)
        a, b = sub.status(y[sub.ids])[0]
        print("Same REC and Bout", len(bout), "pairs", len(sub.ids), "events",
              *(f"{v:.8f}" for v in (a, b, a-b)))
    else:
        print("Same REC and Bout 0 pairs, undefined")
    grid = []
    for shift in range(-10, 11):
        ev = design.by_event(movement(traces[design.ids], shift=shift))
        grid.append([(ev[idx, 0]-ev[idx, 1]).sum()/design.total for idx in design.tags])
    grid = np.array(grid)
    print("Common shifts -1 to +1 s by .1", *(f"{v:.7f}" for v in grid.sum(axis=1)))
    print("Individual tag shift range", f"{grid.min(0).sum():.7f} {grid.max(0).sum():.7f}")
    return y[design.ids]
