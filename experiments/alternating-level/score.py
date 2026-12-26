"""T-3581. Score fixed level forecasts on the original ESRF sound."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d

HERE = Path(__file__).resolve().parent
RULES = ('alternate', 'pooled', 'opposite', 'last')
COUNTS = ('files', 'marks', 'quartets', 'clipped', 'irregular', 'mixed',
          'edge', 'cases', 'missing', 'separate')


def detect(samples):
    # The same high-band level and local peak rule as #3397.
    frames = samples.reshape(-1, 16)
    power = (abs(np.fft.rfft(frames, axis=1)[:, 4:8])**2).sum(axis=1)
    db = 10 * np.log10(np.maximum(power, 1e-24))
    blocks = db.reshape(-1, 500)
    background = np.median(np.hstack((blocks[:-2], blocks[1:-1])), axis=1)
    loud = db[1000:] - background.repeat(500) >= 9
    top = maximum_filter1d(db[1000:], 101)
    candidates = np.flatnonzero(loud & (db[1000:] == top)) + 1000
    marks = [int(i) for i in candidates if 1050 <= i <= 59949
             and np.count_nonzero(db[i-50:i+51] == db[i]) == 1]
    return marks, db, (np.abs(frames) >= .98).any(axis=1)


def forecasts(marks, db, clipped, counts):
    counts.update(files=1, marks=len(marks))
    through = -1
    for i, (a, b, c, d) in enumerate(zip(marks, marks[1:], marks[2:], marks[3:])):
        counts['quartets'] += 1
        gaps = b-a, c-b, d-c
        odd, even = (db[a], db[c]), (db[b], db[d])
        high = min(odd) > max(even)
        if clipped[a:d+51].any():
            counts['clipped'] += 1
        elif min(gaps) < 175 or max(gaps) > 500 or 4*max(gaps) > 5*min(gaps):
            counts['irregular'] += 1
        elif not high and max(odd) >= min(even):
            counts['mixed'] += 1
        elif d+650 > 59949:
            counts['edge'] += 1
        else:
            separate = int(a > through)
            if separate:
                through = d+650
            guesses = sum(odd)/2, sum(odd+even)/4, sum(even)/2, db[d]
            target = marks[i+4] if i+4 < len(marks) and marks[i+4] <= d+650 else None
            losses = [12 if target is None else min(12, abs(db[target]-g)) for g in guesses]
            counts.update(cases=1, missing=int(target is None), separate=separate)
            for rule, loss in zip(RULES, losses):
                counts[rule] += loss
            yield a, b, c, d, target, int(high), separate, *losses


def score(root):
    pins = (HERE / 'prefixes.sha256').read_text().splitlines()
    with (HERE / 'inputs.csv').open() as f:
        names = [r['file'] for r in csv.DictReader(f)]
    seen = set()
    days = defaultdict(Counter)
    with (root / 'cases.csv').open('w') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['file', 'a', 'b', 'c', 'd', 'target', 'high', 'separate', *RULES])
        for name, line in zip(names, pins, strict=True):
            path = root / name
            data = path.read_bytes()
            if len(data) != 2359296 or line != hashlib.sha256(data).hexdigest() + '  ' + name:
                raise ValueError(name)
            samples, rate = sf.read(path, frames=960000, dtype='float64')
            digest = hashlib.sha256(samples).digest()
            if rate != 8000 or samples.shape != (960000,) or digest in seen:
                raise ValueError(name)
            seen.add(digest)
            day = days[name[:7], name[10:18]]
            for case in forecasts(*detect(samples), day):
                writer.writerow([name, *case])
    with (root / 'dates.csv').open('w') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['recorder', 'date', *COUNTS, *RULES])
        for key, day in sorted(days.items()):
            writer.writerow([*key, *(day[k] for k in COUNTS), *(f'{day[k]:.8f}' for k in RULES)])


if __name__ == '__main__':
    score(Path(sys.argv[1]))
