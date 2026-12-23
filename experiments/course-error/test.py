"""Frozen T-1712 comparison. Run from repository root."""
from collections import Counter, defaultdict
from hashlib import sha256, file_digest
from itertools import combinations
from pathlib import Path
import sys

import numpy as np
import soundfile as sf

root = Path(sys.argv[1])
with (root / 'clall.txt').open('rb') as raw:
    if file_digest(raw, 'sha256').hexdigest() != '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2':
        raise ValueError('Unexpected clall.txt digest')
dates = {'sw18_140': 2093.46, 'sw21_215': 13570.05}
records = {d+s: {} for d in dates for s in 'ab'}
with (root / 'clall.txt').open('rb') as raw:
    next(raw)
    for line in raw:
        _, time, name, depth = line.split()
        tag = name.decode().strip('"')
        if tag in records and depth != b'NA' and time != b'NA':
            t, z = float(time), float(depth)
            if np.isfinite(t+z):
                records[tag].setdefault(t, z)


class Track:
    def __init__(self, name, offset):
        t, self.z = np.array(sorted(records[name].items())).T
        self.t = t + offset
        self.run = np.cumsum(np.diff(t, prepend=-np.inf) > 300)

    def index(self, t):
        i = self.t.searchsorted(t, side='right') - 1
        return i if i >= 0 and t-self.t[i] <= 2 else None

    def train(self, t):
        i = self.index(t)
        if i is None or i < 10:
            return
        times = self.t[i-10:i+1]
        gaps = np.diff(times)
        if gaps.min() >= .25 and gaps.max() <= 1.5:
            return times, gaps.mean(), gaps.std()/gaps.mean()

    def depth(self, t):
        i = self.index(t)
        return np.nan if i is None else self.z[i]


def copies(a, b):
    for i, x in enumerate(a[:-4]):
        for j, y in enumerate(b[:-4]):
            if abs(x-y) <= 2.5 and max(abs(np.diff(a[i:i+5])-np.diff(b[j:j+5]))) <= .002:
                return True
    return False


def decisions(a, b, counts):
    groups = defaultdict(list)
    for t in range(int(np.ceil(b.t[0]/60))*60, int(b.t[-1])+1, 60):
        x, y = a.train(t-3), b.train(t)
        if x is None or y is None:
            counts['train'] += 1
            continue
        if copies(x[0], y[0]):
            counts['copy'] += 1
            continue
        u, v = a.depth(t-23), a.depth(t-3)
        p, q, r, s = (b.depth(t-k) for k in (60, 40, 20, 0))
        if not all(z >= 100 for z in (u, v, p, q, r, s)):
            counts['depth'] += 1
            continue
        features = np.array([x[1], y[1], y[2], v, s, v-u, s-r])
        groups[int(b.run[b.index(t)])].append((t, x[2], features, x[0], abs(r-2*q+p), 2*s-r))
        counts['eligible'] += 1
    return groups


def match(rows):
    candidates = []
    for x, y in combinations(rows, 2):
        if abs(x[1]-y[1]) >= .05 and np.all(abs(x[2]-y[2]) <= [.1,.1,.05,50,50,10,10]):
            candidates.append((y[0]-x[0], x[0], x, y))
    used = set()
    for _, _, x, y in sorted(candidates):
        if not used.intersection([x[0], y[0]]):
            used.update([x[0], y[0]])
            yield (x, y) if x[1] > y[1] else (y, x)


def check_prefix(a, b, row):
    """Remove every future mark and compare the full issue record."""
    t = row[0]
    def truncate(track, cutoff):
        view = Track.__new__(Track)
        n = track.t.searchsorted(cutoff, side='right')
        view.t, view.z, view.run = track.t[:n], track.z[:n], track.run[:n]
        return view
    aa, bb = truncate(a,t-3), truncate(b,t)
    assert np.array_equal(aa.train(t-3)[0], row[3])
    assert np.array_equal(bb.train(t)[0], b.train(t)[0])
    assert [bb.depth(t-k) for k in (0,20,40,60)] == [b.depth(t-k) for k in (0,20,40,60)]
    assert [aa.depth(t-k) for k in (3,23)] == [a.depth(t-k) for k in (3,23)]


def evaluate(date, delta, shift):
    counts = Counter()
    results, trains = [], []
    for source, target in ('ab', 'ba'):
        offset = {'a': 0, 'b': dates[date]+delta}
        a = Track(date+source, offset[source]+shift)
        b = Track(date+target, offset[target])
        for run, rows in decisions(a, b, counts).items():
            for row in rows:
                check_prefix(a,b,row)
            complete = False
            for high, low in match(rows):
                trains.extend([high[3], low[3]])
                errors = [abs(b.depth(row[0]+20)-row[5]) for row in (high, low)]
                if not np.isfinite(sum(errors)):
                    counts['lost_high' if np.isnan(errors[0]) else 'lost_low'] += 1
                    continue
                complete = True
                results.append([*errors, high[4]-low[4]])
                if delta == shift == 0:
                    print(target, run, high[0], low[0], *np.round(results[-1], 4))
            counts['runs'] += int(complete)
    print(date, delta, shift, dict(counts), len(results), 'pairs')
    if results:
        h, l, pre = np.mean(results, axis=0)
        print('high low difference pre', *np.round([h,l,h-l,pre], 5))
    return trains


pins = {line.split()[1]: line.split()[0] for line in
        Path('experiments/sensor-shape.sha256').read_text().splitlines() if line.strip()}


def peaks(stem):
    f = root / 'S04' / ('sw140'+stem+'.flac')
    assert sha256(f.read_bytes()).hexdigest() == pins[f.name]
    x, rate = sf.read(f)
    assert rate == 60000 and x.ndim == 1
    d = abs(np.diff(x, prepend=x[0]))
    bins = np.pad(d, (0, -len(d)%300)).reshape(-1, 300)
    i = np.arange(len(bins))*300 + bins.argmax(axis=1)
    t = i[d[i] >= 10*np.median(d)]/rate
    print(stem, len(x)/rate, len(t), 'clip', sum(abs(x) >= .999))
    return t


def near(times, query, tol):
    return times.searchsorted(query-tol) < times.searchsorted(query+tol, side='right')


def anchors(times, train):
    starts = times
    for gap in train[1:]-train[0]:
        starts = starts[near(times, starts+gap, .002)]
        if not len(starts):
            break
    return starts


def audit(trains):
    for i, j, lag in [(15,19,1.19), (16,21,-18.28)]:
        a, b = peaks(f'a_Coda_{i}'), peaks(f'b_Coda_{j}')
        matches = [(anchors(a,t), anchors(b,t)) for t in trains]
        print('trains, found on a, b', len(matches), sum(bool(len(x)) for x,y in matches),
              sum(bool(len(y)) for x,y in matches))
        for delay in (lag, lag+1):
            print(delay, near(b,a+delay,.1).sum(), sum(near(y,x+delay,.1).any() for x,y in matches))


for date in dates:
    primary = evaluate(date, 0, 0)
    for delta, shift in [(-2,0),(2,0),(0,120)]:
        evaluate(date, delta, shift)
    if date == 'sw18_140':
        audit(primary)
