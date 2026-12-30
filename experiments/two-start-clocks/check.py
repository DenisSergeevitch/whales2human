"""Independent recount and single-pair stress. No imports from score.py."""

from collections import Counter, defaultdict
from hashlib import file_digest
from itertools import product
from math import floor
from statistics import pstdev
import sys


def load(path):
    tracks = {b'"sw15_' + name.encode() + b'"': set()
              for name in ('061b', '061c', '091b', '091a')}
    with open(path, 'rb') as f:
        digest = file_digest(f, 'sha256').hexdigest()
    if digest != '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2':
        raise ValueError('wrong click table')
    with open(path, 'rb') as f:
        next(f)
        for row in f:
            if b'sw15_' in row:
                _, s, tag, _ = row.split()
                if tag in tracks:
                    tracks[tag].add(float(s))
    return [sorted(t) for t in tracks.values()]


def trains(track):
    last = -float('inf')
    for i, t in enumerate(track):
        if t-last > 300 and i+9 < len(track) and track[i+9]-t < 60:
            yield track[i:i+10]
        last = t


def candidates(times):
    for i in range(len(times)-7):
        run = times[i:i+8]
        gaps = [round(y-x, 10) for x, y in zip(run, run[1:])]
        if min(gaps) >= .2 and max(gaps) <= 3 and pstdev(gaps) > .025:
            yield i, gaps


def key(gaps):
    return [floor(g*100) for g in gaps[:2]]


def join(a, b, reverse):
    bins = defaultdict(list)
    for j, g in candidates(b):
        if reverse:
            g.reverse()
        bins[tuple(key(g))].append((j, g))
    pairs = []
    for i, g in candidates(a):
        u, v = key(g)
        for cell in product(range(u-1, u+2), range(v-1, v+2)):
            for j, h in bins.get(cell, ()):
                if max(abs(x-y) for x, y in zip(g, h)) <= .0020000001:
                    pairs.append((i, j))
    left = Counter(i for i, j in pairs)
    right = Counter(j for i, j in pairs)
    return [(i, j) for i, j in pairs if left[i] == right[j] == 1]


def recount(a, b, offset, target, on, off):
    # Independent lookup by the published rounded gap, never used to find references.
    cases = [(x, y) for x in trains(a) for y in trains(b)
             if abs(y[0]+offset-x[0]-target) < .00005]
    (x, y), = cases
    for later in (False, True):
        def cut(series, start, lo, hi):
            return [t for t in series if lo <= t <= hi
                    and (t-start if later else start-t) > 300]

        left, right = cut(a, x[0], *on), cut(b, y[0], *off)
        hits = join(left, right, False)
        fake = join(left, right, True)
        pairs = sorted({(left[i+k], right[j+k]) for i, j in hits for k in range(8)})
        print('later' if later else 'earlier', 'unique windows/reversed', len(hits), len(fake),
              'pairs/A/B', len(pairs), len({u for u,v in pairs}), len({v for u,v in pairs}))
        if not pairs:
            continue
        conflict = any(u >= r or v >= s for (u,v),(r,s) in zip(pairs,pairs[1:]))
        for k in (0, 9):
            # Put B on A's clock. Constant corrections matching each reference
            # at zero delay, then grow each interval either way to the target.
            shifts = [u-v for u,v in pairs]
            radius = [.04 + abs(y[0]-v)/20000 for u,v in pairs]
            gap = y[0]-x[k]
            lows = [gap+s-r for s,r in zip(shifts,radius)]
            highs = [gap+s+r for s,r in zip(shifts,radius)]
            for cap in (1, 2.5):
                if not conflict:
                    print(f' click {k+1} U={cap} all gap '
                          f'[{max(lows)-cap:.4f},{min(highs)+cap:.4f}]')
                if not later:
                    print(f' click {k+1} U={cap} one gap '
                          f'[{min(lows)-cap:.4f},{max(highs)+cap:.4f}] '
                          f'after travel [{min(lows)-2*cap:.4f},{max(highs)+cap:.4f}] '
                          f'constant gap [{gap+min(shifts)-cap:.4f},{gap+max(shifts)+cap:.4f}]')


if __name__ == '__main__':
    march_a, march_b, april_a, april_b = load(sys.argv[1])
    print('061b to 061c')
    recount(march_a, march_b, 3833.84, 2.2650, (0,26738), (0,21743))
    print('091b to 091a')
    recount(april_a, april_b, -2011.47, 3.0483, (5373,29500), (0,31515.23))
