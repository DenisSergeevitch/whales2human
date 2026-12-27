"""Integer certificates for M3 in the second conversation of #3349."""
from bisect import bisect_left, bisect_right
from pathlib import Path
import json
from collections import defaultdict
from csv import DictReader
from decimal import Decimal, localcontext
from hashlib import sha256
from itertools import combinations
import sys


S = 10**16
V = 6
E = S//2
C = -14496740074*(S//10000)
T = 15500
BOUND = 10**6


def windows(a, b):
    """At t0 = A[0]+C/2+T ms, return lag intervals relative to C, scaled by 2000."""
    ref = 2*a[0]+C+2*T*S
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            center = 2000*(y-x-C)
            radius = 4000*E+V*abs(x+y-ref)
            yield (i, j), center-radius, center+radius


def weighted_path(a, b, pool, left, right):
    """Maximum weight of an increasing, adjacent-compatible chain of positive cells."""
    margin = 8000*E
    rows = []
    best = 0
    for i, x in enumerate(a):
        us, ws, columns, scores = [], [], [], []
        for j, y in enumerate(b):
            value = left[i]+right[j]
            if value <= 0 or (i,j) not in pool:
                continue
            u = 2000*(y-x)-V*(x+y)
            w = 2000*(y-x)+V*(x+y)
            before = 0
            for prev_u, prev_w, prev_j, prev_score in rows:
                # All three lists increase weakly along a row.
                lo = bisect_left(prev_u, u-margin)
                hi = bisect_right(prev_w, w+margin, lo)
                for q in range(lo, hi):
                    if prev_j[q] >= j:
                        break
                    before = max(before, prev_score[q])
            us.append(u)
            ws.append(w)
            columns.append(j)
            scores.append(value+before)
            best = max(best, value+before)
        if us:
            rows.append((us, ws, columns, scores))
    return best


def exclude(a, b, target, weights, first, second):
    """Exclude one path in the first pool together with two paths in the second."""
    assert len(weights) == len(a)+len(b) and all(type(v) is int for v in weights)
    left, right = weights[:len(a)], weights[len(a):]
    minimum = sum(weights) - (len(a)-target)*max(0,max(left)) - (len(b)-target)*max(0,max(right))
    one = weighted_path(a, b, first, left, right)
    two = weighted_path(a, b, second, left, right)
    assert one+2*two < minimum, (minimum, one, two)
    return minimum, one, two


def verify(a, b, target, proof):
    radius, prices, bins = proof
    assert type(radius) is int and 0 < radius < BOUND
    cutoff = 2000*S*radius
    ranges = dict((cell,(lo,hi)) for cell,lo,hi in windows(a,b))
    assert all(-2000*S*BOUND <= lo <= hi <= 2000*S*BOUND for lo,hi in ranges.values())
    near = {k for k,(lo,hi) in ranges.items() if lo <= cutoff and hi >= -cutoff}
    far = {k for k,(lo,hi) in ranges.items() if hi >= cutoff or lo <= -cutoff}
    stats = exclude(a, b, target, prices, ranges, far)
    cursor = -BOUND
    for low, high, weights in bins:
        assert type(low) is type(high) is int and low == cursor < high
        cursor = high
        pool = {k for k,(lo,hi) in ranges.items() if lo <= high*2000*S and hi >= low*2000*S}
        exclude(a, b, target, weights, pool, near)
    assert cursor == BOUND
    return stats, len(bins)


# Input selection and lower checks adapted from joint.py in #3349.
def samples(directory):
    path = Path(directory)
    if path.is_dir():
        path = path/'S19A/dswp-2014-2016-retagged-maor-2025.csv'
    assert sha256(path.read_bytes()).hexdigest() == '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
    views, tags = {}, defaultdict(list)
    with localcontext() as ctx, path.open(newline='', encoding='utf-8-sig') as stream:
        ctx.prec = 55
        for i, row in enumerate(DictReader(stream), 2):
            tag = row['Tag']
            if tag not in ('sw090a','sw090b'):
                continue
            views[i] = tag, row['REC'], row['Bout']
            t = Decimal(row['TsTo'])
            for k in range(int(row['nClicks'])):
                if k:
                    dt = Decimal(row.get(f'ICI{k}') or 0)
                    if not dt.is_finite() or dt <= 0:
                        break
                    t += dt
                stamp = t*1000*S
                assert stamp == int(stamp)
                tags[tag].append((int(stamp), i, k))
    for stream in tags.values():
        stream.sort()

    def side(h, isolated):
        data = tags[views[h][0]]
        for t, i, k in data:
            if views[i] != views[h]:
                continue
            if isolated:
                start = bisect_left(data, (t-S,))
                end = bisect_left(data, (t+S+1,))
                if any(j != i for _, j, _ in data[start:end]):
                    continue
            yield t

    for name, isolated in [('2173_full',False), ('2173_isolated',True)]:
        yield name, list(side(2173, isolated)), list(side(2460, isolated))


def validate(a, b, rate, err, groups):
    seen_a, seen_b = set(), set()
    for group in groups:
        for i, j in group:
            assert type(i) == type(j) == int
            assert 0 <= i < len(a) and 0 <= j < len(b)
            assert i not in seen_a and j not in seen_b
            seen_a.add(i)
            seen_b.add(j)
        for (i,j), (p,q) in combinations(group, 2):
            x, y = a[i]-a[p], b[j]-b[q]
            assert 2000*abs(x-y) <= rate*abs(x+y)+8000*err
    return len(seen_a)


def check(directory, file):
    witnesses = json.loads(file.with_name('pairs.json').read_text())
    proofs = json.loads(file.read_text())
    for name, a, b in samples(directory):
        groups = witnesses[name]
        assert len(groups) == 3
        count = validate(a,b,V,E,groups)
        stats, parts = verify(a,b,count+1,proofs[name])
        print(name, 'M3', count, 'excluded', count+1, 'weights', *stats, 'bins', parts)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable Python assertions')
    certificate = Path(__file__).with_name('triple.json')
    check(sys.argv[1], certificate)
