import hashlib
import math
import sys
from collections import Counter, defaultdict


def read(path, days):
    """S429C. Use the first listed depth at equal elapsed times."""
    with open(path, 'rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2':
            raise ValueError('check clall.txt revision')
    data, total = defaultdict(dict), 0
    with open(path, 'rb') as f:
        next(f)
        for line in f:
            _, t, name, z = line.split()
            tag = name[1:-1].decode()
            if tag[:8] in days:
                total += 1
                data[tag].setdefault(float(t), math.nan if z == b'NA' else float(z))
    print('input', total, 'unique', sum(map(len, data.values())))
    return {tag: sorted(rows.items()) for tag, rows in data.items()}


from datetime import datetime
from itertools import combinations

import numpy as np
from scipy.spatial import cKDTree

DAYS = 'pm13_061 sw02_238 sw02_239 sw02_240 sw03_165 sw03_197 sw03_206 sw03_249'.split()


def windows(ts, n):
    grid = np.lib.stride_tricks.sliding_window_view(ts, n)
    gaps = np.diff(grid)
    mask = ((gaps >= .1) & (gaps <= 2)).all(1) & (gaps.std(1) > .025)
    times = grid[mask]
    return np.flatnonzero(mask), times[:, 1:]-times[:, :1]


def matches(left, right, skip):
    li, lx = left
    ri, rx = right
    tree = cKDTree(rx)
    for omit in range(6) if skip else [None]:
        x = np.delete(lx, omit, axis=1) if skip else lx
        for i, js in enumerate(tree.query_ball_point(x, .002, p=np.inf)):
            for j in js:
                yield int(li[i]), int(ri[j])


def band(pairs, a, b):
    # Distinct candidate lags, including both ends of each interval.
    best, lag, group = 0, None, []
    rows = sorted((a[i]-b[j], i, j) for i, j in pairs)
    for k, (low, _, _) in enumerate(rows):
        by_minute = {}
        for m in range(k, len(rows)):
            dt, i, j = rows[m]
            if dt-low > 2:
                break
            by_minute.setdefault(int(a[i]//60), (i, j))
        kept = []
        for minute, pair in sorted(by_minute.items()):
            if not kept or minute > int(a[kept[-1][0]]//60)+1:
                kept.append(pair)
        if len(kept) > best:
            best, lag, group = len(kept), low, kept
    return best, None if lag is None else round(float(lag), 4), group


def run(data):
    ts = {k: np.array([t for t, _ in v]) for k, v in data.items()}
    tags = lambda day: sorted(k for k in ts if k[:8] == day)
    cache = {(k, n): windows(t, n) for k, t in ts.items() for n in (7, 8)}
    tests = [(day, a, b) for day in ['sw14_119', 'sw03_253']+DAYS
             for a, b in combinations(tags(day), 2)]
    tests += [('decoy', tags(a)[0], tags(b)[0]) for a, b in combinations(DAYS, 2)]
    for day, a, b in tests:
        exact = set(matches(cache[a, 8], cache[b, 8], False))
        extended = exact | set(matches(cache[a, 8], cache[b, 7], True))
        extended.update((j, i) for i, j in matches(cache[b, 8], cache[a, 7], True))
        base = band(exact, ts[a], ts[b])
        trial = band(extended, ts[a], ts[b])
        label = 'decoy' if day == 'decoy' else datetime.strptime(day[2:], '%y_%j').date()
        print(label, a, b, 'origins', len(exact), len(extended), 'minutes', base[0], trial[0],
              'lag', trial[1], 'zero-based sorted indices', trial[2], flush=True)


if __name__ == '__main__':
    run(read(sys.argv[1], set(DAYS+['sw03_253', 'sw14_119'])))
