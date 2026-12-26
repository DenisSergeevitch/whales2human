"""Adapt #3435 040a3c04. Treat the published clock as fixed. Units mm and ms."""
import csv
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import ceil, floor, lcm
from pathlib import Path

import numpy as np
from scipy.io import loadmat

FILES = {
    's19a.csv': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    'pairs.csv': '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b',
    'sw15_090aprh10.mat': '3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371',
    'sw15_090bprh10.mat': '277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8',
}
TAGS = ('sw090a', 'sw090b')
MU = F(1, 2)  # milliseconds


@dataclass
class Sample:
    first: int
    marks: list        # A/B tuples of (time in ms, CSV line, original ordinal)
    pressure: list     # (first sample index, exact depths in mm) by tag
    pool: tuple        # all marks on unique linked series in these bouts
    matched: int       # one-to-one elapsed matches before neighbour veto


def files(root):
    for name, digest in FILES.items():
        assert sha256((root / name).read_bytes()).hexdigest() == digest, name


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        yield from csv.DictReader(stream)


def samples(directory):
    root = Path(directory)
    files(root)
    depths = []
    for tag in 'ab':
        m = loadmat(root / f'sw15_090{tag}prh10.mat', variable_names=['p', 'fs'], squeeze_me=True)
        p = m['p']
        assert m['fs'] == 10 and p.ndim == 1 and np.isfinite(p).all()
        depths.append(p)

    groups, marks, times = {}, {}, defaultdict(list)
    for line, row in enumerate(rows(root / 's19a.csv'), 2):
        tag = row['Tag']
        if tag not in TAGS:
            continue
        groups[line] = tag, row['REC'], row['Bout']
        t = F(row['TsTo']) * 1000
        marks[line] = []
        for j in range(int(row['nClicks'])):
            if j:
                try:
                    gap = F(row.get(f'ICI{j}') or '0')
                except (ValueError, ZeroDivisionError):
                    break
                if gap <= 0:
                    break
                t += 1000 * gap
            marks[line].append((t, line, j))
            times[tag].append((t, line))
    for seq in times.values():
        seq.sort()

    def clear(mark):
        t, line, _ = mark
        seq = times[groups[line][0]]
        lo = bisect_left(seq, (t - 1,))
        hi = bisect_right(seq, (t + 1, float('inf')))
        return all(l == line for _, l in seq[lo:hi])

    links = []
    for r in rows(root / 'pairs.csv'):
        if r['table'] == 'S19A' and {r['tag'], r['other_tag']} == set(TAGS):
            i, j = int(r['line']), int(r['other_line'])
            links.append((i, j) if r['tag'] == TAGS[0] else (j, i))
    freq = Counter(line for link in links for line in link)
    for first, second, size, count in ((2092, 2377, 34, 156), (2173, 2460, 42, 226)):
        chosen = [(i, j) for i, j in sorted(links) if freq[i] == freq[j] == 1
                  and groups[i] == groups[first] and groups[j] == groups[second]]
        pairs = []
        matched = 0
        for i, j in chosen:
            dt = marks[j][0][0] - marks[i][0][0]
            edges = [(a, b) for a, b in product(marks[i], marks[j]) if abs(b[0] - a[0] - dt) <= 1]
            degree = Counter(mark for pair in edges for mark in pair)
            for a, b in edges:
                if degree[a] == degree[b] == 1:
                    matched += 1
                    if clear(a) and clear(b):
                        pairs.append((a, b))
        assert len(chosen) == len({a[1] for a, _ in pairs}) == size and len(pairs) == count
        pool = tuple(sum(len(marks[i]) for i in lines) for lines in zip(*chosen))
        pressure = []
        for side, seq in enumerate(zip(*pairs)):
            t = [m[0] for m in seq]
            k0 = floor((min(t) - MU) / 100) - 1
            k1 = ceil((max(t) + MU) / 100) + 1
            assert 30 < k0 < k1 < min((368510, 324230)[side], len(depths[side]))
            z = [1000 * F.from_float(float(p)) for p in depths[side][k0:k1+1]]
            pressure.append((k0, z))
        yield Sample(first, pairs, pressure, pool, matched)

C, V = 1500, 5
B = F(29786908090383526662348837183541179206057099, 20545125743756161823323224537000000000)
Q = F(205450067768625183022964074073, 205451257437561618233232245370)
CLOCK = ((F(0), F(1)), (B, Q))


def conflicts(p, tolerance, q=Q):
    """Rescale intervals to integers, using r = (C+V)/(C-V)."""
    d = lcm(tolerance.denominator,
            *(m[0].denominator for pair in p.marks for m in pair))
    points = [(int(a[0]*d)*q.denominator, int(b[0]*d)*q.numerator) for a, b in p.marks]
    wa, wb = int(2*tolerance*d)*q.denominator, int(2*tolerance*d)*q.numerator
    denominator = d*q.denominator*(C+V)*(C-V)
    low, high = (C-V)**2, (C+V)**2

    def envelope(t, w):
        return min((t-w)*low, (t-w)*high), max((t+w)*low, (t+w)*high)

    for i, (a, b) in enumerate(points):
        for j in range(i):
            u, v = points[j]
            al, ah = envelope(a-u, wa)
            bl, bh = envelope(b-v, wb)
            gap = max(al-bh, bl-ah)
            if gap > 0:
                yield F(gap, denominator), j, i


def spans(p):
    result = {}
    for a, b in p.marks:
        if a[1] not in result:
            result[a[1]] = [[a[0], a[0]], [b[0], b[0]]]
        for s, mark in zip(result[a[1]], (a, b)):
            s[0] = min(s[0], mark[0])
            s[1] = max(s[1], mark[0])
    return result


def overlaps(p):
    windows = spans(p)
    for i, j in product(windows, repeat=2):
        if i < j and all(max(x[0], y[0]) < min(x[1], y[1])
                         for x, y in zip(windows[i], windows[j])):
            yield i, j


def separation_floor(p):
    return max(max(F(0), abs(a[0]-B-Q*b[0])-MU*(1+Q))*(C-V)
               for a, b in p.marks)
