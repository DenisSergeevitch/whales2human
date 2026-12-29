"""Withhold the catalogue, then forget even the group membership."""
from collections import defaultdict, namedtuple
import csv
from functools import cache
from itertools import combinations
from pathlib import Path
from statistics import median
import sys

import numpy as np
from scipy.cluster.hierarchy import fclusterdata

sys.path.insert(0, str(Path(__file__).resolve().parent))
from detect import FILES, HZ, MS, config

Point = namedtuple('Point', 't lag d margin')
Window = namedtuple('Window', 'time groups delays costs')
SHIFTS = (0, -90, -60, -35, 35, 60, 90)


def inputs(folder, name):
    sets = {'A': [], 'B': []}
    with (folder / (name+'.csv')).open() as f:
        for r in csv.DictReader(f):
            sets[r['set']].append(Point(int(r['t']), int(r['l1']), float(r['d']), float(r['margin'])))
    return sets['A'], sets['B']


def join(a, b, cfg, shift):
    left, right, ratio, _ = cfg
    delta = (left[0]-right[0])/ratio * MS
    links = [(x, y) for x in a for y in b if 0 <= y.t+shift*MS < 60*HZ
             and abs(x.t-delta*x.d-y.t-shift*MS) <= MS and abs(x.d-y.d) <= .20]
    return [(x, y) for x, y in links if sum(z == x for z, _ in links) == 1
            and sum(z == y for _, z in links) == 1]


def triangles(rows, side, error=75):
    pts = [p[side] for p in rows]
    slopes = {}
    for i, j in combinations(range(len(pts)), 2):
        x, y = pts[i], pts[j]
        slopes[i, j] = 1000*max(0, abs(x.lag-y.lag)-2*error)/abs(x.t-y.t)
    for i, j, k in combinations(range(len(pts)), 3):
        yield (i, j, k), min(slopes[i, j], slopes[i, k], slopes[j, k])


def bounds(rows, side, rate=6, error=75):
    # A two-coloring exists iff there is no chain of three conflicts.
    triplets = list(triangles(rows, side, error))
    conflicts = [sum(1 << i for i in tri) for tri, r in triplets if r > rate]

    @cache
    def drop(mask):
        for edge in conflicts:
            if edge & mask == 0:
                return 1+min(drop(mask | (1 << i)) for i in range(len(rows)) if edge >> i & 1)
        return 0
    return drop(0), max((r for _, r in triplets), default=0.)


def costs(rows, rate=6, error=75):
    return tuple(bounds(rows, k, rate, error)[0] for k in (0, 1))


def groups(rows):
    if len(rows) < 9:
        return
    labels = fclusterdata(np.array([[x.d] for x, _ in rows]), .25,
                          criterion='distance', method='complete')
    bins = defaultdict(list)
    for label, p in zip(labels, rows):
        bins[label].append(p)
    ordered = sorted((median(m[0].d for m in g), g) for g in bins.values() if len(g) >= 3)
    for triple in combinations(ordered, 3):
        d, gs = zip(*triple)
        if min(np.diff(d)) >= 1 and max(g[0][0].t for g in gs) < min(g[-1][0].t for g in gs):
            yield d, gs


def scan(rows, single=False):
    for i in range(233):
        start = i*HZ//4
        selection = [p for p in rows if start <= p[0].t < start+2*HZ]
        for d, gs in groups(selection):
            loss = None if single else costs(sum(gs, []))
            yield Window(i/4, gs, d, loss)


def components(cases):
    active = []
    for case in cases:
        if active and active[-1].time+2 <= case.time:
            yield active
            active = []
        active.append(case)
    if active:
        yield active


def copies(g, h):
    # The state is last match, count and a feasible interval of lags.
    # Units of 1/80 sample keep the 12.5 ms/s allowance integral.
    states = []
    for x, _ in g:
        for y, _ in h:
            lo = max(2*MS, y.t-x.t-2*MS)*80
            hi = min(2000*MS, y.t-x.t+2*MS)*80
            if lo > hi:
                continue
            more = [(x.t, y.t, 1, lo, hi)]
            for a, b, count, l, r in states:
                if x.t > a and y.t > b:
                    drift = x.t-a
                    low, high = max(lo, l-drift), min(hi, r+drift)
                    if low <= high:
                        more.append((x.t, y.t, count+1, low, high))
            states.extend(more)
    return max((s[2] for s in states), default=0)


def rank(w):
    return -min(w.costs), -sum(map(len, w.groups)), w.time, w.delays


def describe(w):
    rows = sum(w.groups, [])
    clear = [p for p in rows if min(x.margin for x in p) > .05]
    print('representative', w.time, 'groups', list(map(len, w.groups)),
          'delay', np.round(w.delays, 5), 'drops', w.costs)
    print('rates', [round(bounds(rows, k)[1], 5) for k in (0, 1)],
          '12', costs(rows, 12), '24', costs(rows, 24), 'wide', costs(rows, 6, 150),
          'clear', len(clear), costs(clear))
    for i, g in enumerate(w.groups):
        print('group', i+1, 'A time / raw A,B lags ms',
              ' '.join(f'{a.t/HZ:.6f}/{a.lag/MS:.3f}/{b.lag/MS:.3f}' for a, b in g))
    for (i, g), (j, h) in combinations(enumerate(w.groups), 2):
        print('pair', i+1, j+1, 'drops', costs(g+h), 'copies', copies(g, h), copies(h, g))


def run(folder, name):
    a, b = inputs(folder, name)
    single = list(scan([(x, None) for x in a], True))
    print(name, 'A-only windows', len({w.time for w in single}))
    for shift in SHIFTS:
        rows = join(a, b, config(name), shift)
        hits = list(scan(rows))
        leads = [w for w in hits if min(w.costs) >= 2]
        print('shift, links, windows, robust, robust >=4', shift, len(rows), len({w.time for w in hits}),
              len({w.time for w in leads}), len({w.time for w in leads if min(map(len, w.groups)) >= 4}))
        for w in hits:
            print('window', w.time, np.round(w.delays, 3), list(map(len, w.groups)), w.costs)
        for part in components(leads):
            print('component', part[0].time, part[-1].time+2)
            describe(min(part, key=rank))


if __name__ == '__main__':
    for name in FILES:
        run(Path(sys.argv[1]), name)
