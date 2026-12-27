"""Reconstruct matched, collision-free click pairs for the two #3290 bouts."""
from collections import Counter
import csv
from decimal import Decimal as D, ROUND_HALF_UP
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from statistics import median

TAGS = ('sw090a', 'sw090b')
FIRST = ((2092, 2377), (2173, 2460))


def table(path, digest):
    assert sha256(path.read_bytes()).hexdigest() == digest
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def marks(r):
    t = D(r['TsTo'])
    for k in range(1, int(r['nClicks']) + 1):
        if k > 1:
            d = D(r.get(f'ICI{k-1}') or 0)
            if not d.is_finite() or d <= 0:
                break
            t += d
        x = D(r.get(f'IPI{k}') or 0)
        valid = x.is_finite() and x > D('2.72') and x != 65535
        yield t, int((x*120).to_integral_value(rounding=ROUND_HALF_UP)) if valid else None


def prepare(directory, radius=1):
    root = Path(directory)
    t = table(root/'S19A/dswp-2014-2016-retagged-maor-2025.csv',
              '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    p = table(root/'pairs.csv',
              '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    rows = {i: r for i, r in enumerate(t, 2) if r['Tag'] in TAGS}
    ticks = {i: list(marks(r)) for i, r in rows.items()}
    links = []
    for r in p:
        if r['table'] == 'S19A' and {r['tag'], r['other_tag']} == set(TAGS):
            pair = int(r['line']), int(r['other_line'])
            links.append(pair if r['tag'] == TAGS[0] else pair[::-1])
    freq = Counter(i for pair in links for i in pair)
    bad = set()
    for tag in TAGS:
        all_marks = sorted((t, i) for i, m in ticks.items() if rows[i]['Tag'] == tag
                           for t, _ in m)
        for k, (t, i) in enumerate(all_marks):
            j = k+1
            while j < len(all_marks) and (all_marks[j][0]-t)*1000 <= radius:
                if i != all_marks[j][1]:
                    bad.update([(t, i), all_marks[j]])
                j += 1

    def align(a, b):
        aa, bb = ticks[a], ticks[b]
        matches = [(x, y) for x, y in product(aa, bb)
                   if abs((x[0]-aa[0][0])-(y[0]-bb[0][0])) <= D('.001')]
        left, right = map(Counter, zip(*matches))
        return [(x, y) for x, y in matches if left[x] == right[y] == 1
                and (x[0], a) not in bad and (y[0], b) not in bad]

    def block(i):
        return tuple(rows[i][k] for k in ('Tag', 'REC', 'Bout'))

    for a0, b0 in FIRST:
        pairs = {a: b for a, b in sorted(links, key=lambda p: ticks[p[0]][0][0])
                 if freq[a] == freq[b] == 1 and block(a) == block(a0) and block(b) == block(b0)}
        assert all(pairs[a0+k] == b0+k for k in range(4))
        yield a0, pairs, {a: align(a, b) for a, b in pairs.items()}


def overlaps(seq):
    def overlap(x, y):
        return x and y and all(max(x[0][k][0], y[0][k][0]) < min(x[-1][k][0], y[-1][k][0])
                               for k in range(2))
    return {tuple(sorted((i, j))) for i, j in combinations(seq, 2) if overlap(seq[i], seq[j])}


def spacings(seq, limit):
    def keep(a, b):
        if limit == 'parent':
            return True
        return None not in (a, b) and (limit == 'all' or abs(a-b) <= limit)
    return {i: [(a, b) for (_, a), (_, b) in g if keep(a, b)] for i, g in seq.items()}


def higher(x, y):
    return y[0]-x[0] > 12 and y[1]-x[1] > 12


def graph(levels, overlap):
    centers = {}
    for i, g in levels.items():
        cols = [[z[k] for z in g if z[k] is not None] for k in (0, 1)]
        if min(map(len, cols)) >= 3:
            centers[i] = tuple(map(median, cols))
    edge = overlap.copy()
    for i, j in combinations(sorted(centers), 2):
        a, b = centers[i], centers[j]
        if higher(a, b) or higher(b, a):
            edge.add((i, j))
    return centers, edge


def possible(seq, edges, fixed=()):
    nbr = {i: set() for i in seq}
    for i, j in edges:
        nbr[i].add(j)
        nbr[j].add(i)
    color = {}
    for i, c in list(fixed) + [(i, 0) for i in seq]:
        if i in color:
            continue
        todo = [(i, c)]
        while todo:
            j, v = todo.pop()
            if j in color:
                if color[j] != v:
                    return False
                continue
            color[j] = v
            todo.extend((k, 1-v) for k in nbr[j])
    return all(color[i] == c for i, c in fixed)


def patterns(first, seq, edges):
    ways = []
    for tail in product((0, 1), repeat=3):
        values = (0,) + tail
        if 1 in values and possible(seq, edges, list(zip(range(first, first+4), values))):
            ways.append(''.join('AB'[v] for v in values))
    return ways


def triples(keys, edges):
    return [t for t in combinations(sorted(keys), 3)
            if all(p in edges for p in combinations(t, 2))]
