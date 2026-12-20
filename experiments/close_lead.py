"""T02 #87. Does a short lead predict extra spacing on a different path?"""
import argparse
import csv
import hashlib
import random
from bisect import bisect_left, bisect_right
from collections import Counter
from itertools import pairwise
from pathlib import Path
from statistics import median, fmean
from typing import NamedTuple

import numpy as np
from scipy import ndimage, signal
import soundfile as sf

RATE = 100000
MS = RATE//1000
TOL = 4*MS
START = 1514030  # reference offset in the excerpt starting at elapsed second 1310
WAV = '2023-12-19--22-10-13--fully_annotated_clip.wav'
TASKS = ['annotated_no_orca_clicks.csv', 'annotated_with_orca_clicks.csv']
FILTER = signal.butter(4, (4000, 20000), 'bandpass', fs=RATE, output='sos')
# Maximal pair delays in milliseconds, BC, BD, CD, BA. Zero means missing.
LIMITS = [(202, 133, 148, 110), (221, 166, 122, 151), (0, 0, 177, 0),
          (200, 174, 198, 153), (239, 0, 0, 168), (208, 130, 167, 160),
          (387, 268, 283, 305), (162, 142, 141, 146), (377, 318, 344, 0),
          (485, 402, 432, 409)]


def verify(file, hashes):
    with file.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != hashes[file.name]:
            raise ValueError(f'Check version of {file.name}')


def alignment(root, signals):
    with sf.SoundFile(root/WAV) as f:
        print('clip', f.samplerate, f.channels, len(f))
        assert f.samplerate == RATE and f.channels == 4
        for sec in (0, 45, 90, 135, 180, 225, 269):
            f.seek(sec*RATE)
            clip = f.read(RATE)
            start = START + sec*RATE
            for key, x in signals.items():
                y = signal.sosfilt(FILTER, clip[:, 'ABCD'.index(key)])
                z = signal.sosfilt(FILTER, x[start-RATE:start+2*RATE])
                corr = signal.correlate(z, y, 'valid')
                k = np.argmax(abs(corr))
                rho = corr[k]/np.linalg.norm(z[k:k+RATE])/np.linalg.norm(y)
                print('align', sec, key, 'shift ticks', k-RATE, 'correlation', round(rho, 5))
        return len(f)


def detect(x):
    # Cache RMS in blocks. Filter state is causal and 25 samples on each
    # side suffice to reproduce the centered 50-sample window.
    state = np.zeros((len(FILTER), 2))
    y = np.empty(len(x))
    block = 20*RATE
    for i in range(0, len(x), block):
        y[i:i+block], state = signal.sosfilt(FILTER, x[i:i+block], zi=state)
    rms = np.empty_like(y)
    for i in range(0, len(x), block):
        start, stop = max(i-25, 0), min(i+block, len(x))
        power = ndimage.uniform_filter1d(y[start:stop+25]**2, 50)
        rms[i:stop] = np.sqrt(np.maximum(power[i-start:stop-start], 0))
    del y
    bg = np.array([np.median(r) for r in rms.reshape(-1, RATE)])
    hits = []
    for i in range(0, len(x), block):
        start, stop = max(i-1000, 0), min(i+block, len(x))
        maxima = ndimage.maximum_filter1d(rms[start:stop+1000], 2001)
        loc = i + np.flatnonzero(rms[i:stop] == maxima[i-start:stop-start])
        loc = loc[(loc >= RATE+MS) & (loc < len(x)-1000)]
        noise = bg[(loc-MS)//RATE-1]
        hits.extend(loc[(rms[loc] >= 3*noise) & (noise > 0)])
    loc = np.array(hits, dtype=int)
    del rms
    cut = x[loc[:, None] + np.arange(-160, 352)].astype(float)
    powers = np.abs(np.fft.rfft(cut))**2
    low, mid, high, top = [powers[:, a:b].sum(axis=1)
                           for a, b in [(5, 20), (20, 50), (50, 100), (100, 200)]]
    good = ((mid > 10**.2*high) & (mid+high > 10*top) & (low < 10**.3*mid))
    return loc[good].tolist(), loc.tolist()


def window(times, t, radius):
    return times[bisect_left(times, t-radius):bisect_right(times, t+radius)]


def human(root, times):
    marked = set()
    for task in TASKS:
        boxes = []
        with (root/task).open() as f:
            for r in csv.DictReader(f):
                if r['species'] == 'sperm whale':
                    boxes.append([START+round(float(r[k])*RATE) for k in ('onset', 'offset')])
        hits = [times[bisect_left(times, l-2*MS):bisect_right(times, h+2*MS)]
                for l, h in boxes]
        inside = {t for seq in hits for t in seq}
        print(task, 'boxes matched multiple peaks shared', len(boxes), sum(map(bool, hits)),
              sum(len(h)>1 for h in hits), len(inside), len(inside & marked))
        if task == TASKS[0]:
            marked = inside
    return sorted(marked)


class Pulse(NamedTuple):
    t: int
    x: int
    y: int

    def times(self):
        return self.t, self.t+self.x, self.t+self.y


def triples(channels, bounds):
    ref, c, d = channels
    bc, bd, cd, _ = bounds
    return {t: [Pulse(t, u-t, v-t) for u in window(c, t, bc)
                for v in window(d, t, bd) if abs(u-v) <= cd] for t in ref}


def first(table, times, pulse, past):
    """Stop at the first other mark supported by these delays. No pace test."""
    t = pulse.t
    if past:
        candidates = reversed(times[bisect_left(times, t-1400*MS):bisect_left(times, t)])
    else:
        candidates = times[bisect_right(times, t):bisect_right(times, t+1800*MS)]
    for s in candidates:
        same = [p for p in table[s] if abs(p.x-pulse.x) <= TOL and abs(p.y-pulse.y) <= TOL
                and (not past or max(p.x, p.y) <= 280*MS)]
        if same:
            return same
    return []


def histories(table, size, counts):
    times, paths = list(table), {}
    for t, options in table.items():
        valid = []
        for p in options:
            if max(p.x, p.y) > 280*MS:
                continue
            seq = [p]
            while len(seq) < size:
                prior = first(table, times, seq[0], True)
                if len(prior) != 1:
                    break
                seq.insert(0, prior[0])
            if len(seq) == size:
                gaps = [b.t-a.t for a, b in pairwise(seq)]
                m = median(gaps)
                if (min(gaps) >= 400*MS and max(gaps) <= 1300*MS
                        and max(abs(g-m) for g in gaps)*20 <= 3*m):
                    valid.append(seq)
        if len(valid) == 1:
            paths[t] = valid[0]
        if len(valid) > 1:
            counts[f'ambiguous{size}'] += 1
    return paths


def distinct(a, b):
    for p in a:
        for q in b:
            if max(abs(p.x-q.x), abs(p.y-q.y)) < 12*MS:
                return False
            if any(u == v for u, v in zip(p.times(), q.times())):
                return False
    offsets = sorted(p.t-q.t for p in a for q in b)
    return all(v-u > 8*MS for u, v in zip(offsets, offsets[2:]))


def fourth(seq, sensor, bound):
    options = []
    for mark in window(sensor, seq[-1].t, bound):
        shift = mark-seq[-1].t
        if all(len(window(sensor, p.t+shift, TOL)) == 1 for p in seq):
            options.append(shift)
    return options[0] if len(options) == 1 else None


class Row(NamedTuple):
    t: int
    lead: int
    error: int
    order: bool
    hidden: bool
    fourth: str
    losses: tuple


def issue(ch, broad, bounds, stop, details=False):
    table = triples(ch[:3], bounds)
    counts, rows = Counter(), []
    a_paths = histories(table, 3, counts)
    b_paths = histories(table, 4, counts)
    a_times = list(a_paths)
    for t, b in b_paths.items():
        if t > stop-2500*MS:
            counts["edge"] += 1
            continue
        recent = a_times[bisect_left(a_times, t-500*MS):bisect_right(a_times, t-10*MS)]
        a = next((a_paths[s] for s in reversed(recent) if distinct(a_paths[s], b)), None)
        if not a:
            counts['no partner'] += 1
            continue
        lead = t-a[-1].t
        previous = b[-2].t-a[-2].t
        gaps = [q.t-p.t for p, q in pairwise(b)]
        base = median(gaps)
        update = 10*MS if lead <= 150*MS else 0
        forecasts = [base, base+update, base-update, gaps[-1], (base+gaps[-1])/2,
                     base+10*MS, base+10*MS*(10*MS <= previous <= 150*MS)]
        # Outcomes start here. Include the censored tail in the return search.
        follow = first(table, ch[0], b[-1], False)
        gap = follow[0].t-t if follow else 0
        if not follow:
            status = 'missing'
        elif len(follow) > 1:
            status = 'ambiguous'
        elif gap <= 300*MS:
            status = 'early'
        elif 5*abs(gap-2*base) <= base:
            status = 'double'
        else:
            status = 'scored'
        leads = [v-u for u, v in zip(a[-1].times(), b[-1].times())]
        counts[status] += 1
        if details:
            print('trial', [p.t for p in a], [p.t for p in b], leads, base, gap, status)
        if status != 'scored':
            continue
        hidden = False
        for r in broad[0][bisect_right(broad[0], t+300*MS):bisect_left(broad[0], t+gap)]:
            if window(broad[1], r+b[-1].x, TOL) and window(broad[2], r+b[-1].y, TOL):
                hidden = True
                break
        da, db = (fourth(s, ch[3], bounds[3]) for s in (a, b+follow))
        flag = 'unknown' if None in (da, db) else ('same' if lead+db-da > 0 else 'reversed')
        rows.append(Row(t, lead, gap-base, min(leads)>0, hidden, flag,
                        tuple(abs(gap-f)/MS for f in forecasts)))
    counts.update({'ref': len(table), 'A': len(a_paths), 'B': len(b_paths)})
    return rows, dict(counts)


def saving(rows):
    return fmean(r.losses[0]-r.losses[1] for r in rows)


def describe(groups):
    nonempty = [g for g in groups if g]
    if not nonempty:
        print('no scores')
        return
    estimates = [saving(g) for g in nonempty]
    print('dates rows', len(nonempty), sum(map(len, nonempty)), 'MAE',
          [round(fmean(fmean(r.losses[i] for r in g) for g in nonempty), 5)
           for i in range(7)], 'saving', round(fmean(estimates), 5))
    for label, select in [('short', lambda r: r.lead <= 150*MS),
                          ('long', lambda r: r.lead > 150*MS),
                          ('same order', lambda r: r.order),
                          ('no competitor', lambda r: not r.hidden)]:
        kept = [[r for r in g if select(r)] for g in nonempty]
        kept = [g for g in kept if g]
        if kept:
            print(label, list(map(len, kept)), 'signed gap change ms',
                  round(fmean(fmean(r.error/MS for r in g) for g in kept), 5),
                  'saving', round(fmean(map(saving, kept)), 5))
    print('fourth all / close', *[dict(Counter(r.fourth for g in nonempty for r in g
                                           if r.lead <= limit*MS)) for limit in (500, 150)])
    if len(nonempty) > 1:
        print('leave one date out', [round(fmean(estimates[:i]+estimates[i+1:]), 5)
                                     for i in range(len(estimates))])
    rng = random.Random(87)
    tail = 0
    for _ in range(999):
        sample = []
        for g in nonempty:
            k = rng.randrange(len(g))
            sample.append(fmean((abs(r.error)-abs(r.error-10*MS*(a.lead <= 150*MS)))/MS
                                for r, a in zip(g, g[k:]+g[:k])))
        tail += fmean(sample) >= fmean(estimates)-1e-10
    print('shift upper tail', (1+tail)/1000)


def run(root, idx, hashes, details):
    bounds = [MS*k for k in LIMITS[idx]]
    if not all(bounds[:3]):
        print(idx, 'missing a primary channel')
        return []
    x = {}
    for key in ('BCDA' if bounds[3] else 'BCD'):
        path = root/f'{idx}{key}.npy'
        data = np.load(path, allow_pickle=False, mmap_mode='r')
        if hashlib.sha256(data).hexdigest() != hashes[path.name]:
            raise ValueError(f'Check samples for {path.name}')
        x[key] = data
    if idx == 0:
        for name in [WAV, *TASKS]:
            verify(root/name, hashes)
        n = alignment(root, x)
        windows = [('manual', START, START+n), ('auto', START, START+n),
                   ('later', 290*RATE, 590*RATE)]
    else:
        windows = [('transfer', 0, 180*RATE)]
    good, broad = zip(*(detect(y) for y in x.values()))
    for name, lo, hi in windows:
        ch = [v[bisect_left(v, lo):bisect_left(v, hi)] for v in good]
        if len(ch) == 3:
            ch.append([])
        if name == 'manual':
            ch[0] = human(root, ch[0])
        print(idx, name, 'peaks BCDA', list(map(len, ch)))
        rows, counts = issue(ch, broad, bounds, hi, details)
        print(idx, name, counts)
        describe([rows])
        ch[1] = [t+RATE for t in ch[1] if t+RATE < hi]
        decoy, count = issue(ch, broad, bounds, hi)
        print(idx, 'C +1 second', count, 'saving', saving(decoy) if decoy else None)
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--details', action='store_true')
    parser.add_argument('--transfer', action='store_true')
    opts = parser.parse_args()
    file = Path(__file__).with_name('close-lead.sha256')
    hashes = {k: v for v, k in (s.split() for s in file.read_text().splitlines())}
    if not opts.transfer:
        run(opts.folder, 0, hashes, opts.details)
    else:
        for ids in (range(1, 7), range(7, 10)):
            groups = [run(opts.folder, idx, hashes, opts.details) for idx in ids]
            print('pooled', ids)
            describe(groups)
