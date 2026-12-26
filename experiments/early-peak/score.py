"""T-3582. Reconstruct all forecasts from verified S2184E audio prefixes."""

import csv
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d

HERE = Path(__file__).resolve().parent
RULES = ('old', 'repeat', 'restart', 'minus', 'plus')
FIELDS = (
    'files',
    'marks',
    'quartets',
    'clip',
    'irregular',
    'phase',
    'short',
    'edge',
    'cases',
    'absent',
    *RULES,
)
SUBSETS = ('first', 'second', 'disjoint')


def detect(samples):
    # Detector from #3377 / #3397. Frame indices start at zero.
    frames = samples.reshape(-1, 16)
    power = (abs(np.fft.rfft(frames, axis=1)[:, 4:8]) ** 2).sum(axis=1)
    db = 10 * np.log10(np.maximum(power, 1e-24))
    blocks = db.reshape(-1, 500)
    noise = np.median(np.hstack((blocks[:-2], blocks[1:-1])), axis=1)
    loud = db[1000:] - noise.repeat(500) >= 9
    top = maximum_filter1d(db[1000:], 101)
    candidates = np.flatnonzero(loud & (db[1000:] == top)) + 1000
    marks = [
        int(i)
        for i in candidates
        if 1050 <= i <= 59949 and np.count_nonzero(db[i - 50 : i + 51] == db[i]) == 1
    ]
    return marks, (np.abs(frames) >= 0.98).any(axis=1)


def forecasts(marks, clipped, counts):
    counts.update(files=1, marks=len(marks))
    last_end = -1
    for i, (a, b, c, d) in enumerate(zip(marks, marks[1:], marks[2:], marks[3:])):
        counts['quartets'] += 1
        x, y, h = b - a, c - b, d - c
        p = (x + y) // 2
        if clipped[a : d + 51].any():
            counts['clip'] += 1
        elif min(x, y) < 175 or max(x, y) > 500 or 5 * max(x, y) > 6 * min(x, y):
            counts['irregular'] += 1
        elif not p <= 4 * h <= 3 * p or abs(p - 2 * h) <= 30:
            counts['phase'] += 1
        elif h < 66 or p - h < 106:
            counts['short'] += 1
        elif d + p + 15 > 59949:
            counts['edge'] += 1
        else:
            end = d + p + 15
            disjoint = int(a > last_end)
            if disjoint:
                last_end = end
            guesses = (p - h, h, p, p - h - 40, p - h + 40)
            assert min(guesses) - 15 > 50 and max(guesses) + d + 15 <= end
            wait = marks[i + 4] - d if i + 4 < len(marks) and marks[i + 4] <= end else None
            hits = [int(wait is not None and abs(wait - g) <= 15) for g in guesses]
            counts.update(cases=1, absent=int(wait is None))
            counts.update(dict(zip(RULES, hits)))
            for sub in ('first' if 2 * h < p else 'second', 'disjoint' if disjoint else ''):
                if sub:
                    counts.update({sub: 1, sub + '_old': hits[0], sub + '_repeat': hits[1]})
            yield a, b, c, d, wait, disjoint, *hits


def run(folder):
    if folder.is_relative_to(HERE.parents[1]):
        sys.exit('Supply a directory outside the checkout')
    with (HERE / 'inputs.csv').open() as f:
        names = [r['file'] for r in csv.DictReader(f)]
    pins = [line.split() for line in (HERE / 'prefixes.sha256').read_text().splitlines()]
    assert [name for _, name in pins] == names and len(set(names)) == 1488
    dates = defaultdict(Counter)
    seen = set()
    with (folder / 'cases.csv').open('w') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(('file', 'a', 'b', 'c', 'd', 'wait', 'disjoint', *RULES))
        for digest, name in pins:
            path = folder / name
            assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, name
            samples, rate = sf.read(path, frames=960000)
            assert rate == 8000 and samples.shape == (960000,), name
            pcm = hashlib.sha256(samples.tobytes()).digest()
            assert pcm not in seen, name
            seen.add(pcm)
            counts = dates[name[4:7], name[10:18]]
            for case in forecasts(*detect(samples), counts):
                out.writerow((name, *case))
    with (folder / 'dates.csv').open('w') as f:
        fields = [*FIELDS, *(s + k for s in SUBSETS for k in ('', '_old', '_repeat'))]
        out = csv.writer(f, lineterminator='\n')
        out.writerow(['recorder', 'date', *fields])
        for key, counts in sorted(dates.items()):
            assert counts['quartets'] == sum(counts[k] for k in FIELDS[3:9])
            out.writerow([*key, *(counts[k] for k in fields)])


if __name__ == '__main__':
    run(Path(sys.argv[1]).resolve())
