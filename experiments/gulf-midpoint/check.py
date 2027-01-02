"""Recount all gaps from audio with direct Fourier sums and a rank filter."""
import csv
import hashlib
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d, rank_filter

BASIS = np.exp(-2j * np.pi / 197 * np.outer(np.arange(197), np.arange(4, 16)))
MATRIX = np.column_stack((BASIS.real, BASIS.imag))


def recount(path):
    with sf.SoundFile(path) as stream:
        assert stream.samplerate == 197368 and stream.channels == 1
        raw = stream.read(14802600, dtype='int32')
    assert len(raw) == 14802600
    block = raw[:raw.size - raw.size % 197].reshape(-1, 197) / (2**31)
    terms = block @ MATRIX
    db = 10 * np.log10(np.clip((terms * terms).sum(axis=1), 1e-24, None))
    db -= np.median(db)
    best = maximum_filter1d(db, 201)
    second = rank_filter(db, -2, size=201)
    peaks = np.where((db == best) & (db > second) & (db >= 13))[0]
    peaks = peaks[(peaks >= 100) & (peaks < len(db) - 100)]
    gaps = np.diff(peaks)
    for j in range(1, len(gaps) - 1):
        x, y, z = gaps[j - 1:j + 2]
        if not (350 <= x <= 950 and 350 <= z <= 950 and max(x/z, z/x) <= 1.2):
            continue
        ratio = y / ((x + z) / 2)
        if .9 <= ratio <= 1.1:
            label = 'ordinary'
        elif 1.8 <= ratio <= 2.2:
            label = 'double'
        else:
            continue
        points = tuple(peaks[j - 1:j + 3])
        if np.max(np.abs(block[points[0]:points[3] + 1])) >= .98:
            continue
        center = peaks[j] + y // 2
        side1, mid, side2 = [max(db[center + k - 25:center + k + 26])
                             for k in (-120, 0, 120)]
        value = mid - mean([side1, side2])
        yield (path.name, *points, label), (side1, mid, side2, value)


def check(folder):
    by_gap = {}
    for line in Path(__file__).with_name('prefix.sha256').read_text().splitlines():
        digest, filename = line.split()
        path = folder / filename
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
        by_gap.update(recount(path))
    total = len(by_gap)
    daily = defaultdict(list)
    with (folder / 'cases.csv').open() as f:
        for row in csv.DictReader(f):
            name, kind = row['file'], row['kind']
            key = (name, *(int(row[k]) for k in 'abcd'), kind)
            levels = by_gap.pop(key)
            np.testing.assert_allclose(levels, [float(row[k]) for k in
                                       ('left', 'middle', 'right', 'score')], rtol=0, atol=1e-8)
            assert (levels[-1] <= 0) == bool(int(row['miss']))
            sensor, day = name.split('_')[3:5]
            daily[sensor, day, 'all', kind].append(float(levels[-1]))
            if max(levels[:3]) < 13:
                daily[sensor, day, 'guard', kind].append(float(levels[-1]))
    assert not by_gap
    results = defaultdict(list)
    with (folder / 'dates.csv').open() as f:
        for row in csv.DictReader(f):
            s, day, view = row['sensor'], row['date'], row['view']
            a, b = [daily.pop((s, day, view, k), []) for k in ('double', 'ordinary')]
            assert (len(a), len(b)) == (int(row['double']), int(row['ordinary']))
            if a and b:
                delta = mean(a) - mean(b)
                assert abs(delta - float(row['excess'])) < 1e-8
                results[s, view].append(delta)
            else:
                assert not row['excess']
    assert not daily
    print(total, 'quartets checked')
    for group, values in results.items():
        print(*group, len(values), f'{mean(values):.5f}')


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Checks require assertions')
    check(Path(sys.argv[1]))
