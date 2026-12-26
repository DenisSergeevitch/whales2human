"""Recount from the same pinned inputs with independent filtering and matching."""
import csv
from bisect import bisect_left, insort
from pathlib import Path
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, lfilter

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from score import inputs  # shared version checks, mark lookup and guard intervals


def filt(x, fs, low):
    b, a = butter(4, [2*low/fs, 40000/fs], btype='band')
    return lfilter(b, a, x)


def clock(x, fs, stamps):
    ms_power = np.max(abs(filt(x, fs, 3000)).reshape(240, 500, -1), axis=2)**2
    floor = np.median(ms_power, axis=1, keepdims=True)
    z = np.log(np.maximum(ms_power / (2*floor + 1e-20), 1)).clip(max=3).ravel()
    shifts = sorted(range(-1000, 1001), key=lambda i: (abs(i), i))
    scores = []
    for half in (stamps[::2], stamps[1::2]):
        idx = half[:, None] + np.array(shifts)
        scores.append(np.maximum(np.maximum(z[idx-1], z[idx]), z[idx+1]).sum(0))
    even, odd = [np.argmax(v) for v in scores]
    valid = (abs(shifts[even]-shifts[odd]) <= 4
             and scores[0][odd]-np.median(scores[0]) >= len(stamps[::2])*.25
             and scores[1][even]-np.median(scores[1]) >= len(stamps[1::2])*.25)
    aligned = [t+shifts[even if i%2 else odd] for i, t in enumerate(stamps)]
    use = [valid and all(abs(t-u) > 8 for j, u in enumerate(aligned) if j != i)
           for i, t in enumerate(aligned)]
    return shifts[even], shifts[odd], valid, aligned, use


def spaced(peaks, gap):
    accepted, times = [], []
    for neg, t in sorted(peaks):
        i = bisect_left(times, t)
        if (i and t-times[i-1] < gap) or (i < len(times) and times[i]-t < gap):
            continue
        insort(times, t)
        accepted.append((neg, t))
    return accepted


def rankings(x, fs):
    quarter = fs//4000
    # Sum quarters first. Smooth consecutive half milliseconds by hand.
    power = np.square(filt(x, fs, 4000)).reshape(-1, quarter).mean(1)
    lists = []
    for o in (0, 1):
        z = power if o == 0 else power[1:-1]
        p = (z[::2]+z[1::2])/2
        e = p[1:-1]/2 + (p[:-2]+p[2:])/4
        if not o:
            edges = [p[0]/2+p[1]/4, p[-1]/2+p[-2]/4]
            floor = np.median(np.r_[e, edges]) + 1e-20
        full = np.r_[p[0]/2+p[1]/4, e, p[-1]/2+p[-2]/4]
        k = np.flatnonzero((e > full[:-2]) & (e > full[2:])) + 1
        peaks = spaced(zip(-full[k]/floor, 2*k+1+o), 120)
        lists.append([(v, t) for v, t in peaks if 2000 <= t < 478000])
    return lists + [spaced(lists[0]+lists[1], 120)]


def label(peaks, radius, refs):
    lookup = {int(4*t+d): i for i, t in refs.items() for d in range(-4*radius, 4*radius+1)}
    return [lookup.get(t) for _, t in peaks]


def bits(ids, n):
    found = set(ids)
    return ''.join(str(int(i in found)) for i in range(n))


ledger = list(csv.DictReader((here / 'ledger.csv').open()))
count = 0
for row, (source, stamps, path) in zip(ledger, inputs(Path(sys.argv[1])), strict=True):
    assert row['utc'] == source['utc']
    f = sf.info(path)
    if f.frames < f.samplerate*120:
        assert row['coverage'] == '0'
        continue
    raw, fs = sf.read(path, frames=f.samplerate*120)
    x = raw[:, 0].copy()
    del raw
    a, b, ok, times, keep = clock(x, fs, stamps)
    assert (a, b, int(ok)) == tuple(int(row[k]) for k in ('even','odd','clock')), path.name
    refs = {i: t for i, t in enumerate(times) if keep[i]}
    n = len(stamps)
    assert bits(refs, n) == row['keep']
    if not refs:
        continue
    count += len(refs)
    for method, peaks in zip(('base','shift','both'), rankings(x, fs)):
        high = [p for p in peaks if -p[0] >= 10**1.4]
        assert len(high) == int(row[method+'_count'])
        for shift, col in [(0, '_raw'), (250, '_decoy')]:
            targets = {i: t+shift for i, t in refs.items()}
            assert bits(label(high, 4, targets), n) == row[method+col]
        for rad in (4, 2):
            budget = int(row['budget'+str(rad)])
            ids = label(peaks, rad, refs)
            if method == 'base':
                assert ids[:len(high)].count(None) == budget
            selected = []
            for item in ids:
                if item is None:
                    if budget == 0:
                        break
                    budget -= 1
                else:
                    selected.append(item)
            assert not budget and bits(selected, n) == row[method+str(rad)], path.name
print('Verified clocks, exclusions and detector decisions for', count, 'eligible marks')
