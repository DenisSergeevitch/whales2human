"""Recount T-3581 from integer PCM, without importing the scorer."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
import math
from pathlib import Path
from statistics import mean

import numpy as np
import soundfile as sf
from scipy.ndimage import rank_filter

HERE = Path(__file__).resolve().parent
ANGLES = np.outer(np.arange(16), np.arange(4, 8)) * (np.pi/8)
BASIS = np.hstack((np.cos(ANGLES), np.sin(ANGLES)))


def find_marks(frames):
    # Explicit projections and second order statistic, as in #3377's recount.
    energy = np.square(frames @ BASIS).sum(axis=1)
    level = 10*np.log10(np.clip(energy, 1e-24, None))
    runner_up = rank_filter(level, -2, size=101)
    above = np.zeros(len(level), dtype=bool)
    for i in range(1000, len(level), 500):
        above[i:i+500] = level[i:i+500] >= np.median(level[i-1000:i]) + 9
    return level, (np.flatnonzero((above & (level > runner_up))[1050:-50]) + 1050).tolist()


def recount(path, totals):
    data, rate = sf.read(path, frames=960000, dtype='int32')
    assert rate == 8000 and data.shape == (960000,)
    frames = data.reshape(60000, 16) / 2**31
    level, peaks = find_marks(frames)
    totals['files'] += 1
    totals['marks'] += len(peaks)
    boundary = 0
    for j in range(3, len(peaks)):
        group = peaks[j-3:j+1]
        start, end = group[0], group[-1]
        totals['quartets'] += 1
        gaps = np.diff(group) * 2  # ms
        if np.max(np.abs(frames[start:end+51])) >= .98:
            totals['clipped'] += 1
        elif min(gaps) < 350 or max(gaps) > 1000 or max(gaps)/min(gaps) > 1.25:
            totals['irregular'] += 1
        elif not alternating(level[group]):
            totals['mixed'] += 1
        elif 60000-end < 701:
            totals['edge'] += 1
        else:
            if boundary == 0:
                assert find_marks(frames[:end+51])[1] == peaks[:j+1]
            keep = int(start >= boundary)
            if keep:
                boundary = end+651
            x = level[group]
            guesses = [x[::2].mean(), x.mean(), x[1::2].mean(), x[-1]]
            target = next((p for p in peaks if end < p <= end+650), None)
            actual = level[target] if target else np.inf
            losses = np.minimum(np.abs(np.subtract(actual, guesses)), 12)
            totals.update(cases=1, separate=keep, missing=int(target is None))
            for label, loss in zip(('alternate', 'pooled', 'opposite', 'last'), losses):
                totals[label] += loss
            yield [path.name, *group, target or '', int(x[0] > x[1]), keep], losses


def alternating(levels):
    # Both members of the lower pair must have the same parity.
    order = np.argsort(levels)
    return order[0] % 2 == order[1] % 2 and levels[order[1]] < levels[order[2]]


def check(root):
    totals = defaultdict(Counter)
    gains = defaultdict(lambda: defaultdict(list))
    checked = set()
    with (root / 'cases.csv').open() as f:
        cases = csv.reader(f)
        next(cases)
        for line in (HERE / 'prefixes.sha256').read_text().splitlines():
            digest, name = line.split()
            path = root / name
            assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
            station, day = name[:7], name[10:18]
            for fields, errors in recount(path, totals[station, day]):
                row = next(cases)
                assert list(map(str, fields)) == row[:8], fields
                np.testing.assert_allclose(errors, np.asarray(row[8:], float), rtol=0, atol=1e-8)
                checked.add(name)
                gains[station][day].append(float(errors[1]-errors[0]))
        assert next(cases, None) is None
    with (root / 'dates.csv').open() as f:
        for row in csv.DictReader(f):
            values = totals.pop((row.pop('recorder'), row.pop('date')))
            assert all(math.isclose(values[k], float(v), abs_tol=1e-8, rel_tol=0)
                       for k, v in row.items()), row
        assert not totals
    for station, days in gains.items():
        print(station, sum(map(len, days.values())), 'cases, gain',
              mean(mean(v) for v in days.values()), 'dB')
    print('All cases and dates agree. First decision cutoffs checked in', len(checked), 'files.')


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Run without -O to enable checks')
    check(Path(sys.argv[1]))
