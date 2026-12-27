"""Independent primary certificates for free-path. Python standard library."""
import csv
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path

S = 10**16  # units in 1 ms
TAGS = ('sw090a', 'sw090b')
# Zero-based omissions from the two sorted complete lists, then from both K-only lists.
SKIPS = {
    2092: ([1, 25, 30, 43, 57, 79, 82, 84, 85, 88, 90, 172],
           [14, 25, 30, 43, 44, 57, 81, 83, 85, 86, 88, 91, 173],
           [70, 72, 74]),
    2173: ([11, 14, 24, 25, 26, 29, 39, 45, 47, 50, 51, 52, 53, 55, 57, 59, 72, 76, 78,
            105, 114, 126, 127, 136, 166, 168, 170, 172, 174, 176, 178, 181, 187, 197,
            201, 213, 216, 217, 222, 224, 227, 233, 236, 258],
           [11, 23, 24, 25, 28, 38, 45, 46, 49, 50, 51, 52, 54, 56, 58, 71, 75, 77, 101,
            106, 115, 126, 127, 136, 166, 168, 170, 172, 174, 176, 178, 181, 187, 197,
            201, 213, 216, 217, 222, 224, 227, 233, 236, 245],
           [13, 32, 34, 36, 116, 118, 120, 122, 140]),
}


def read(path, digest):
    assert sha256(path.read_bytes()).hexdigest() == digest
    with path.open(encoding='utf-8-sig', newline='') as f:
        yield from csv.DictReader(f)


def pools(root):
    raw = read(root/'S19A/dswp-2014-2016-retagged-maor-2025.csv',
               '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    series, blocks, streams = {}, {}, defaultdict(list)
    for i, r in enumerate(raw, 2):
        if r['Tag'] not in TAGS:
            continue
        blocks[i] = r['Tag'], r['REC'], r['Bout']
        t = Fraction(r['TsTo'])
        series[i] = []
        for pos in range(1, int(r['nClicks'])+1):
            if pos > 1:
                try:
                    gap = Fraction(r.get(f'ICI{pos-1}') or 0)
                except ValueError:
                    break
                if gap <= 0:
                    break
                t += gap
            z = t*1000*S
            assert z.denominator == 1
            series[i].append(int(z))
            streams[r['Tag']].append((int(z), i))
    for times in streams.values():
        times.sort()

    def isolated(i, t):
        times = streams[blocks[i][0]]
        span = times[bisect_left(times, (t-S,)):bisect_right(times, (t+S, sys.maxsize))]
        return all(q == i for _, q in span)

    cat = read(root/'pairs.csv', '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    links = [(int(r['line']), int(r['other_line'])) for r in cat
             if r['table'] == 'S19A' and {r['tag'], r['other_tag']} == set(TAGS)]
    degree = Counter(i for z in links for i in z)
    for a, b, k in ((2092, 2377, 156), (2173, 2460, 226)):
        full = [sorted(t for i, seq in series.items() if blocks[i] == blocks[j] for t in seq)
                for j in (a, b)]
        fixed = []
        for i, j in links:
            if blocks[i][0] != TAGS[0]:
                i, j = j, i
            if degree[i] != 1 or degree[j] != 1 or (blocks[i], blocks[j]) != (blocks[a], blocks[b]):
                continue
            u, v = series[i], series[j]
            candidates = [(x, y) for x, y in product(u, v) if abs((x-u[0])-(y-v[0])) <= S]
            fixed.extend((i, x, y) for x, y in candidates
                         if sum(p == x or q == y for p, q in candidates) == 1
                         and isolated(i, x) and isolated(j, y))
        assert len(fixed) == k
        # Check the original two paths at rate six and zero error before removing pairings.
        conflict = defaultdict(set)
        for (i, x, y), (j, u, v) in combinations(fixed, 2):
            if 2000*abs((y-x)-(v-u)) > 6*abs((x+y)-(u+v)):
                conflict[i].add(j)
                conflict[j].add(i)
        color = {}
        for i in conflict:
            queue = [(i, color.get(i, 0))]
            while queue:
                q, h = queue.pop()
                if q in color:
                    assert color[q] == h
                else:
                    color[q] = h
                    queue.extend((r, 1-h) for r in conflict[q])
        yield a, k, full, [sorted(z[r] for z in fixed) for r in (1, 2)]


def colors(a, b, k, v=6, delta=S//2):
    """Consecutive-pair depth and first-fit color, using only integer inequalities."""
    na, nb = len(a)-k, len(b)-k
    hi = [(2000+v)*t for t in b]
    lo = [(2000-v)*t for t in b]
    table = {}
    for i, t in enumerate(a):
        for j in range(max(0, i-na), min(len(b), i+nb+1)):
            used, depth = set(), 1
            for h in range(i):
                x = t-a[h]
                # Predecessor (h,l), y = b[j]-b[l]. Solve 2000|x-y| <= v(x+y)+8000*delta.
                first = bisect_left(lo, lo[j]-(2000+v)*x-8000*delta)
                past = bisect_right(hi, hi[j]-(2000-v)*x+8000*delta)
                for l in range(max(first, h-na), min(past, j, h+nb+1)):
                    c, d = table[h, l]
                    used.add(c)
                    depth = max(depth, d+1)
            c = 1
            while c in used:
                c += 1
            table[i, j] = c, depth
    return len(table), max(d for c, d in table.values()), max(c for c, d in table.values())


def run(root):
    print('first pool nA nB K M M+1 cells depth colors K-possible')
    for first, k, full, sub in pools(root):
        i, j, shared = SKIPS[first]
        for label, (a, b), skip_a, skip_b in [('full', full, i, j), ('subset', sub, shared, shared)]:
            left = [t for p, t in enumerate(a) if p not in skip_a]
            right = [t for p, t in enumerate(b) if p not in skip_b]
            m = len(left)
            assert m == len(right)
            for (x, y), (u, v) in combinations(zip(left, right), 2):
                assert 2000*abs((u-x)-(v-y)) <= 6*((u-x)+(v-y))+4000*S
            size, depth, upper = colors(a, b, m+1)
            assert upper <= m
            print(first, label, len(a), len(b), k, m, m+1, size, depth, upper, m >= k, flush=True)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
