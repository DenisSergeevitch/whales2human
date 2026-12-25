"""Path-specific predictions from four channels, without coda annotations."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import median
import csv
import re
import sys

import numpy as np
from scipy import signal, ndimage
import soundfile as sf

FS = 40000
MS = 40
LAG = 75*MS
TOL = 2*MS
LO = 60*MS
HI = 450*MS
ISSUE = 85*MS
DEV = ['2-Apr-1990', '14-OCT-90']
PINS = {name: h for h, name in (line.split() for line in
        Path(__file__).with_name('four-channel.sha256').read_text().splitlines())}


def verify(root, name):
    f = root/name
    assert sha256(f.read_bytes()).hexdigest() == PINS[name]
    return f


def inventory(root):
    groups = defaultdict(list)
    with verify(root, 'raw-source.csv').open(newline='') as f:
        for r in csv.DictReader(f):
            if ('BA2A' in r['GS'] and 'demultiplex' in r['NT'].lower()
                    and 'coda' in r['NT'].lower() and re.fullmatch('4[14][ABCD]', r['NC'])):
                groups[r['RN'][:5], r['CU']].append(r)
    seen = set()
    for rows in groups.values():
        rows.sort(key=lambda r: r['NC'][-1])
        assert ''.join(r['NC'][-1] for r in rows) == 'ABCD'
        assert len({r['OD'] for r in rows}) == 1
        names = [r['RN']+'.flac' for r in rows]
        seen.update(names)
        yield rows[0]['OD'].split()[0], names
    assert len(groups) == 39 and seen == set(PINS)-{'raw-source.csv', '90039001.flac', '90007006.flac'}


def peaks(path):
    # Process successive two-second blocks. Only the local peak test
    # uses future samples (400 ticks). Include the last partial block.
    sos = signal.butter(4, 2000, btype='high', fs=FS, output='sos')
    state = np.zeros((len(sos), 2))
    tail = np.zeros(19)
    before = np.zeros(400)
    strong, weak = [], []
    previous = None
    with sf.SoundFile(path) as src:
        assert src.channels == 1
        length = len(src)
        for start in range(0, length, 2*FS):
            data, state = signal.sosfilt(sos, src.read(2*FS), zi=state)
            samples = np.r_[tail, data]
            power = np.convolve(samples**2, np.ones(20), mode='valid')
            tail = samples[-19:]
            # Complete the preceding block once the right margin is available.
            if previous is not None:
                block, floor, left, offset = previous
                padded = np.r_[left, block, power[:400]]
                high = ndimage.maximum_filter1d(padded, 801, mode='constant')
                accept = (block == high[400:400+len(block)]) & (block > 9*floor)
                pos = np.flatnonzero(accept)
                weak.extend((pos+offset).tolist())
                strong.extend((pos[block[pos] > 36*floor]+offset).tolist())
            previous = power, (noise if start else np.inf), before, start
            noise = np.median(power)
            before = power[-400:]
        block, floor, left, offset = previous
        high = ndimage.maximum_filter1d(np.r_[left, block], 801, mode='constant')
        pos = np.flatnonzero((block == high[400:]) & (block > 9*floor))
        weak.extend((pos+offset).tolist())
        strong.extend((pos[block[pos] > 36*floor]+offset).tolist())
    return length, strong, weak


def between(times, lo, hi):
    return times[bisect_left(times, lo):bisect_right(times, hi)]


def offsets(times, trio):
    # A sequence must have the same inter-channel delays to 2 ms.
    i, j, k = trio
    for z in between(times, k-LAG, k+LAG):
        d = z-k
        lo, hi = max(-LAG, d-TOL), min(LAG, d+TOL)
        for y in between(times, j+lo, j+hi):
            for x in between(times, i+lo, i+hi):
                if abs(x-i-y+j) <= TOL:
                    yield x, y, z


def matches(t, path, channels):
    for times, lag in zip(channels[1:], path):
        if not between(times, t+max(-LAG, lag-TOL), t+min(LAG, lag+TOL)):
            return False
    return True


@dataclass
class Triple:
    t: tuple
    path: tuple
    tracks: list

    def mean(self):
        return (self.t[2]-self.t[0])/(2*MS)


def triples(channels, k):
    ref = channels[0]
    for j in between(ref, k-HI, k-LO):
        for i in between(ref, j-HI, j-LO):
            trio = i, j, k
            tracks, path = [trio], []
            for stream in channels[1:]:
                found = list(offsets(stream, trio))
                if len(found) != 1:
                    break
                tracks.append(found[0])
                path.append(median(x-y for x, y in zip(found[0], trio)))
            if len(path) != 3:
                continue
            if any(matches(t, path, channels) for t in between(ref, i+1, k-1) if t != j):
                continue
            yield Triple(trio, tuple(path), tracks)


def distinct(a, b):
    return (sum(abs(x-y) >= 8*MS for x, y in zip(a.path, b.path)) >= 2
            and all(set(x).isdisjoint(y) for x, y in zip(a.tracks, b.tracks)))


def scan(channels, weak, length, prior, catalog):
    known, scored = [], []
    counts = Counter(peaks=len(channels[0]))
    for k, options in catalog:
        if len(options) != 1:
            counts['ambiguous' if options else 'no_triple'] += 1
            continue
        b, = options
        known.append(b)
        low, high = ((b.t[0]-8*FS, b.t[0]-20*MS) if prior else
                     (b.t[0]+1, k-20*MS))
        a = next((v for v in reversed(known) if low <= v.t[2] <= high
                  and distinct(v, b)), None)
        if a is None:
            counts['no_partner'] += 1
            continue
        if k+HI+ISSUE >= length:
            counts['edge'] += 1
            continue
        stop = next((t for t in between(channels[0], k+1, k+HI)
                     if matches(t, b.path, channels)), None)
        if stop is None:
            counts['missing'] += 1
            continue
        if stop <= k+ISSUE:
            counts['short' if stop < k+LO else 'early'] += 1
            continue
        p = [between(stream, stop+max(-LAG, d-TOL), stop+min(LAG, d+TOL))
             for d, stream in zip(b.path, channels[1:])]
        if any(len(x) != 1 for x in p):
            counts['target_tie'] += 1
            continue
        if any(x[0] in y for x, y in zip(p, a.tracks[1:])):
            counts['reuse'] += 1
            continue
        counts['score'] += 1
        ahead = all(x[0] > k+ISSUE for x in p)
        missed = any(matches(t, b.path, weak) for t in between(weak[0], k+1, stop-1))
        scored.append((a, b, stop, ahead, missed))
    assert counts['peaks'] == sum(counts.values())-counts['peaks']
    return counts, scored


def compute(root, later, quiet):
    both = [defaultdict(list), defaultdict(list)]
    for day, files in inventory(root):
        if day not in DEV and not later:
            continue
        label = files[0][:8]
        if label == '90039002':
            day = 'clock'
        info = [sf.info(verify(root, f)) for f in files]
        length = info[0].frames
        assert all(i.frames == length and i.samplerate == (
            43900 if label == '90039002' and j == 0 else FS) for j, i in enumerate(info))
        _, strong, weak = zip(*(peaks(root/f) for f in files))
        if quiet:
            strong = weak
        moved = [sorted((p+d*FS) % length for p in times)
                 for d, times in zip((0, 1, 3, 7), strong)]
        single = [sorted((p+FS) % length for p in strong[0]), *strong[1:]]
        single_catalog = [(k, list(triples(single, k))) for k in single[0]]
        raw = [(k, list(triples(strong, k))) for k in strong[0]]
        fake_catalog = [(k, list(triples(moved, k))) for k in moved[0]]
        for prior, output in enumerate(both):
            real, cases = scan(strong, weak, length, prior, raw)
            fake, _ = scan(moved, moved, length, prior, fake_catalog)
            solo, _ = scan(single, single, length, prior, single_catalog)
            print('reference', prior, day, label, dict(solo))
            print('flow', prior, day, label, *map(len, strong), dict(real), dict(fake), flush=True)
            used = set()
            day_cases = output[day]
            for a, b, stop, ahead, missed in cases:
                marks = set(a.t+b.t+(stop,))
                spaced = used.isdisjoint(marks)
                if spaced:
                    used.update(marks)
                far = min(abs(x-y) for x, y in zip(a.path, b.path)) >= 8*MS
                different = max(abs(np.diff(a.t)-np.diff(b.t))) > TOL
                order = max(x[-1] for x in a.tracks) < min(x[0 if prior else -1] for x in b.tracks)
                change = [0]+[x-y for x, y in zip(a.path, b.path)]
                leave = [change[:j]+change[j+1:] for j in range(4)]
                width = min(max(v)-min(v) for v in leave)
                flags = [far, different, order, spaced, ahead, not missed,
                         width >= TOL, width >= 8*MS]
                print('case', prior, day, label, *a.t, *b.t, stop, *a.path, *b.path, *map(int, flags))
                earlier, last = np.diff(b.t)/MS
                day_cases.append((label, (a.mean(), b.mean(), last, last+(last-earlier)/2,
                                           (stop-b.t[2])/MS), flags))
    return both


def errors(rows, center):
    a, b, last, trend, y = np.array([r[1] for r in rows]).T
    pred = np.c_[b, .75*b+.25*a, last, trend, 1.25*b-.25*a, .75*b+.25*center]
    return abs(y[:, None]-np.maximum(pred, ISSUE/MS))


def results(output):
    train = sum((output[d] for d in DEV), [])
    center = median(r[1][1] for r in train) if train else 0
    rivals = [0, 2, 3]
    best = rivals[np.argmin(errors(train, center).mean(0)[rivals])] if train else 0
    print('fit', len(train), center, best)
    for day, rows in output.items():
        if not rows:
            print('empty', day)
            continue
        loss = errors(rows, center)
        gain = loss[:, 0]-loss[:, 1]
        print('date', day, len(rows), int(sum(gain > 1e-8)), int(sum(gain < -1e-8)),
              *loss.mean(0), gain.mean(), *np.sum([r[2] for r in rows], axis=0))
        for index, name in enumerate(['far', 'different', 'order', 'spaced', 'ahead', 'clear',
                                     'delete2', 'delete8']):
            use = [r[2][index] for r in rows]
            if any(use):
                print('check', day, name, sum(use), *loss[use, :2].mean(0))
    for label, days in [('dev', [k for k in DEV if output[k]]),
                        ('test', [k for k, r in output.items() if k not in DEV+['clock'] and len(r) >= 3])]:
        if not days:
            continue
        per = np.array([errors(output[k], center).mean(0) for k in days])
        diff = per[:, 0]-per[:, 1]
        tail = np.mean([np.mean(diff*s) >= diff.mean()-1e-8
                        for s in product([-1, 1], repeat=len(diff))])
        print('summary', label, len(days), sum(len(output[k]) for k in days), *per.mean(0),
              diff.mean(), tail)
        if len(days) > 1:
            print('omit', label, *((diff.sum()-diff)/(len(days)-1)))
        rng = np.random.default_rng(456)
        null = np.zeros(999)
        singletons = 0
        for day in days:
            groups = defaultdict(list)
            for rec, row, _ in output[day]:
                groups[rec].append(row)
            for vals in groups.values():
                n = len(vals)
                singletons += n == 1
                a, b, _, _, y = np.array(vals).T
                changes = [(abs(y-b.clip(85))-abs(y-(.75*b+.25*np.roll(a, i)).clip(85))).sum()
                           for i in range(n)]
                null += rng.choice(changes, len(null))/len(output[day])/len(days)
        print('rotate', label, singletons, null.mean(),
              (1+int(sum(null >= diff.mean()-1e-8)))/1000)


if __name__ == '__main__':
    for label, sample in zip(['overlap', 'prior'], compute(Path(sys.argv[1]), '--later' in sys.argv,
                                                        '--quiet' in sys.argv)):
        print('mode', label)
        results(sample)
