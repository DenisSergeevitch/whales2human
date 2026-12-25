"""Recount real-clock trials by scanning S19A directly in decimal seconds."""
import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import combinations
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat

base, log = map(Path, sys.argv[1:3])
data = defaultdict(list)
start, gaps, rec, focal, invalid = {}, {}, {}, set(), set()
with next(base.glob('dswp-2014-2016-retagged-maor-2025.csv')).open() as f:
    for i, row in enumerate(csv.DictReader(f), 2):
        tag = row['Tag'][2:]
        if tag[:3] not in ("119", "078", "090", "091"):
            continue
        start[i] = D(row['TsTo'])
        gaps[i] = [D(row['ICI'+str(k)]) for k in range(1, int(row['nClicks']))]
        rec[i] = row['REC']
        data[tag].append(i)
        if row['Whale'] == '1':
            assert row['Focal'] == '1.0'
            focal.add(i)
        if len(gaps[i]) < 2 or min(gaps[i]) <= 0 or abs(sum(gaps[i])-D(row['Duration'])) > D('1e-7'):
            invalid.add(i)


def alike(i, j):
    return len(gaps[i]) == len(gaps[j]) and max(
        (abs(a-b) for a, b in zip(gaps[i], gaps[j])), default=1) <= D('.002')


def bound(pool, cut):
    counts = Counter((age < cut, hit) for age, hit in pool)
    return (min(sum(age < cut for age, _ in pool), sum(age >= cut for age, _ in pool)),
            sum(min(counts[True, v], counts[False, 1-v]) for v in range(2)))


def audit(name, other, offset, p, q, counts, ceiling):
    bb = sorted(focal.intersection(data[name]), key=start.get)
    aa = focal.intersection(data[other])
    result = []
    for step in (5, 7, 9, 11, 13, 15, 17):
        groups = [[], []]
        pool = []
        for pos, b in enumerate(bb):
            now = start[b]+D(step)/4
            if b in invalid or start[b]+sum(gaps[b]) > now:
                continue
            if pos+1 < len(bb) and start[bb[pos+1]] <= now:
                continue
            ages = [(now+offset-start[i], i) for i in aa if start[i] <= now+offset]
            if not ages:
                continue
            age, a = min(ages)
            if a in invalid or age < D('.25') or age > D('2.25'):
                continue
            target = bb[pos+1] if pos+1 < len(bb) else None
            event = target and rec[b] == rec[target] and start[target]-start[b] <= D('4.75')
            hit = int(bool(event) and start[target]-now <= D('.5'))
            if event and target not in invalid:
                pool.append((age, hit))
                counts["cycles", b] = 1
                counts["target tick"] += hit
            m, n = int(now*10), int((now+offset)*10)
            if min(m, n) < 40 or m >= p.size or n >= q.size:
                continue
            prev = bb[pos-1] if pos else None
            last = 5
            if prev and prev not in invalid and rec[prev] == rec[b]:
                last = min(5, start[b]-start[prev])
            vector = np.array([last, sum(gaps[b]), start[b]/60, p[m]/10,
                               (p[m]-p[m-40])/2, q[n]/10, (q[n]-q[n-40])/2], float)
            if not np.isfinite(vector).all():
                continue
            counts['issued'] += 1
            if not event:
                counts['unknown'] += 1
            elif target in invalid:
                counts['disputed'] += 1
            else:
                counts['recent' if age < 1 else 'older'] += 1
                groups[int(age >= 1)].append(((b, a, target, int(age*10**9), hit), vector))
        if any(h for _, h in pool):
            print('positive stratum', name, step/4, len(pool), 'ticks, hits',
                  sum(h for _, h in pool), 'cue ages', *(str(a) for a, _ in pool))
        ceiling[:2] += bound(pool, 1)
        if pool:
            ceiling[2:] += np.max([bound(pool, age) for age, _ in pool], axis=0)
        left, right = groups
        while left and right:
            options = [(np.linalg.norm(x-y, 1), r, o, i, j)
                       for i, (r, x) in enumerate(left) for j, (o, y) in enumerate(right)
                       if abs(start[r[0]]-start[o[0]]) <= 120]
            if not options:
                break
            distance, r, o, i, j = min(options)
            left.pop(i)
            right.pop(j)
            result.append((name, step, *r, *o, round(distance, 8)))
    return result


out = log.read_text().splitlines()
sets = [('119a', '119b', '-1870.161'), ('078a', '078c', '-2466.838'),
        ('090a', '090b', '-1449.715'), ('091a', '091b', '-2000.202')]
actual = []
for x, y, clock in sets[:4 if '--all' in sys.argv else 3]:
    diffs = sorted(start[j]-start[i] for i in data[x] for j in data[y]
                   if len(gaps[i]) >= 2 and alike(i, j))
    dense = max(([d for d in diffs if s <= d <= s+3] for s in diffs), key=len)
    assert abs(median(dense)-D(clock)) <= D('.0005')
    all_rows = [i for k in data if k[:3] == x[:3] for i in data[k] if i in focal]
    clashes = set()
    for i, j in combinations(all_rows, 2):
        if any(i in data[k] and j in data[k] for k in data):
            if start[i] == start[j]:
                invalid.update((i, j))
        elif alike(i, j):
            clashes.update((i, j))
    invalid.update(clashes)
    prefix = '14_' if x == '119a' else '15_'
    p, q = (loadmat(base/('sw'+prefix+k+'prh10.mat'), variable_names=['p'])['p'].flatten()
            for k in (x, y))
    counts = Counter()
    limits = np.zeros(4, int)
    rows = audit(x, y, D(clock), p, q, counts, limits)+audit(y, x, -D(clock), q, p, counts, limits)
    actual.extend(rows)
    scores = [row[6]-row[11] for row in rows]
    day = next(line for line in out if line.startswith('date main '+prefix+x+' '))
    assert list(map(int, day.split()[3:7])) == [len(rows), *(scores.count(v) for v in [1, 0, -1])]
    for k in ('issued', 'unknown', 'disputed', 'recent', 'older'):
        assert f"'{k}': {counts[k]}" in day if counts[k] else f"'{k}':" not in day
    print(x, 'offset', median(dense), len(dense), 'conflicts', len(clashes),
          'other exclusions', len(set(all_rows) & (invalid-clashes)), 'ceilings', *limits,
          'cycles', sum(isinstance(k, tuple) for k in counts), 'hits', counts['target tick'])
expected = [(t[2][3:], *map(int, t[3:-1]), float(t[-1]))
            for t in map(str.split, out) if t[:2] == ['pair', 'main']]
assert expected == actual
print('Verified', len(actual), 'matched comparisons')
