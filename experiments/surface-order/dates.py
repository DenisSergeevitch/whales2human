"""Recount the pre-pressure date ceiling in #3703. Python standard library."""
import csv
import hashlib
import itertools
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path


def opportunities(path):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856':
        raise ValueError('Expected the pinned S19A retag.csv')
    tags = defaultdict(list)
    with path.open() as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            if row['Tag'] == 'sw133b':
                continue
            start = float(row['TsTo'])
            tags[row['Tag']].append((start, line, start + float(row['Duration'] or 0), row))
    for tag, rows in tags.items():
        seen = defaultdict(list)
        for start, line, end, row in sorted(rows):
            role = int(float(row['Whale']))
            if not row['Bout'] or role < 2:
                continue
            seen[row['Bout'], role].append((start, line, end, row))
        for chain in seen.values():
            for j in range(1, len(chain)):
                a, b = chain[j - 1:j + 1]
                time = math.floor(b[2]) + 2
                if a[0] < time - 60 or a[2] >= b[0]:
                    continue
                if j + 1 < len(chain) and chain[j + 1][0] < time:
                    continue
                counts = []
                for start, line, end, row in (a, b):
                    n = int(float(row['nClicks']))
                    if float(row['Focal']) or not 3 <= n <= 41:
                        break
                    if tag == 'sw061b' and line in (52, 53, 129, 130):
                        break
                    gaps = [float(row[f'ICI{i}'] or 0) for i in range(1, n)]
                    if min(gaps) < .015 or abs(sum(gaps) - (end - start)) > .010:
                        break
                    if any(i != line and s < time and s <= end + .010 and e >= start - .010
                           for s, i, e, _ in rows):
                        break
                    counts.append(n)
                if len(set(counts)) == 2:
                    yield tag, time, b[1], counts[0], counts[1]


def report(cases, allowance):
    pairs = []
    for a, b in itertools.combinations(sorted(cases), 2):
        tag, t, i, first, last = a
        other, u, j, x, y = b
        if tag != other or u - t < 271 or (first - last) * (x - y) >= 0:
            continue
        if max(abs(first - y), abs(last - x)) <= allowance:
            pairs.append((u - t, t, u, tag, i, j))
    print('tolerance', allowance, 'pairs', len(pairs),
          'by day', sorted(Counter(p[3][2:5] for p in pairs).items()))
    used = defaultdict(list)
    for _, t, u, tag, i, j in sorted(pairs):
        if all(min(abs(t - v), abs(u - v)) >= 271 for v in used[tag]):
            used[tag].extend((t, u))
    print('disjoint by original greedy rule', sum(map(len, used.values())) // 2)


if __name__ == '__main__':
    candidates = list(opportunities(Path(sys.argv[1])))
    print('candidates', len(candidates))
    for tolerance in (0, 1):
        report(candidates, tolerance)
