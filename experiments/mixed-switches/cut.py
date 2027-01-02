"""End the affected record or exclude only its disputed role. Aggregate results only."""
import csv
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bounds
import independent as direct
from endpoint_check import schedule


def groups(source, register, both):
    assert sha256(source.read_bytes()).hexdigest() == bounds.DIGEST
    assert sha256(register.read_bytes().replace(b'\r\n', b'\n')).hexdigest() == (
        '16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21')
    by_tag = defaultdict(list)
    with source.open(encoding='utf-8-sig', newline='') as stream:
        for r in csv.DictReader(stream):
            role = Q(r['Focal']) if r['Focal'] else None
            by_tag[r['Tag']].append((Q(r['TsTo']), r['REC'], role))
    (target,) = [t for t, rows in by_tag.items() if sum(x == 1 for _, _, x in rows) == 50
                 and Counter(x for v, _, x in rows if v >= 30625) == {0: 34, 1: 25}]
    days = {}
    with register.open(encoding='utf-8-sig', newline='') as stream:
        for row in csv.DictReader(stream):
            tags = [s[5:] for s in row['views'].split() if s.startswith('S19A:')]
            if tags:
                (key,) = [k for k in by_tag if k.endswith(tags[0])]
                assert row['date'] not in days
                days[row['date']] = key
    assert len(days) == 14
    counts, selected = {}, []
    for key in days.values():
        trace = by_tag[key]
        freq = Counter(t for t, _, _ in trace)
        blocks = []
        last = None
        for t, rec, x in sorted(trace, key=lambda a: a[0]):
            invalid = freq[t] != 1 or x not in (0, 1)
            omit = key == target and t >= 30625 and (both or x == 1)
            if invalid or omit:
                last = None
                continue
            if last is None or t-last[0] > 10 or rec != last[1]:
                blocks.append([])
            blocks[-1].append(int(x))
            last = t, rec
        counts[key] = sum(map(len, blocks))
        selected.append([tuple(b) for b in blocks])
    panel = sum(selected, [])
    assert (sum(map(len, panel)), len(panel)) == ((2829, 216) if both else (2863, 228))
    largest = max(selected, key=lambda d: sum(map(len, d)))
    assert max(counts.values()) == sum(map(len, largest)) == 1266
    return panel, sum((d for d in selected if d is not largest), [])


def frontier(words):
    n, b = sum(map(len, words)), len(words)
    # Opposite directions of rounding. Check the full sign grid and the
    # widths of the resulting intervals before reporting any crossings.
    e, m = 104, 225
    lower = bounds.solve(words, e, m)
    upper = -direct.fold([direct.options(w, e, m) for w in words], e, m)
    assert direct.SCALE == 1000*bounds.SCALE
    delta = upper-1000*lower
    assert delta.min() >= 0 and delta.max() < 1001*b
    assert np.all((lower > 0) | (upper <= 0))
    line = [direct.boundary(-row, b) for row in upper]
    end = line.index(0)
    interior = [x for x in range(1, end) if line[x]*end+x*line[0] < end*line[0]]
    print('Rows, blocks, slots', n, b, n+b)
    print('Pure E, M', end, line[0], '| strictly below line', len(interior), 'of', end-1)
    original = (28, 144) if n > 2000 else (16, 81)
    cases = {(0, 0), (n//100, n//20), original, (original[0], n//20)}
    for x in sorted({i for i, _ in cases}):
        k = line[x]
        print('  E, first destructive M', x, k)
        cases.update([(x, k-1), (x, k)])
    for i, j in sorted(cases):
        value = Decimal(int(upper[i, j]))/direct.SCALE
        print('  E M and minimum', i, j, f'{value:+.8f}')
    return end


def capped(words, end):
    n, b = sum(map(len, words)), len(words)
    tiles = [schedule(w, end, len(w)+1) for w in words]
    m = direct.boundary(direct.fold(tiles, 0, n+b)[0], b)
    grid = direct.fold(tiles, end, m)
    first = [direct.boundary(row, b) for row in grid]
    pairs = list(enumerate(first))
    assert first[0] == m and first[-1] == 0
    assert all(x > y for x, y in zip(first, first[1:]))
    print('At most one per original slot | E=0 and E=28 thresholds', m, first[28])
    for d, old in [(4, (32, 13)), (2, (31, 20))]:
        cost, x, y = direct.solve(pairs, n, b, d, 1)
        for u in range(1001):
            v = min(1000, (cost-int(u >= x)-n*u)//(n+b))
            if v >= 0:
                assert not direct.check(pairs, u, v, d, 1)
        for label, (a, c) in [('old', old), ('best', (x, y))]:
            risk, i, j = max((direct.score(a, c, e, k, d, 1), e, k) for e, k in pairs)
            print('  q=1/'+str(d), label, 'x y per 1000', a, c,
                  '| expected', (n*a+(n+b)*c)/1000, '| worst', f'{float(risk):.10f}',
                  '| E M', i, j, '| within .05', 20*risk <= 1)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    source, register = map(Path, sys.argv[1:])
    for both in (False, True):
        print('Both late roles excluded', both)
        full, reduced = groups(source, register, both)
        end = frontier(full)
        frontier(reduced)
    capped(full, end)
