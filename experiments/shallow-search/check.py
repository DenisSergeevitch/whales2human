"""Independent T-509 recount from the original files. No scorer imports."""
import csv
import hashlib
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import pairwise, product
from math import degrees, dist, isclose
from pathlib import Path
from statistics import mean, median
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat

PAIRS = [("119a", "119b", "1870.17"), ("061b", "061c", "3833.84"),
         ("078a", "078c", "2466.84"), ("090a", "090b", "1449.72"),
         ("091a", "091b", "2011.47")]


class Event(NamedTuple):
    b: str
    sec: int
    tick: int
    fast: bool
    x: tuple
    checks: tuple


def read(root):
    traces, marks = {}, {}
    limits = {"061b": 26830, "078a": 35600, "090b": 32485, "119a": 33470, "119b": 31620}
    for line in Path(__file__).with_name("files.sha256").read_text().splitlines():
        sha, name = line.split()
        path = root/name
        with path.open("rb") as f:
            assert hashlib.file_digest(f, "sha256").hexdigest() == sha
        if name.endswith(".mat"):
            tag = path.stem[:9]
            r = loadmat(path, variable_names=["p", "pitch"])
            height = min(len(r["p"])//10, limits.get(tag[5:], 10**6)) - 30
            traces[tag[5:]] = (r["p"].ravel()[:10*height], r["pitch"].ravel()[:10*height])
            marks['"'+tag+'"'] = {}
    with (root/"clall.txt").open(encoding="ascii") as f:
        next(f)
        for i, line in enumerate(f, 2):
            _, t, name, _ = line.split()
            if name in marks:
                marks[name].setdefault(D(t).quantize(D(".000000001")), i)
    return traces, {tag[6:-1]: sorted(times) for tag, times in marks.items()}, {
        tag[6:-1]: rows for tag, rows in marks.items()}


def gaps(train):
    return [b-a for a, b in pairwise(train) if D(".25") <= b-a <= D("1.5")]


def duplicate(train, local, lag):
    for i, t in enumerate(train[:-4]):
        for k, u in enumerate(local[:-4]):
            if abs(t-u-lag) <= D("2.5") and all(
                abs((train[i+j]-train[i+j-1])-(local[k+j]-local[k+j-1])) <= D(".002")
                for j in range(1, 5)
            ):
                return True
    return False


def motion(trace, k):
    p, pitch = trace
    depth = median(p[k-9:k+1])
    return depth, (depth-median(p[k-59:k-49]))/5, degrees(sum(pitch[k-9:k+1])/10)


def collect(data, a, b, lag, stride):
    traces, times, loc = data
    p, _ = traces[b]
    # Last deeper sample for eligibility, first sustained crossing for labels.
    deep = np.flatnonzero(p > 10)
    shallow = np.flatnonzero(p <= 20)
    hits = np.flatnonzero(p >= 30)
    nxt = shallow.searchsorted(hits)
    ok = np.append(shallow, len(p))[nxt] > hits+100
    good = hits[ok]
    x, y = times[a], times[b]
    for s in range(600, len(p)//10-190, stride):
        cutoff = D(s) + lag - 5
        j = 10*s
        if not 595 <= cutoff < len(traces[a][0])//10-5:
            continue
        prev = deep.searchsorted(j, side="right")
        age = min(600, (j-deep[prev-1])/10) if prev else 600
        if age <= 30:
            continue
        u, v, w = motion(traces[a], int(10*cutoff))
        if u < 30:
            continue
        z = [bisect_right(x, cutoff-k) for k in (40, 20, 0)]
        cue = x[z[1]:z[2]]
        gs = gaps(cue)
        if len(gs) < 8:
            continue
        d, r, angle = motion(traces[b], j)
        start, r0, angle0 = motion(traces[b], j-250)
        if min(angle, angle0) < -5 or max(r, r0) >= .2:
            continue
        local = y[bisect_right(y, s-60):bisect_right(y, s)]
        if duplicate(cue, local, lag):
            continue
        old = gaps(x[z[0]:z[1]])
        x0 = (d/3, r/.2, angle/15, age/180, len(local)/20, u/200, v, w/30,
              (z[1]-z[0])/20, (float(median(old))-.5)/.15 if old else 0, int(bool(old)))
        idx = good.searchsorted(j+1)
        hit = int(good[idx]) if idx < len(good) and good[idx] <= j+1800 else 0
        checks = (a, loc[a][cue[0]], loc[a][cue[-1]], len(gs), float(median(gs)),
                  start-motion(traces[b], j-450)[0])
        yield Event(b, s, hit, median(gs) < D(".5"), x0, checks)


def rebuild(data, pairs, shift=0, stride=60):
    for a, b, t in pairs:
        lag = D(t) + D(shift)/100
        yield from collect(data, a, b, lag, stride)
        yield from collect(data, b, a, -lag, stride)


def forecasts(pool, targets):
    groups = defaultdict(list)
    for r in pool:
        groups[r.b[:3]].append(r)
    for e in targets:
        near = [h for day, g in groups.items() if day != e.b[:3]
                for h in sorted(g, key=lambda h: dist(e.x, h.x))[:5]]
        p = (1+sum(h.tick != 0 for h in near))/(len(near)+2)
        q = (1+sum(h.fast for h in near))/(len(near)+2)
        f = 1/(1+(1/p-1)*2**(q-e.fast))
        yield p, q, f, (p-f)*(p+f-2*(e.tick > 0))


def verify(pool, targets, rows):
    assert len(rows) == len(targets)
    for e, (p, q, f, gain), row in zip(targets, forecasts(pool, targets), rows):
        a, first, last, n, gap, prior = e.checks
        assert (row["day"], row["A"], row["B"]) == (e.b[:3], a, e.b)
        for key, x in zip("second first_line last_line gaps crossing_tick".split(),
                          (e.sec, first, last, n, e.tick)):
            assert int(row[key]) == x, (e, key)
        for key, x in zip("median_s prior_m history expected_fast cue saving".split(),
                          (gap, prior, p, q, f, gain)):
            assert isclose(float(row[key]), x, rel_tol=0, abs_tol=1e-10), (e, key)
    print("verified", len(targets), "fast / slower departures",
          [(sum(e.tick > 0 for e in targets if e.fast == k), sum(e.fast == k for e in targets))
           for k in (True, False)])


def saving(events):
    by_day = defaultdict(list)
    for e, values in zip(events, forecasts(events, events)):
        by_day[e.b[:3]].append(values[-1])
    return mean(map(mean, by_day.values()))


def grid_bound(events):
    # Independent numerical check on log(R). Each squared error has slope
    # at most 2 * 1/4. Beyond 200 the probabilities are within
    # 16 exp(-200/17) of their limiting flags, since p,q are in [1,16]/17.
    counts = Counter(e.b[:3] for e in events)
    grid = np.linspace(0., 200., 40001)
    gains = np.zeros_like(grid)
    limit = 0
    for e, (p, q, _, _) in zip(events, forecasts(events, events)):
        assert min(p, q) >= 1/17 and max(p, q) <= 16/17
        y = e.tick > 0
        scale = len(counts)*counts[e.b[:3]]
        f = 1/(1+np.exp(np.log((1-p)/p)+(q-e.fast)*grid))
        gains += ((p-y)**2 - (f-int(y))**2)/scale
        limit += ((p-y)**2 - (e.fast-y)**2)/scale
    ceiling = max(gains.max()+.5*.0025, limit+32*np.exp(-200/17))
    print("log grid max", gains.max(), "conservative bound", ceiling)
    assert ceiling < .005


def rotations(dev, events):
    # For each shifted flag vector recompute the forecast in log-odds form.
    by_tag = defaultdict(list)
    for e, (p, q, _, _) in zip(events, forecasts(dev, events)):
        by_tag[e.b].append((e, p, q))
    scores = []
    for g in by_tag.values():
        scores.append([sum((1/(1+(1/p-1)*2**(q-g[(i+offset) % len(g)][0].fast))
                            - (e.tick > 0))**2 for i, (e, p, q) in enumerate(g))
                       for offset in range(len(g))])
    sums = list(map(sum, product(*scores)))
    print("April loss", sums[0]/len(events), "as good", sum(v <= sums[0]+1e-12 for v in sums),
          "of", len(sums))


def main(root, early, later):
    data = read(root)
    grids = [[] for _ in range(60)]
    for e in rebuild(data, PAIRS[:-1], stride=1):
        grids[e.sec % 60].append(e)
    dev = grids[0]
    with early.open() as f:
        rows = list(csv.DictReader(f))
        assert all(int(r["shift_cs"]) == 0 for r in rows)
        verify(dev, dev, rows)
    with later.open() as f:
        rows = list(csv.DictReader(f))
    assert {int(r["shift_cs"]) for r in rows} == {0, -1127, 1127}
    for shift in (0, -1127, 1127):
        targets = list(rebuild(data, PAIRS[-1:], shift))
        verify(dev, targets, [r for r in rows if int(r["shift_cs"]) == shift])
        if not shift:
            rotations(dev, targets)
    gains = list(map(saving, grids))
    print("development", gains[0], "positive origins", sum(g > 0 for g in gains), "of 60")
    retained = [e for e in dev if e.b != "061c"]
    grid_bound(dev)
    grid_bound(retained)
    print("exclude 061c as recipient", len(retained), saving(retained))
    print("also omit 078c at 24465.4", saving(
        [e for e in retained if (e.b, e.tick) != ("078c", 244654)]))
    for key in sorted({(e.b, e.tick) for e in dev if e.tick}):
        reduced = [e for e in dev if (e.b, e.tick) != key]
        if saving(reduced) <= 0:
            print("loses without", key, saving(reduced))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
