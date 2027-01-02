"""Bounds on the number of comparable moments, without scoring any response."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from dataclasses import dataclass
import math
from pathlib import Path
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent.resolve()))

import numpy as np
from inputs import inputs

# Time units internally are ticks of 0.1 s. The outward pad is in ticks, m or m/s.
PAD = 1e-7
SPACINGS = (100, 600, 1500)
NAMES = ("regular", "apart10", "apart60", "apart150", "dense",
         "regular-without-speed", "apart10-without-speed")


@dataclass(frozen=True)
class Event:
    start: float
    end: float
    intervals: tuple[float, ...]


def wearer_events(path, name):
    events = []
    skipped = 0
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream)
        total = sum(k.startswith("ICI") for k in rows.fieldnames)
        for row in rows:
            if row["Tag"] != name or row["Focal"].strip() not in ("1", "1.0"):
                continue
            try:
                n = int(float(row["nClicks"]))
            except ValueError:
                continue
            if n < 2:
                continue
            if n-1 > total:
                skipped += 1
                continue
            ii = tuple(float(row["ICI" + str(k)] or "nan") for k in range(1, n))
            if not all(x > 0 and math.isfinite(x) for x in ii):
                continue
            t = float(row["TsTo"])
            d = float(row["Duration"] or "nan")
            dur = d if math.isfinite(d) and d > 0 else sum(ii)
            events.append(Event(t*10, (t+dur)*10, ii))
    return sorted(events, key=lambda x: x.start), skipped


def copies(a, b):
    return len(a.intervals) == len(b.intervals) and all(
        abs(x-y) <= .002 for x, y in zip(a.intervals, b.intervals))


def spacing(ix, minimum):
    if not len(ix):
        return 0
    j, n = 0, 0
    while j < len(ix):
        n += 1
        j = np.searchsorted(ix, ix[j] + minimum)
    return n


def regular(ix):
    return int(np.bincount(ix % 100).max()) if len(ix) else 0


def support(ix, upper):
    return (regular(ix), *(spacing(ix, d-int(upper)) for d in SPACINGS))


class Track:
    def __init__(self, path, item):
        name, on, first, last, depth = item
        self.events, self.long = wearer_events(path, name)
        self.on = round(on*10)
        assert self.on == on*10
        self.start, self.stop = first*10, last*10
        self.depth = depth
        self.last = len(depth)-1
        assert np.isfinite(depth).all(), "Finite checks need explicit windows for this record"
        self.speed = np.full(len(depth), np.nan)
        self.speed[200:] = (depth[200:] - depth[:-200]) / 20
        self.lo, self.hi = max(self.start, 0)+900, min(self.stop, self.last)-600
        self.quiet = self.pool(False)
        self.superset = self.pool(True)

    def pool(self, upper):
        slop = .5+PAD if upper else 0.
        samples = np.arange(len(self.depth))
        ok = (samples >= self.lo-slop) & (samples <= self.hi+slop)
        ok &= (self.depth >= 5.-(PAD if upper else 0.))
        for event in self.events:
            left = max(0, math.ceil(event.start-600+slop))
            right = min(len(ok), math.floor(event.start+600-slop)+1)
            if right > left:
                ok[left:right] = False
        return ok

    def covers(self, t, pad=0.):
        return (self.start-pad <= t < self.stop+pad and
                900-pad <= t <= self.last-600+pad)


def candidates(C, L, h, upper):
    """Integer listener times and all associated gaps compatible with offset cell h."""
    p = C.superset if upper else C.quiet
    q = L.superset if upper else L.quiet
    gaps, times = [], []
    for step in (h-1, h, h+1) if upper else (h,):
        a, b = max(0, -step), min(len(p)-step, len(q))
        if a >= b:
            continue
        ii = a + np.flatnonzero(q[a:b] & p[a+step:b+step])
        delta = np.abs(L.depth[ii] - C.depth[ii+step])
        passed = delta >= 10-(PAD if upper else 0)
        times.append(ii[passed])
        gaps.append(delta[passed])
    if not times:
        return np.empty(0, int), np.empty(0)
    return np.concatenate(times), np.concatenate(gaps)


def fixed_cue(C, L, event, h, status):
    status["focal"] += 1
    if any(abs(v.start - (event.start-h)) <= 20 and copies(v, event) for v in L.events):
        status["double"] += 1
        return
    e, t = event.end, event.end-h
    if event.start-h < 0 or t > L.last:
        return
    status["mapped"] += 1
    if not (C.covers(e) and L.covers(t)):
        return
    status["wear"] += 1
    a, b = round(e), round(t)
    if min(C.depth[a], L.depth[b]) < 5:
        return
    status["deep"] += 1
    gap = abs(C.depth[a] - L.depth[b])
    if gap < 10:
        return
    status["gap"] += 1
    yield b, gap, t


def potential_cues(C, L, event, h):
    """Superset including both tie choices and ignoring duplicate/start restrictions."""
    e = event.end
    if not C.covers(e, PAD):
        return
    a0, b0 = round(e), round(e-h)
    for a in range(a0-1, a0+2):
        if abs(a-e) > .5+PAD or C.depth[a] < 5-PAD:
            continue
        for b in range(b0-1, b0+2):
            if abs(b-(e-h)) > 1+PAD or not L.covers(b, .5+PAD):
                continue
            if L.depth[b] < 5-PAD:
                continue
            gap = abs(C.depth[a] - L.depth[b])
            if gap >= 10-PAD:
                yield b, gap, b


class Matching:
    def __init__(self, C, L, h, upper):
        self.L = L
        self.pad = PAD if upper else 0.
        self.near = 399-PAD if upper else 400.
        self.t, self.g = candidates(C, L, h, upper)
        self.depth, self.speed = L.depth[self.t], L.speed[self.t]

    def match(self, b, gap, t):
        keep = (np.abs(self.depth - self.L.depth[b]) <= 20 + self.pad)
        keep &= (np.abs(self.g - gap) <= 20 + self.pad)
        idx = np.flatnonzero(keep)
        idx = idx[np.abs(self.t[idx] - t) > self.near]
        ok = np.abs(self.speed[idx] - self.L.speed[b]) <= .10 + self.pad
        return np.unique(self.t[idx[ok]]), np.unique(self.t[idx])


def nominal(C, L, counts, hist):
    h = L.on-C.on
    test = Matching(C, L, h, False)
    opportunities = np.count_nonzero(test.t % 100 == 0)
    for event in C.events:
        for record in fixed_cue(C, L, event, h, counts):
            ix, _ = test.match(*record)
            hist[int(np.count_nonzero(ix % 100 == 0))] += 1
    return opportunities


def replay(pairs):
    counts, hist, pools = Counter(), Counter(), []
    for pair in pairs:
        for C, L in (pair, pair[::-1]):
            pools.append(nominal(C, L, counts, hist))
    print("S19A + S06", len(pairs), "dates", len(pools), "directions")
    print("Focal rows needing extra interval columns", sum(t.long for p in pairs for t in p))
    print("focal double mapped worn-finite deep gap")
    print(*(counts[k] for k in ("focal", "double", "mapped", "wear", "deep", "gap")))
    print("nominal control-count histogram", sorted(hist.items()))
    print("quiet times per direction before matching", min(pools), "to", max(pools))
    assert counts == Counter(focal=194, mapped=126, wear=99, deep=59, gap=57)
    assert hist == Counter({0:52, 1:5})


def scan(C, L):
    n = len(C.events)
    # First axis is the source row. Distinct offsets of one cue never add votes.
    best = np.zeros((n, 2, len(NAMES), 2), dtype=int)
    touched = np.zeros((n, 2), dtype=bool)
    verified = 0
    for h in range(L.on - C.on - 50, L.on - C.on + 51):
        direct = [list(fixed_cue(C, L, e, h, Counter())) for e in C.events]
        cover = [list(potential_cues(C, L, e, h)) for e in C.events]
        if not any(direct) and not any(cover):
            continue
        tests = (Matching(C, L, h, False), Matching(C, L, h, True))
        for k, (point, cell) in enumerate(zip(direct, cover)):
            contained = not point
            for upper, options in enumerate((point, cell)):
                for b, gap, t in options:
                    touched[k, upper] = True
                    ix, broad = tests[upper].match(b, gap, t)
                    if upper and point and (b, gap) == point[0][:2]:
                        assert not np.setdiff1d(need, ix, assume_unique=True).size
                        assert not np.setdiff1d(extra, broad, assume_unique=True).size
                        contained = True
                        verified += 1
                    if not upper:
                        need, extra = ix, broad
                    stats = np.asarray((*support(ix, upper), len(ix), regular(broad),
                                        spacing(broad, 100-upper)))
                    last = 2 if gap >= 20-upper*PAD else 1
                    arr = best[k, upper, :, :last]
                    np.maximum(arr, stats[:, None], out=arr)
            assert contained
    assert (best[:, 0] <= best[:, 1]).all()
    return best, touched, verified


def bounds(pairs):
    groups, dates, eligible = [], [], []
    verified = 0
    for day, pair in enumerate(pairs):
        for C, L in (pair, pair[::-1]):
            best, touched, checked = scan(C, L)
            groups.append(best)
            dates.extend([day]*len(best))
            eligible.append(touched)
            verified += checked
    data = np.concatenate(groups)
    seen = np.concatenate(eligible)
    dates = np.array(dates)
    assert np.all(seen[:, 0] <= seen[:, 1])
    print("sampled cue-offset cases contained", verified)
    print("distinct cues eligible at least once", *seen.sum(axis=0))
    print("same eligible cues in the two searches", np.array_equal(seen[:, 0], seen[:, 1]))
    print("same maxima on each cue for first four schedules",
          np.array_equal(data[:, 0, :4, 0], data[:, 1, :4, 0]))
    print("ever matching at least once", *(data[:, :, 1, 0] > 0).sum(axis=0))
    print("method max controls / cues with 8 / dates / gap >=20 m cues with 8")
    print("sampled individual witnesses then continuous upper bounds")
    for j, name in enumerate(NAMES):
        print(name)
        for tag in range(2):
            if name == 'dense' and tag == 1:
                continue
            if 'without-speed' in name and tag == 0:
                continue
            x, deep = data[:, tag, j, :].T
            positive = x >= 8
            enough = (positive.sum() >= 20 and len(set(dates[positive])) >= 3 and
                      (deep >= 8).sum() >= 10)
            print("  upper" if tag else "  ticks",
                  x.max(), positive.sum(), len(set(dates[positive])), (deep >= 8).sum())
            if j < 4:
                print("    best across clocks, histogram among allowed cues",
                      sorted(Counter(map(int, x[seen[:, tag]])).items()))
            if j == 1 and tag == 1:
                print("  panel impossible" if not enough else "  joint check required")


def tracks(retag, folder):
    return [tuple(Track(retag, x) for x in group) for group in inputs(retag, folder)]


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("retag", type=Path)
    cli.add_argument("folder", type=Path)
    cli.add_argument("--replay-only", action="store_true")
    args = cli.parse_args()
    pairs = tracks(args.retag, args.folder)
    replay(pairs)
    if not args.replay_only:
        bounds(pairs)
