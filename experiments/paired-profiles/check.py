"""Independent replay using exact decimal times and prefix-optimal partitions."""
import csv
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_UP
from functools import lru_cache
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import median, mean

TAGS = ('sw090a', 'sw090b')


def table(path, digest):
    assert sha256(path.read_bytes()).hexdigest() == digest
    with path.open(encoding='utf-8-sig', newline='') as f:
        yield from csv.DictReader(f)


def sample(root):
    links = []
    for r in table(root/'pairs.csv', '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b'):
        if r['table'] == 'S19A' and {r['tag'], r['other_tag']} == set(TAGS):
            pair = int(r['line']), int(r['other_line'])
            links.append(pair if r['tag'] == TAGS[0] else pair[::-1])
    freq = Counter(i for p in links for i in p)
    rows = table(root/'S19A/dswp-2014-2016-retagged-maor-2025.csv',
                 '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    block, clicks, streams = {}, {}, defaultdict(list)
    for i, r in enumerate(rows, 2):
        if r['Tag'] not in TAGS:
            continue
        block[i] = r['Tag'], r['REC'], r['Bout']
        clicks[i] = []
        t = Decimal(r['TsTo'])*1000
        for j in range(1, int(r['nClicks'])+1):
            if j > 1:
                gap = Decimal(r.get(f'ICI{j-1}') or 0)
                if not gap.is_finite() or gap <= 0:
                    break
                t += gap*1000
            p = Decimal(r.get(f'IPI{j}') or 0)
            tick = None
            if p.is_finite() and p > Decimal('2.72') and p != 65535:
                tick = int((p*120).to_integral_value(rounding=ROUND_HALF_UP))
            clicks[i].append((t, tick))
            streams[r['Tag']].append((t, i))
    for times in streams.values():
        times.sort()

    def isolated(i, t):
        ts = streams[block[i][0]]
        return all(j == i for _, j in ts[bisect_left(ts, (t-1,)):bisect_right(ts, (t+1, sys.maxsize))])

    for a, b in ((2092, 2377), (2173, 2460)):
        pts = [(i, j) for i, j in links if freq[i] == freq[j] == 1
               and (block[i], block[j]) == (block[a], block[b])]
        pts.sort(key=lambda p: (clicks[p[0]][0][0], p[0]))
        q, times, vals = {}, {}, {}
        for n, (i, j) in enumerate(pts):
            q[i] = 4*n//len(pts)
            u, v = clicks[i], clicks[j]
            times[i] = (u[0][0], v[0][0]), (u[-1][0], v[-1][0])
            offset = u[0][0]-v[0][0]
            agree = [(x, y) for x, y in product(u, v) if abs(x[0]-y[0]-offset) <= 1]
            vals[i] = [(x[1], y[1]) for x, y in agree
                       if sum(p == x or z == y for p, z in agree) == 1
                       and isolated(i, x[0]) and isolated(j, y[0])]
        yield a, q, times, vals


@lru_cache(None)
def fit(train):
    rows = sorted(train, key=lambda z: (z[1], z[0]))
    n = len(rows)

    @lru_cache(None)
    def piece(a, b):
        _, x, y = zip(*rows[a:b])
        m = median(x)
        return sum(abs(u-m) for u in x), (m, median(y))

    # Compare (loss, boundaries, centers) in that order.
    best = {(0, 0): (0, (), ())}
    for k in range(1, 4):
        for end in range(k*3, n+1):
            if end < n and rows[end][1] == rows[end-1][1]:
                continue
            candidates = []
            for cut in range(end-2):
                if (k-1, cut) in best:
                    s, cuts, centers = best[k-1, cut]
                    loss, center = piece(cut, end)
                    candidates.append((s+loss, cuts+(end,), centers+(center,)))
            if candidates:
                best[k, end] = min(candidates)
    if (3, n) in best:
        return tuple(best[k, n][2] for k in (1, 2, 3))


def calc(q, times, series, blocked=False, omit=None):
    def before(i, j):
        return all(u < v for u, v in zip(times[i][1], times[j][0]))

    out = [{}, {}]
    for i in series:
        if i == omit:
            continue
        held = [j for j in q if q[j] == q[i]] if blocked else [i]
        train = [j for j in series if j != omit and (all(before(j, t) for t in held)
                 or (blocked and all(before(t, j) for t in held)))]
        if len(train) < 9:
            continue
        inputs = [tuple((j, series[j][d], series[j][1-d]) for j in train)
                  for d in range(2)]
        models = list(map(fit, inputs))
        if not all(models):
            continue
        for d, model in enumerate(models):
            x, y = series[i][d], series[i][1-d]
            baseline = [x, x+median(b-a for j, a, b in inputs[d]), inputs[d][-1][2]]
            ranks, err, edges = [], [abs(z-y) for z in baseline], []
            for centers in model:
                rank = min(range(len(centers)), key=lambda k: abs(x-centers[k][0]))
                ranks.append(rank+1)
                err.append(abs(centers[rank][1]-y))
                if len(centers) > 1:
                    edges.append(min(abs(x-(s[0]+t[0])/2) for s, t in zip(centers, centers[1:])))
            out[d][i] = (x, y, err, ranks, edges, model)
    return out


def avg(values):
    return ' '.join('%.6f' % mean(col) for col in zip(*values))


def report(first, q, scores):
    for d, result in enumerate(scores):
        print('ab'[d], 'n', len(result), 'raw offset last k1 k2 k3',
              avg([r[2] for r in result.values()]))
        rot = []
        for k in range(4):
            members = [i for i in result if q[i] == k]
            if members:
                print(' Q', k+1, len(members), avg([result[i][2][3:] for i in members]))
            if len(members) > 1:
                for prev, i in zip(members[-1:]+members[:-1], members):
                    x = result[prev][0]
                    _, y, err, _, _, models = result[i]
                    rot.append(err[4:]+[abs(y-min(c, key=lambda z: abs(z[0]-x))[1]) for c in models[1:]])
        print(' rotation n, real2 real3 shift2 shift3', len(rot), avg(rot))
        print(' wins ties losses 3 vs 2',
              [sum((r[2][5] > r[2][4])-(r[2][5] < r[2][4]) == z for r in result.values())
               for z in (-1, 0, 1)])
        for i in (*range(first, first+4), 2184):
            if i in result:
                _, _, err, ranks, edges, _ = result[i]
                print(' focus', i, 'ranks/errors/margins k2 k3', ranks[1:], err[4:], edges)
    x, y = scores
    print('same ranks', [sum(x[i][3][k] == y[i][3][k] for i in x) for k in (1, 2)],
          'joint middle', [i for i in x if x[i][3][2] == y[i][3][2] == 2])


def run(first, q, times, raw):
    for split in (None, 0, 1):
        series = {}
        for i, g in raw.items():
            v = [[z[d] for j, z in enumerate(g) if z[d] is not None and
                  (split is None or (j+d)%2 == split)] for d in (0, 1)]
            if min(map(len, v)) >= (3 if split is None else 2):
                series[i] = tuple(map(median, v))
        print('bout', first, 'split', split, 'links eligible', len(q), len(series))
        fwd = calc(q, times, series)
        if split is not None:
            print('  scored n, mean k2-k3', len(fwd[0]), [round(mean(
                r[2][4]-r[2][5] for r in v.values()), 6) for v in fwd])
            continue
        report(first, q, fwd)
        print('retrospective')
        report(first, q, calc(q, times, series, blocked=True))
        deltas = {i: [mean(r[2][4]-r[2][5] for r in v.values())
                      for v in calc(q, times, series, omit=i)] for i in series}
        print('omission negative delta lines', [[i for i, g in deltas.items() if g[d] < 0]
                                                for d in range(2)])
        print('omission delta 2-3 range', [(round(min(g), 6), round(max(g), 6)) for g in zip(*deltas.values())],
              'without 2185', deltas.get(2185))


if __name__ == '__main__':
    for item in sample(Path(sys.argv[1])):
        run(*item)
