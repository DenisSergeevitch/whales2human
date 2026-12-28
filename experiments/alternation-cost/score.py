"""T-3790. Exact observation cost. Standard library, no writes."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path
from itertools import combinations

HASH = {'s.csv': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
        'pairs.csv': '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b'}
DATES = {'119': '2014-04-29', '078': '2015-03-19', '090': '2015-03-31',
         '091': '2015-04-01', '133': '2016-05-12'}
TESTS = [(6, F(1)), (6, F(0)), (6, F(1, 2)), (6, F(2)), (6, F(4)),
         (3, F(1)), (12, F(1))]


def read(root, filename):
    p = root / filename
    if hashlib.sha256(p.read_bytes()).hexdigest() != HASH[filename]:
        raise ValueError('input mismatch: ' + filename)
    with p.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def blocks(root):
    rows = dict(enumerate(read(root, 's.csv'), 2))
    links = [(int(p['line']), int(p['other_line']))
             for p in read(root, 'pairs.csv') if p['table'] == 'S19A']

    def name(i):
        return tuple(rows[i][field] for field in ('Tag', 'REC', 'Bout'))

    def endpoints(i, j):
        tags = tuple(sorted((name(i)[0], name(j)[0])))
        return [(tags, i), (tags, j)]

    freq = Counter(e for pair in links for e in endpoints(*pair))
    out = defaultdict(list)
    for i, j in links:
        if any(freq[e] > 1 for e in endpoints(i, j)):
            continue
        a, b = (F(rows[k]['TsTo']) for k in (i, j))
        out[name(i) + name(j)].append(((a+b)/2, 1000*(b-a), i, j))
    return len(links), out


def distances(points, v):
    """Return twice the least delay tolerance for each co-assignment."""
    return {(i, j): abs(x-y) - v*abs(t-u)
            for (i, (t, x, *_)), (j, (u, y, *_)) in combinations(enumerate(points), 2)}


def colour(n, dist, twice_e):
    """Each component has two possible orientations, or no solution."""
    adj = [[] for _ in range(n)]
    for (i, j), d in dist.items():
        if d > twice_e:
            adj[i].append(j)
            adj[j].append(i)
    component, side = [-1]*n, [0]*n
    for root in range(n):
        if component[root] >= 0:
            continue
        component[root] = root
        todo = [root]
        while todo:
            i = todo.pop()
            for j in adj[i]:
                if component[j] < 0:
                    side[j] = side[i] ^ 1
                    component[j] = root
                    todo.append(j)
                elif side[j] == side[i]:
                    return None
    return component, side


def cost(n, dist, twice_e):
    """Return (minimum insertions, witness bit string), or None."""
    labels = colour(n, dist, twice_e)
    if labels is None:
        return None
    comp, side = labels
    last = {r: i for i, r in enumerate(comp)}
    # Retain a bit for each component crossing the cut and the last output.
    dp = {(0, None): (0, '')}
    for i, r in enumerate(comp):
        future = {}
        for (mask, prev), (k, path) in dp.items():
            for flip in ((0, 1) if i == r and i else ((mask >> r) & 1,)):
                bit = side[i] ^ flip
                prefix = k + (bit == prev), path + str(bit)
                nxt = (mask | flip << r) if last[r] > i else mask & ~(1 << r)
                key = nxt, bit
                if key not in future or prefix < future[key]:
                    future[key] = prefix
        dp = future
    k, path = min(dp.values())
    assert all(path[i] != path[j] or d <= twice_e for (i, j), d in dist.items())
    assert k == sum(a == b for a, b in zip(path, path[1:]))
    return k, path


def errors(n, d):
    one = max([0] + list(d.values()))
    strict = max([0] + [x for (i, j), x in d.items() if i % 2 == j % 2])
    possible = sorted({F(0)} | {x for x in d.values() if 0 < x <= strict})
    lo, hi = -1, len(possible)-1
    while hi-lo > 1:
        mid = (lo+hi)//2
        if colour(n, d, possible[mid]) is None:
            lo = mid
        else:
            hi = mid
    return tuple(F(z)/2 for z in (one, possible[hi], strict))


def evaluate(points, v=6, e=F(1)):
    return cost(len(points), distances(points, v), 2*e)


def stat(items):
    flat = [x for x in items if x is not None]
    return len(items), len(flat), sum(x[0] > 0 for x in flat), sum(x[0] for x in flat)


def report(root):
    total, groups = blocks(root)
    print('links kept blocks', total, sum(map(len, groups.values())), len(groups))
    results, moments = [], []
    print('id date first-pair n E_one E_two E_alt (ms) K path min_after_drop')
    for index, (group, rows) in enumerate(sorted(groups.items()), 1):
        date = DATES[group[0][2:5]]
        assert date == DATES[group[3][2:5]]
        pts = sorted(rows, key=lambda p: (p[0], *p[2:]))
        n = len(pts)
        d = distances(pts, 6)
        bounds = errors(n, d)
        ans = {str(v)+'/'+str(e): evaluate(pts, v, e) for v, e in TESTS}
        for sign, label in [(-1, 'first'), (1, 'second')]:
            ordered = sorted(pts, key=lambda p: (p[0]+sign*p[1]/2000, *p[2:]))
            ans[label] = evaluate(ordered)
        best = ans['6/1']
        reverse = evaluate(pts[::-1])
        assert (None if reverse is None else reverse[0]) == (None if best is None else best[0])
        assert (best is None) == (bounds[1] > 1)
        assert (best is not None and best[0] == 0) == (bounds[2] <= 1)
        drop = None
        if best and best[0]:
            costs = [evaluate(pts[:i]+pts[i+1:])[0] for i in range(n)]
            drop = min([best[0]]+costs)
        print(index, date, '%d/%d' % pts[0][2:], n,
              *(f'{float(x):.6f}' for x in bounds),
              *(best if best else ('X', '-')), '-' if drop is None else drop)
        results.append((date, n, bounds, ans, drop))
        moments.append((tuple(pts), bounds, ans, drop))
    print('days: date links single blocks fit2 positive K positive_after_drop K_after_drop')
    for day in sorted(DATES.values()):
        subset = [r for r in results if r[0] == day]
        print(day, sum(r[1] for r in subset), sum(r[2][0] <= 1 for r in subset),
              *stat([r[3]['6/1'] for r in subset]),
              sum(bool(r[4]) for r in subset), sum(r[4] or 0 for r in subset))
    print('panel blocks fit2 positive K witness_days')
    for key in results[0][3]:
        for size in (1, 7):
            subset = [r for r in results if r[1] >= size]
            days = {r[0] for r in subset if r[3][key] and r[3][key][0]}
            print(key, 'n>='+str(size), *stat([r[3][key] for r in subset]), len(days))
    for omit in [[day] for day in sorted(DATES.values())] + [[DATES['078'], DATES['091']]]:
        subset = [r for r in results if r[0] not in omit]
        days = {r[0] for r in subset if r[3]['6/1'] and r[3]['6/1'][0]}
        print('omit', *omit, *stat([r[3]['6/1'] for r in subset]), len(days))
    return moments


if __name__ == '__main__':
    report(Path(sys.argv[1]))
