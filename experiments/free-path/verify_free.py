"""Independent matched-rank sweep and exhaustive small-instance comparison.

With no arguments run only the synthetic checks. Pass the input directory
to run all pools. An optional second path receives JSON sets by zero-based
sorted index, separately for each block and each primary pool.
"""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from csv import DictReader
from decimal import Decimal, localcontext
from hashlib import sha256
from itertools import combinations, combinations_with_replacement, permutations, product
from pathlib import Path
from random import Random
import json
import sys


def union(spans):
    out = []
    for x, y in sorted(spans):
        if out and x <= out[-1][1]:
            out[-1] = out[-1][0], max(out[-1][1], y)
        else:
            out.append((x, y))
    return out


def chain(a, b, rate, err, size, save=False):
    """Each layer contains feasible last-pair intervals for one exact rank."""
    layers, prev = [], {}
    plus, minus = 2000+rate, 2000-rate
    upper, lower = [plus*z for z in b], [minus*z for z in b]
    pad = 4000*err
    for k in range(size):
        # At zero-based rank k at most len(a)-size marks from a and
        # len(b)-size from b can already have gone unmatched.
        slots = defaultdict(list)
        for i in range(k, k+len(a)-size+1):
            stop = k+len(b)-size+1
            if not k:
                for j in range(stop):
                    y = 2000*(b[j]-a[i])
                    slots[i, j].append((y-pad, y+pad))
                continue
            for (p, q), spans in prev.items():
                if p >= i:
                    continue
                t = rate*(a[p]+b[q])
                # Find all j>q whose box intersects a propagated interval.
                for x, z in spans:
                    start = bisect_left(upper, x+t+minus*a[i]-pad, q+1, stop)
                    end = bisect_right(lower, z-t+plus*a[i]+pad, start, stop)
                    for j in range(start, end):
                        step = rate*(a[i]+b[j])-t
                        y = 2000*(b[j]-a[i])
                        span = max(y-pad, x-step), min(y+pad, z+step)
                        assert span[0] <= span[1]
                        slots[i, j].append(span)
        if not slots:
            return None
        prev = {p: union(spans) for p, spans in slots.items()}
        if save:
            layers.append(prev)
    return layers if save else True


def compatible(start, end, allowance):
    return any(x <= v+allowance and z >= u-allowance for x, z in start for u, v in end)


def certify(a, b, rate, err, layers):
    """Recover a full matching and recheck every pair of lag boxes."""
    i, j = min(layers[-1])
    y = layers[-1][i, j][0][0]
    path = [(i, j)]
    for layer in reversed(layers[:-1]):
        def predecessors():
            for (p, q), spans in layer.items():
                if p < i and q < j:
                    step = rate*(a[i]-a[p]+b[j]-b[q])
                    for x, z in spans:
                        if x-step <= y <= z+step:
                            yield p, q, min(z, max(x, y))
        i, j, y = next(predecessors())
        path.append((i, j))
    assert all(2000*abs((b[j]-b[q])-(a[i]-a[p])) <= 8000*err+rate*abs(a[i]+b[j]-a[p]-b[q])
               for (i, j), (p, q) in combinations(path, 2))
    return set(path)


def solve(a, b, rate, err):
    """Reverse both lists and negate the time coordinates for suffixes."""
    n, m = len(a), len(b)
    top = min(n, m)
    assert 0 <= rate < 2000 and err >= 0
    assert list(a) == sorted(a) and list(b) == sorted(b)
    if not top:
        return 0, set(), set(), set(range(n)), set(range(m))
    gap, fail = 0, top+1
    while not chain(a, b, rate, err, top-gap):
        fail = top-gap
        gap = min(top-1, max(1, gap*2))
    size = top-gap
    while size+1 < fail:
        k = (size+fail)//2
        if chain(a, b, rate, err, k):
            size = k
        else:
            fail = k
    left = chain(a, b, rate, err, size, True)
    example = certify(a, b, rate, err, left)
    right = chain([-x for x in reversed(a)], [-x for x in reversed(b)], rate, err, size, True)
    use, lose_a, lose_b = set(), set(), set()
    for k, back in enumerate(reversed(right)):
        for (r, s), values in back.items():
            i, j = n-r-1, m-s-1
            suffix = [(-v, -u) for u, v in values]
            if not compatible(left[k].get((i, j), []), suffix, 0):
                continue
            use.add((i, j))
            if not k:
                lose_a.update(range(i))
                lose_b.update(range(j))
            if k == size-1:
                lose_a.update(range(i+1, n))
                lose_b.update(range(j+1, m))
            # If these pairs can be consecutive, all marks strictly
            # between them on either list can be skipped in some optimum.
            if k:
                for (p, q), prefix in left[k-1].items():
                    if p < i and q < j and compatible(prefix, suffix, rate*(a[i]-a[p]+b[j]-b[q])):
                        lose_a.update(range(p+1, i))
                        lose_b.update(range(q+1, j))
    def required(used, skips, side):
        count = Counter(p[side] for p in used)
        return {p for p in used if p[side] not in skips and count[p[side]] == 1}
    must = required(use, lose_a, 0)
    assert must == required(use, lose_b, 1)
    assert must <= example <= use
    return size, use, must, lose_a, lose_b


def exhaustive(a, b, rate, err, free=False):
    """Try all subsets. Also try crossings for the unrestricted count."""
    left, right = set(range(len(a))), set(range(len(b)))
    for size in reversed(range(1+min(len(a), len(b)))):
        opt = []
        for ii in combinations(sorted(left), size):
            for jj in (permutations if free else combinations)(sorted(right), size):
                pairs = set(zip(ii, jj))
                if all(2000*abs((b[j]-b[q])-(a[i]-a[p])) <= 8000*err+rate*abs(a[i]+b[j]-a[p]-b[q])
                       for (i, j), (p, q) in combinations(pairs, 2)):
                    opt.append(pairs)
        if opt:
            return (size, set.union(*opt), set.intersection(*opt),
                    set.union(*(left-{i for i, _ in s} for s in opt)),
                    set.union(*(right-{j for _, j in s} for s in opt)))


def check_crossings(a, b, rate, err, ordered):
    free = exhaustive(a, b, rate, err, free=True)
    # Sorting preserves the count and sets of marks that may be skipped.
    # A specific partner can change when two close marks change places.
    assert free[0] == ordered[0] and free[3:] == ordered[3:]
    assert free[1] >= ordered[1] and free[2] <= ordered[2]


def toys():
    rng = Random(3345)
    cases = [([], [], 0, 0), ([], [9], 12, 0), ([0, 0], [1, 1], 0, 0),
             ([0, 5, 10], [0, 9, 18], 0, 1), ([0, 5], [0, 9], 0, 1),
             ([0, 5], [0, 10], 0, 1), ([10**23, 10**23+997], [-3, 1000], 6, 0)]
    for _ in range(800):
        a = sorted(rng.randrange(45) for _ in range(rng.randrange(1, 8)))
        b = sorted(rng.randrange(45) for _ in range(rng.randrange(1, 8)))
        cases.append((a, b, rng.choice((0, 1, 6, 12, 500, 1999)), rng.randrange(6)))
    count = 0
    for a, b, rate, err in cases:
        exact = solve(a, b, rate, err)
        assert exact == exhaustive(a, b, rate, err)
        if max(len(a), len(b)) <= 5:
            check_crossings(a, b, rate, err, exact)
            count += 1
    print('exhaustive monotone and unrestricted', len(cases), count)
    tiny = [x for n in range(5) for x in combinations_with_replacement((0, 1, 5), n)]
    for a, b, rate, err in product(tiny, tiny, (0, 500, 1999), (0, 1)):
        exact = solve(a, b, rate, err)
        assert exact == exhaustive(a, b, rate, err)
        check_crossings(a, b, rate, err, exact)
    print('additional all subsets and permutations, ties allowed', 6*len(tiny)**2)


S = 10**16
TAGS = ('sw090a', 'sw090b')


def table(path, expected):
    assert sha256(path.read_bytes()).hexdigest() == expected
    with path.open(newline='', encoding='utf-8-sig') as stream:
        yield from DictReader(stream)


def read(data):
    """Return (time, CSV line, zero-based position) for every mark."""
    rows = table(data/'S19A/dswp-2014-2016-retagged-maor-2025.csv',
                 '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    views, marks, tags = {}, {}, defaultdict(list)
    with localcontext() as ctx:
        ctx.prec = 55
        for i, row in enumerate(rows, 2):
            tag = row['Tag']
            if tag not in TAGS:
                continue
            views[i] = tag, row['REC'], row['Bout']
            marks[i] = []
            t = Decimal(row['TsTo'])
            for k in range(int(row['nClicks'])):
                if k:
                    dt = Decimal(row.get(f'ICI{k}') or 0)
                    if not dt.is_finite() or dt <= 0:
                        break
                    t += dt
                stamp = t*1000*S
                assert stamp == int(stamp)
                marks[i].append((int(stamp), i, k))
            tags[tag].extend(marks[i])
    for stream in tags.values():
        stream.sort()

    def isolated(mark):
        t, i, _ = mark
        g = tags[views[i][0]]
        start, end = bisect_left(g, (t-S,)), bisect_right(g, (t+S, sys.maxsize))
        return all(j == i for _, j, _ in g[start:end])

    links = []
    for z in table(data/'pairs.csv', '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b'):
        if z['table'] == 'S19A' and {z['tag'], z['other_tag']} == set(TAGS):
            i, j = int(z['line']), int(z['other_line'])
            links.append((i, j) if views[i][0] == TAGS[0] else (j, i))
    freq = Counter(i for pair in links for i in pair)
    for start, other in ((2092, 2377), (2173, 2460)):
        block = [sorted(m for i in views if views[i] == views[h] for m in marks[i])
                 for h in (start, other)]
        linked = []
        for i, j in sorted(links):
            if freq[i] != 1 or freq[j] != 1 or views[i] != views[start] or views[j] != views[other]:
                continue
            ref = marks[j][0][0]-marks[i][0][0]
            pool = [(a, b) for a, b in product(marks[i], marks[j]) if abs(b[0]-a[0]-ref) <= S]
            linked.extend((a, b) for a, b in pool if sum(x == a or y == b for x, y in pool) == 1
                          and isolated(a) and isolated(b))
        yield start, linked, block, [[m for m in side if isolated(m)] for side in block]


ROWS = {2100, 2101, 2166, 2167, 2168, 2169, 2180, 2181, 2184, 2186, 2187, 2193}


def witness(linked):
    """Check the inherited two-path witness from scratch by coloring series."""
    graph = {a[1]: set() for a, b in linked}
    for ((a, i, _), (b, _, _)), ((x, j, _), (y, _, _)) in combinations(linked, 2):
        if 2000*abs((b-a)-(y-x)) > 6*abs(a+b-x-y):
            graph[i].add(j)
            graph[j].add(i)
    colors = {}
    for seed in sorted(graph):
        if seed in colors:
            continue
        queue = [(seed, 0)]
        while queue:
            i, color = queue.pop()
            if i in colors:
                assert color == colors[i]
            else:
                colors[i] = color
                queue.extend((j, 1-color) for j in graph[i])
    return sorted(i for i in colors if colors[i])


def earliest(high, test):
    if test(0):
        return 0
    if test(1):
        return 1
    low = 1
    if not test(high):
        return None
    while low+1 < high:
        k = (high+low)//2
        if test(k):
            high = k
        else:
            low = k
    return high


def prune(side, step):
    v = side[::step]
    return sorted(mark for i, mark in enumerate(v) if not i or abs(mark[0]-v[i-1][0]) > S)


def dump(h, label, pairlists, linked, primary):
    a, b = pairlists
    n, m = len(a), len(b)
    index_a = {t:i for i, t in enumerate(a)}
    index_b = {t:j for j, t in enumerate(b)}
    old = {(index_a[t], index_b[u]) for t, u in linked if t in index_a and u in index_b}
    size, use, forced, lost_a, lost_b = primary
    print(h, label, 'N M unmatched excess K K-M', n, m, size, n-size, m-size,
          min(n, m)-size, len(old), len(old)-size)
    if label not in ('full', 'K'):
        return
    print('support forced lose_a lose_b old forced optional absent',
          len(use), len(forced), len(lost_a), len(lost_b),
          len(old & forced), len(old & (use-forced)), len(old-use))
    for side, lost, key in [(a, lost_a, 0), (b, lost_b, 1)]:
        print('required optional never', len(side)-len(lost),
              len(lost & {p[key] for p in use}), len(side)-len({p[key] for p in use}))
    for line in sorted(ROWS|set(range(h, h+4))):
        ia = {i for i, t in enumerate(a) if t[1]==line}
        if not ia:
            continue
        avail = {(i, j) for i, j in use if i in ia}
        was = {(i, j) for i, j in old if i in ia}
        print('row n must maybe never old forced optional absent other', line, len(ia),
              len(ia-lost_a), len(lost_a & {i for i, j in avail}), len(ia-{i for i, j in avail}),
              len(was), len(was & forced), len(was & (use-forced)), len(was-use), len(avail-old))


def replay(root):
    results = {}
    for h, linked, block, isolated in read(root):
        assert len(linked) == {2092: 156, 2173: 226}[h]
        print('checked two colors, second group', h, witness(linked))
        cases = {'full':block, 'K':list(map(sorted, zip(*linked))),
                 'first':[prune(w, 1) for w in block],
                 'last':[prune(w, -1) for w in block], 'isolated':isolated}
        for label, pairlists in cases.items():
            a, b = ([p[0] for p in side] for side in pairlists)
            primary = solve(a, b, 6, S//2)
            dump(h, label, pairlists, linked, primary)
            if label in ('full', 'K'):
                key = f'{h}_{label}'
                size, *sets = primary
                results[key] = dict(zip(['possible', 'forced', 'skipA', 'skipB'], map(sorted, sets)))
                results[key]['M'] = size
            sys.stdout.flush()
    return results


def sensitivity(root):
    for h, linked, block, isolated in read(root):
        for label, pairlists in [('full', block), ('K', list(map(sorted, zip(*linked))))]:
            a, b = ([p[0] for p in side] for side in pairlists)
            k = len(linked)
            for v, err in [(6, 500), (6, 10000), (12, 5000)]:
                val = solve(a, b, v, err*S//10000)[0]
                print(h, label, 'v err0001 M', v, err, val, flush=True)
            e = earliest(20000, lambda d: chain(a, b, 6, d*S//10000, k))
            r = earliest(100, lambda v: chain(a, b, v, S//2, k))
            print(h, label, 'thresholds δ0001 v', e, r, flush=True)


if __name__ == '__main__':
    toys()
    if len(sys.argv) == 1:
        sys.exit()
    root = Path(sys.argv[1])
    res = replay(root)
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(json.dumps(res, sort_keys=True)+'\n')
    sensitivity(root)
