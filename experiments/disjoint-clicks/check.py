"""Independent reconstruction. Give a data directory with S19A/ and pairs.csv."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation
from hashlib import sha256
from itertools import combinations, permutations, product
from math import comb
from pathlib import Path
from statistics import median
import sys


def source(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path.name)
    with path.open(encoding='utf-8-sig', newline='') as fh:
        yield from csv.DictReader(fh)


def number(x):
    try:
        y = Decimal(x)
        if y.is_finite() and y > 0:
            return y
    except (InvalidOperation, TypeError):
        pass
    return Decimal(0)


def setup(root):
    catalogue = source(root / 'pairs.csv',
                       '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    links = [(int(r['line']), int(r['other_line'])) for r in catalogue
             if (r['table'], r['tag'], r['other_tag']) == ('S19A', 'sw090a', 'sw090b')]
    degree = Counter(i for edge in links for i in edge)
    rows = source(root / 'S19A' / 'dswp-2014-2016-retagged-maor-2025.csv',
                  '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    group, clicks, streams = {}, {}, defaultdict(list)
    for i, r in enumerate(rows, 2):
        tag = r['Tag']
        if tag not in ('sw090a', 'sw090b'):
            continue
        group[i] = tag, r['REC'], r['Bout']
        clicks[i] = []
        ms = 1000 * Decimal(r['TsTo'])
        for j in range(1, int(r['nClicks']) + 1):
            if j > 1:
                gap = number(r.get(f'ICI{j-1}'))
                if not gap:
                    break
                ms += 1000 * gap
            ipi = number(r.get(f'IPI{j}'))
            val = None
            if ipi > Decimal('2.72') and ipi != 65535:
                val = int((ipi * 120).to_integral_value(rounding=ROUND_HALF_UP))
            clicks[i].append((ms, val))
            streams[tag].append((ms, i))
    nearest = defaultdict(lambda: 11)
    for stream in streams.values():
        stream.sort()
        for k, (t, i) in enumerate(stream):
            j = k - 1
            while j >= 0 and t - stream[j][0] <= 10:
                u, h = stream[j]
                if i != h:
                    nearest[i, t] = min(nearest[i, t], t-u)
                    nearest[h, u] = min(nearest[h, u], t-u)
                j -= 1
    for a, b in ((2092, 2377), (2173, 2460)):
        matched = {}
        for i, j in links:
            if degree[i] != 1 or degree[j] != 1 or (group[i], group[j]) != (group[a], group[b]):
                continue
            x, y = clicks[i], clicks[j]
            shift = x[0][0] - y[0][0]
            pairs = [(p, q) for p, q in product(x, y) if abs(p[0] - q[0] - shift) <= 1]
            left, right = [Counter(side) for side in zip(*pairs)] if pairs else ({}, {})
            matched[i] = [(p[0], q[0], p[1], q[1], min(nearest[i, p[0]], nearest[j, q[0]]))
                          for p, q in pairs if left[p] == right[q] == 1]
        yield a, {i: j for i, j in links if i in matched}, matched, sorted(matched, key=lambda i: clicks[i][0][0])


def smaller(p, q):
    return p[0]+12 < q[0] and p[1]+12 < q[1]


def graph(values, overlaps, target):
    adj = {i: set() for i in values}
    centers = {}
    for i, row in values.items():
        sides = [[p for p in side if p is not None] for side in zip(*row)]
        if len(sides) == 2 and min(map(len, sides)) >= 3:
            centers[i] = tuple(map(median, sides))
    for i, j in combinations(values, 2):
        if (i, j) in overlaps or i in centers and j in centers and (
                smaller(centers[i], centers[j]) or smaller(centers[j], centers[i])):
            adj[i].add(j)
            adj[j].add(i)
    colors = {}
    for start in values:
        if start in colors:
            continue
        colors[start] = (start, 0)
        stack = [start]
        while stack:
            i = stack.pop()
            for j in adj[i]:
                if j not in colors:
                    colors[j] = (start, 1-colors[i][1])
                    stack.append(j)
    ok = all(colors[i] != colors[j] for i in adj for j in adj[i])
    tri = sorted((i, j, k) for i in adj for j in adj[i] if i < j for k in adj[i] & adj[j] if j < k)
    allowed = []
    if ok:
        for suffix in product('AB', repeat=3):
            word = 'A' + ''.join(suffix)
            if all(colors[i][0] != colors[j][0] or
                   (colors[i] == colors[j]) == (word[i-target] == word[j-target])
                   for i, j in combinations(range(target, target+4), 2)):
                allowed.append(word)
    return ok, tri, allowed


def accepts(subseq, other, low):
    # Given middle positions, the earliest feasible choice on each side
    # never rules out a later match. The two sides do not constrain each other.
    available = iter(other)
    for q in subseq:
        if not any(smaller(p, q) if low else smaller(q, p) for p in available):
            return False
    return True


def repeats(values, original, overlaps):
    full = [i for i in values if len(values[i]) >= 3]
    within = sum(any(smaller(x, y) and smaller(y, z)
                     for x, y, z in permutations(values[i], 3)) for i in full)
    sizes = Counter()
    best, middle, twos = Counter(), Counter(), set()
    for j, marks in values.items():
        for count in (3, 2, 1):
            for subset in combinations(marks, count):
                lower = [i for i in values if i != j and accepts(subset, values[i], True)]
                higher = [i for i in values if i != j and accepts(subset, values[i], False)]
                if count == 3:
                    twos.update(tuple(sorted((i, j))) for i in lower)
                for i, k in product(lower, higher):
                    if i == k:
                        continue
                    key = tuple(sorted((i, j, k)))
                    if count > best[key]:
                        best[key] = count
                    if j == 2184 and count > middle[key]:
                        middle[key] = count
    for p in combinations(sorted(full), 2):
        sizes[p in overlaps, p in twos] += 1
    print('  eligible series, clicks, triples, within:', len(full), sum(map(len, values.values())),
          comb(len(full), 3), within)
    passed = sorted(p for p, n in best.items() if n == 3)
    print('  pass triples total, containing 2184, middle 2184:', len(passed),
          sum(2184 in p for p in passed), sum(n == 3 for n in middle.values()))
    print('  max, max with middle 2184:', max(best.values(), default=0),
          max(middle.values(), default=0), 'pass:', passed)
    print('  eligible by max 0,1,2,3:', sorted(Counter(
        best[p] for p in combinations(sorted(full), 3)).items()))
    print('  passed/eligible pairs (overlap, other):',
          *(f'{sizes[flag,True]}/{sizes[flag,True]+sizes[flag,False]}' for flag in (True, False)))
    for key in original:
        print(' ', key, tuple(len(values[i]) for i in key), best[key], middle[key])


def bands(window, aligned):
    if not all(aligned[i] for i in window):
        return None
    lags = [[b-a for a, b, *_ in aligned[i]] for i in window]
    answers = []
    for j in (1, 2, 3):
        x = lags[0]+lags[j]
        y = [v for k in (1,2,3) if k != j for v in lags[k]]
        answers.append(max(min(x)-max(y), min(y)-max(x)))
    return answers


def run(a, partner, matched, order):
    target = list(range(a, a+4))
    print('Start', a, 'series', len(order))
    # Run 1 ms last. The graph uses the collisions from that run.
    for radius in (10, 1):
        aligned = {i:[p for p in matched[i] if p[4] > radius] for i in sorted(order)}
        controls = []
        for idx in range(len(order)-3):
            w = order[idx:idx+4]
            if any(i in target for i in w):
                continue
            if all(j-i == partner[j]-partner[i] == 1 for i, j in zip(w, w[1:])):
                controls.append(bands(w, aligned))
        usable = [w for w in controls if w is not None]
        target_bands = bands(target, aligned)
        print('Lag', radius, [str(z) for z in target_bands] if target_bands else None,
              'controls', len(usable), '/', len(controls), [sum(z > 0 for z in row) for row in zip(*usable)])
    overlaps = {(i, j) for i, j in combinations(aligned, 2) if aligned[i] and aligned[j]
                and all(max(aligned[i][0][s], aligned[j][0][s]) <
                        min(aligned[i][-1][s], aligned[j][-1][s]) for s in (0, 1))}
    raw = {i: [(p[2], p[3]) for p in row] for i, row in aligned.items()}
    feasible, original, patterns = graph(raw, overlaps, a)
    print('Initial', sum(map(len, raw.values())), 'overlaps', len(overlaps), feasible, original, patterns)
    for gate in (None, *range(25)):
        values = {i:[(p, q) for p, q in marks if p is not None and q is not None and
                     (gate is None or abs(p - q) <= gate)] for i, marks in raw.items()}
        ok, triples, patterns = graph(values, overlaps, a)
        print('Gate', gate, ok, triples, patterns)
        if gate in (None, 12, 13):
            repeats(values, original, overlaps)


if __name__ == '__main__':
    for batch in setup(Path(sys.argv[1])):
        run(*batch)
