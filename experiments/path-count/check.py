"""Independent replay from both CSVs by exact decimals and parity checks."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from csv import DictReader
from decimal import Decimal as D, getcontext
from hashlib import sha256
from itertools import combinations, combinations_with_replacement, product
from pathlib import Path
import sys

getcontext().prec = 48
INF = D('Infinity')
TAGS = ('sw090a', 'sw090b')


def table(p, expected):
    assert sha256(p.read_bytes()).hexdigest() == expected
    with p.open(newline='', encoding='utf-8-sig') as stream:
        yield from DictReader(stream)


def paired(root, radius=1, minimum=1):
    raw = table(root/'S19A/dswp-2014-2016-retagged-maor-2025.csv',
                '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    views, marks, tags = {}, {}, defaultdict(list)
    for i, row in enumerate(raw, 2):
        tag = row['Tag']
        if tag not in TAGS:
            continue
        views[i] = tag, row['REC'], row['Bout']
        marks[i] = [1000*D(row['TsTo'])]
        for k in range(1, int(row['nClicks'])):
            dt = D(row.get(f'ICI{k}') or 0)
            if not dt.is_finite() or dt <= 0:
                break
            marks[i].append(marks[i][-1]+1000*dt)
        tags[tag].extend((t, i) for t in marks[i])
    for stream in tags.values():
        stream.sort()

    def alone(i, t):
        g = tags[views[i][0]]
        start, end = bisect_left(g, (t-radius,)), bisect_right(g, (t+radius, sys.maxsize))
        return all(j == i for _, j in g[start:end])

    links = []
    for z in table(root/'pairs.csv', '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b'):
        if z['table'] == 'S19A' and {z['tag'], z['other_tag']} == set(TAGS):
            i, j = int(z['line']), int(z['other_line'])
            links.append((i, j) if views[i][0] == TAGS[0] else (j, i))
    freq = Counter(i for pair in links for i in pair)
    for start, other in ((2092, 2377), (2173, 2460)):
        data = {}
        for i, j in sorted(links):
            if freq[i] != 1 or freq[j] != 1 or views[i] != views[start] or views[j] != views[other]:
                continue
            ref = marks[j][0]-marks[i][0]
            pool = [(a, b) for a, b in product(marks[i], marks[j]) if abs(b-a-ref) <= 1]
            keep = [(a, b) for a, b in pool if sum(x == a or y == b for x, y in pool) == 1
                    and alone(i, a) and alone(j, b)]
            if len(keep) >= minimum:
                data[i] = keep
        yield start, data


def delays(u, v, rate):
    for a, b in u:
        for c, d in v:
            yield (d-b)-(c-a), rate*abs((a-c)+(b-d))/2


def limits(data, rate):
    limits = {}
    for i, j in combinations_with_replacement(data, 2):
        limits[i, j] = max(D(0), max(abs(d)-z for d, z in delays(data[i], data[j], rate))/4)
    return limits


def overlaps(data):
    def shared(u, v):
        return all(max(u[0][k], v[0][k]) < min(u[-1][k], v[-1][k]) for k in (0, 1))
    return {(i, j) for i, j in combinations(data, 2) if shared(data[i], data[j])}


def binary(nodes, edges, patterns=()):
    # Add "different" constraints in order. Save the failing edge for the optimum.
    parent, flip = dict(zip(nodes, nodes)), dict.fromkeys(nodes, 0)

    def root(i):
        parity = 0
        while i != parent[i]:
            parity ^= flip[i]
            i = parent[i]
        return i, parity

    count = len(nodes)
    for i, j in edges:
        a, x = root(i)
        b, y = root(j)
        if a != b:
            parent[a], flip[a] = b, 1 ^ x ^ y
            count -= 1
        elif x == y:
            return 0, (i, j)
    if not set(patterns) <= set(nodes):
        return 2**(count-1), '-'
    forms = []
    if patterns:
        for bits in product((0, 1), repeat=len(patterns)-1):
            colors = set()
            for i, bit in zip(patterns, (0,)+bits):
                base, p = root(i)
                colors.add((base, p ^ bit))
            if len(colors) == len({a for a, _ in colors}):
                forms.append('A'+''.join('AB'[b] for b in bits))
    return 2**(count-1), ','.join(forms)


def three(nodes, edges):
    # A third color can be a maximal independent set with bipartite complement.
    # Include a fixed vertex by relabeling. Generate sets as complement cliques.
    nbr = {i: set(nodes)-{i} for i in nodes}
    for i, j in edges:
        nbr[i].remove(j)
        nbr[j].remove(i)

    def extend(group, candidates, tried):
        if not candidates:
            if tried:
                return False
            pairs = [(i, j) for i, j in edges if i not in group and j not in group]
            return not pairs or binary(set(nodes)-group, pairs)[0] > 0
        pivot = max(candidates | tried, key=lambda j: len(candidates & nbr[j]))
        for v in candidates-nbr[pivot]:
            if extend(group | {v}, candidates & nbr[v], tried & nbr[v]):
                return True
            candidates.remove(v)
            tried.add(v)
        return False

    first = min(nodes, key=lambda i: len(nbr[i]))
    return extend({first}, nbr[first].copy(), set())


def optima(nodes, w, hard):
    base = max(w[i, i] for i in nodes)
    listed = {p: (INF if p in hard else w[p]) for p in combinations(nodes, 2)}
    ordered = sorted(listed, key=listed.get, reverse=True)
    one = max(base, max(listed.values(), default=base))
    n, bad = binary(nodes, ordered)
    two = base if n else max(base, listed[bad])
    for d in sorted({base, two} | {v for v in listed.values() if base < v < two}):
        if d == INF or three(nodes, [p for p in ordered if listed[p] > d]):
            return base, one, two, d


def shifts(data, w, rate, delta, q):
    # Sweep every individual click-pair interval. Remove violations at the
    # left boundary, add them back strictly after the right boundary.
    fixed = [p for p, z in w.items() if q not in p and z > delta]
    if w[q, q] > delta or not binary(data, fixed)[0]:
        return 'empty'
    events, fails = defaultdict(list), Counter()
    for j, marks in data.items():
        if j != q:
            for d, z in delays(data[q], marks, rate):
                events[d-z-4*delta].append((j, -1))
                events[d+z+4*delta].append((j, 1))
                fails[j] += 1

    def feasible():
        return binary(data, fixed+[(q, j) for j in fails if fails[j]])[0] > 0

    left = -INF if feasible() else None
    intervals = []
    for h, changes in sorted(events.items()):
        for j, step in changes:
            fails[j] += min(step, 0)
        point = feasible()
        assert left is None or point
        if point and left is None:
            left = h
        for j, step in changes:
            fails[j] += max(step, 0)
        cell = feasible()
        assert not cell or point
        if not cell and point:
            intervals.append((left, h))
            left = None
    if left is not None:
        intervals.append((left, INF))
    return ' '.join(f'[{a.normalize()},{b.normalize()}]' for a, b in intervals) or 'empty'


def report(start, data, primary):
    print('bout links pairs short', start, len(data), sum(map(len, data.values())),
          [i for i, s in data.items() if len(s) < 3])
    quartet = list(range(start, start+4))
    for v in ((0, 1, 6, 12) if primary else (6,)):
        r = D(v)/1000
        w = limits(data, r)
        for hard in (set(), overlaps(data)):
            floor, one, two, third = optima(data, w, hard)
            print('rate overlaps floor 1 2 3', v, len(hard), *(x.normalize() for x in (floor, one, two, third)))
            for d in map(D, (('0', '.05', '.5', '1') if primary else ('.5',))):
                edges = hard | {(i, j) for (i, j), z in w.items() if i != j and z > d}
                n, labels = binary(data, edges, quartet) if d >= floor else (0, 'internal')
                print('  delta edges count patterns', d, len(edges), n, labels if n or d < floor else '-')
                if v == 6 and d == D('.5') and set(quartet) <= set(data):
                    small = [p for p in edges if set(p) <= set(quartet)]
                    if all(w[i, i] <= d for i in quartet):
                        print('  quartet alone', *binary(quartet, small, quartet))
                    else:
                        print('  quartet alone internal')
                if primary and start == 2173 and not hard:
                    for q in (2184, 2193):
                        print('  shift', q, shifts(data, w, r, d, q))


if __name__ == '__main__':
    for radius, minimum in ((1, 1), (10, 1), (1, 3)):
        print('radius minimum', radius, minimum)
        for bout, rows in paired(Path(sys.argv[1]), radius, minimum):
            report(bout, rows, radius == minimum == 1)
