"""T-3397. Forecast the first further detection on each fixed history."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d

HERE = Path(__file__).resolve().parent
RULES = ('trend', 'last', 'median', 'reverse')
COUNTS = ('files', 'marks', 'quartets', 'clipped', 'irregular', 'nontrend',
          'edge', 'cases', 'missing', 'separate')
FIELDS = ('file', 'a', 'b', 'c', 'd', 'next_frame', 'separate', *RULES)


def detect(samples):
    # Same 9 dB branch as #3377. Compare raw levels across block boundaries.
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
    return marks, (np.abs(frames) >= .98).any(axis=1)


def histories(marks, clipped, counts):
    counts.update(files=1, marks=len(marks))
    through = -1
    for i, (a, b, c, d) in enumerate(zip(marks, marks[1:], marks[2:], marks[3:])):
        counts['quartets'] += 1
        x, y, z = b-a, c-b, d-c
        lo, hi = min(x, y, z), max(x, y, z)
        if clipped[a:d+51].any():
            counts['clipped'] += 1
        elif lo < 175 or hi > 500 or 4*hi > 5*lo:
            counts['irregular'] += 1
        elif not (x < y < z or x > y > z):
            counts['nontrend'] += 1
        elif d+650 > 59949:
            counts['edge'] += 1
        else:
            separate = int(a > through)
            if separate:
                through = d+650
            # One frame is 2 ms, so the half-step is exactly z-x ms.
            guesses = (2*z + (z-x), 2*z, 2*y, 2*z - (z-x))
            target = marks[i+4] if i+4 < len(marks) and marks[i+4] <= d+650 else None
            losses = [100 if target is None else min(100, abs(2*(target-d)-g))
                      for g in guesses]
            counts.update(cases=1, missing=int(target is None), separate=separate)
            yield a, b, c, d, target, separate, *losses


def report(recorder, rows):
    for label, group in [('all', rows), ('separate', [r for r in rows if r[6]]),
                         ('shorter', [r for r in rows if r[2]-r[1] > r[4]-r[3]]),
                         ('longer', [r for r in rows if r[2]-r[1] < r[4]-r[3]])]:
        weeks = defaultdict(list)
        for row in group:
            weeks[date.fromisoformat(row[0][10:18]).isocalendar()[:2]].append(row[7:])
        print(recorder, label, len(group), 'cases', len(weeks), 'weeks')
        if not weeks:
            continue
        means = np.array([np.mean(weeks[k], axis=0) for k in sorted(weeks)])
        gain = means[:, 1] - means[:, 0]
        print('trend last median reverse (ms)', means.mean(axis=0).round(5),
              'gain', round(gain.mean(), 5))
        if label == 'all':
            draws = np.random.default_rng(370).choice(gain, size=(10000, len(gain)))
            print('95%', np.quantile(draws.mean(axis=1), [.025, .975]))
            if len(gain) > 1:
                omit = (gain.sum()-gain)/(len(gain)-1)
                print('omit one', omit.min(), omit.max())
            print('hits', (np.array([r[7:] for r in group]) <= 20).sum(axis=0))


def run(root):
    if root.is_relative_to(HERE.parents[1]):
        sys.exit('Use a directory outside the checkout')
    days = defaultdict(Counter)
    cases = defaultdict(list)
    seen = set()
    with (HERE / 'inputs.csv').open() as f:
        names = [row['file'] for row in csv.DictReader(f)]
    pins = (HERE / 'prefixes.sha256').read_text().splitlines()
    if len(names) != len(set(names)) or len(names) != 1560:
        raise ValueError('Unexpected input list')
    for name, pin in zip(names, pins, strict=True):
        path = root / name
        if hashlib.sha256(path.read_bytes()).hexdigest() + '  ' + name != pin:
            raise ValueError(name)
        samples, rate = sf.read(path, frames=960000)
        digest = hashlib.sha256(samples.tobytes()).digest()
        if samples.shape != (960000,) or rate != 8000 or digest in seen:
            raise ValueError(name)
        seen.add(digest)
        recorder, day = name[:7], name[10:18]
        counts = days[recorder, day]
        for row in histories(*detect(samples), counts):
            cases[recorder].append((name, *row))
            for rule, loss in zip(RULES, row[6:]):
                counts[rule] += loss
                counts[rule+'_hit'] += int(loss <= 20)
    with (root / 'cases.csv').open('w') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(FIELDS)
        for recorder, rows in cases.items():
            w.writerows(rows)
            print(sum((c for (r, _), c in days.items() if r == recorder), Counter()))
            report(recorder, rows)
    with (root / 'dates.csv').open('w') as f:
        w = csv.writer(f, lineterminator='\n')
        keys = (*COUNTS, *RULES, *(r+'_hit' for r in RULES))
        w.writerow(('recorder', 'date', *keys))
        for (recorder, day), counts in sorted(days.items()):
            w.writerow((recorder, day, *(counts[k] for k in keys)))


if __name__ == '__main__':
    run(Path(sys.argv[1]).resolve())
