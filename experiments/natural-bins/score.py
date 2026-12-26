"""T-3386. Emit one row per file. Bit positions follow distinct survey marks."""
import csv
from collections import defaultdict
from datetime import datetime, timedelta
import hashlib
from pathlib import Path
import sys

import numpy as np
from scipy.signal import butter, find_peaks, sosfilt
import soundfile as sf

HERE = Path(__file__).resolve().parent
HEIGHT = 10**1.4
METHODS = ('base', 'shift', 'both')


def inputs(folder):
    for line in (HERE / 'inputs.sha256').read_text().splitlines():
        sha, name = line.split()
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != sha:
            raise ValueError(name)
    files = list(csv.DictReader((HERE / 'files.csv').open()))
    drifts = {r['drift'] for r in files}
    marks = defaultdict(set)
    with (folder / 'marks.csv').open() as f:
        for r in csv.DictReader(f):
            if r['species'] == 'Pm' and r['DriftName'] in drifts:
                marks[r['DriftName']].add(datetime.fromisoformat(r['UTC']))
    for r in files:
        t = datetime.fromisoformat(r['utc'])
        guards = [(t + timedelta(seconds=a), t + timedelta(seconds=a+56)) for a in (2, 62)]
        stamps = sorted(m for m in marks[r['drift']] if any(a <= m < b for a, b in guards))
        ms = np.array([round((m-t).total_seconds()*1000) for m in stamps])
        if len(ms) != int(r['marks']):
            raise ValueError(r['utc'])
        yield r, ms, folder / Path(r['object']).name


def band(x, fs, low):
    sos = butter(4, (low, 20000), 'bandpass', fs=fs, output='sos')
    return sosfilt(sos, x)


def align(x, fs, ms):
    e = np.square(band(x, fs, 3000)).reshape(-1, fs//1000).max(axis=1)
    med = np.median(e.reshape(-1, 500), axis=1).repeat(500)
    with np.errstate(divide='ignore'):
        z = np.log(e / (2 * med + 1e-20)).clip(0, 3)
    salience = np.maximum.reduce([z, np.roll(z, 1), np.roll(z, -1)])
    offsets = np.arange(-1000, 1001)
    values = salience[ms[:, None] + offsets]
    sums = [values[i::2].sum(axis=0) for i in (0, 1)]
    best = [min(np.flatnonzero(v == v.max()), key=lambda j: abs(j-1000)) for v in sums]
    gains = [(v[best[1-i]] - np.median(v)) / len(ms[i::2]) for i, v in enumerate(sums)]
    delta = offsets[best]
    aligned = ms + delta[1 - np.arange(len(ms)) % 2]
    ok = abs(delta[0]-delta[1]) <= 4 and min(gains) >= .25
    keep = ok & ((abs(aligned[:, None] - aligned) <= 8).sum(axis=1) == 1)
    return delta, gains, aligned, keep, ok


def candidates(y, fs):
    # Integer quarter milliseconds avoid boundary roundoff.
    width = fs // 2000
    lists = []
    for o in (0, 1):
        z = y[o * (width//2):]
        power = np.square(z[:len(z)//width*width].reshape(-1, width)).mean(axis=1)
        e = np.convolve(power, [.25, .5, .25], 'same')
        if o == 0:
            floor = np.median(e) + 1e-20
        ratio = e / floor
        k = find_peaks(ratio, distance=60)[0]
        t = 2*k + o + 1
        use = (t >= 2000) & (t < 478000)
        lists.append(sorted(zip(ratio[k[use]], t[use]), key=lambda p: (-p[0], p[1])))
    blocked = np.zeros(480000, bool)
    combined = []
    for level, t in sorted(lists[0]+lists[1], key=lambda p: (-p[0], p[1])):
        if not blocked[t]:
            combined.append((level, t))
            blocked[t-119:t+120] = True
    return lists + [combined]


def bits(values):
    return ''.join('1' if value else '0' for value in values)


def evaluate(lists, times, keep):
    out = {}
    for radius in (4, 2):
        for name, peaks in zip(METHODS, lists):
            level, t = np.array(peaks).T
            near = (abs(t[:, None] - times*4) <= radius*4) & keep
            if radius == 4:
                raw = level >= HEIGHT
                shifted = abs(t[raw, None] - (times+250)*4) <= 16
                out[name+'_raw'] = bits(near[raw].any(axis=0))
                out[name+'_decoy'] = bits(shifted.any(axis=0) & keep)
                out[name+'_count'] = int(raw.sum())
            cost = np.cumsum(~near.any(axis=1))
            if name == 'base':
                budget = int(((level >= HEIGHT) & ~near.any(axis=1)).sum())
                out[f'budget{radius}'] = budget
            if cost[-1] < budget:
                raise ValueError('Cannot match unmatched count')
            out[f'{name}{radius}'] = bits(near[cost <= budget].any(axis=0))
    return out


def run(folder):
    for r, ms, path in inputs(folder):
        with sf.SoundFile(path) as f:
            fs = f.samplerate
            if f.channels != 2 or fs % 4000:
                raise ValueError(path.name)
            if len(f) < fs*120:
                yield dict(drift=r['drift'], utc=r['utc'], fs=fs, marks=len(ms), coverage=0)
                continue
            x = f.read(fs*120)[:, 0].copy()
        delta, gains, t, keep, ok = align(x, fs, ms)
        row = dict(drift=r['drift'], utc=r['utc'], fs=fs, marks=len(ms), coverage=1,
                   even=delta[0], odd=delta[1], gain_even=f'{gains[0]:.5f}',
                   gain_odd=f'{gains[1]:.5f}', clock=int(ok), keep=bits(keep))
        if keep.any():
            row.update(evaluate(candidates(band(x, fs, 4000), fs), t, keep))
        yield row


if __name__ == '__main__':
    rows = list(run(Path(sys.argv[1])))
    writer = csv.DictWriter(sys.stdout, max(rows, key=len).keys(), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
