"""Integer verifier for disjoint lag paths. Requires only standard Python."""
from base64 import b64decode, b64encode
from collections import deque
from itertools import combinations, product
import json
import struct
import sys
import zlib
from bisect import bisect_left, bisect_right
from collections import defaultdict
from csv import DictReader
from decimal import Decimal, localcontext
from hashlib import sha256
from pathlib import Path

S = 10**16
V, E = 6, S//2


def samples(directory):
    path = Path(directory)/'S19A/dswp-2014-2016-retagged-maor-2025.csv'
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
                end = bisect_right(data, (t+S, float('inf')))
                if any(j != i for _, j, _ in data[start:end]):
                    continue
            yield t

    for h, other, m, mi in ((2092,2377,161,157), (2173,2460,267,252)):
        for mask, one in [('full',m), ('isolated',mi)]:
            a, b = [list(side(line, mask=='isolated')) for line in (h, other)]
            yield f'{h}_{mask}', a, b, one


def prefix(a, b, rate, err):
    """Upper bound on path length ending at each cell, using only adjacent tests."""
    low = [(2000-rate)*y for y in b]
    high = [(2000+rate)*y for y in b]
    out = []
    for i, x in enumerate(a):
        cur = [1]*len(b)
        for p, row in enumerate(out):
            d = x-a[p]
            # To precede (i,j), q<j must satisfy
            #   low[q] >= low[j]-hi and high[q] <= high[j]-lo.
            lo = (2000-rate)*d-8000*err
            hi = (2000+rate)*d+8000*err
            stack = deque()
            q = 0
            for j, (left, right) in enumerate(zip(low, high)):
                while q < j and high[q] <= right-lo:
                    while stack and row[stack[-1]] <= row[q]:
                        stack.pop()
                    stack.append(q)
                    q += 1
                while stack and low[stack[0]] < left-hi:
                    stack.popleft()
                if stack and row[stack[0]] >= cur[j]:
                    cur[j] = 1+row[stack[0]]
        out.append(cur)
    return out


def depth(a, b, rate, err):
    left = prefix(a, b, rate, err)
    right = prefix([-x for x in reversed(a)], [-x for x in reversed(b)], rate, err)
    return {(i, j): left[i][j]+right[-i-1][-j-1]-1
            for i in range(len(a)) for j in range(len(b))}


def covers(a, b, rate, err, pool):
    """Incompatibility is transitive after ordering the two transformed lags."""
    margin = 8000*err
    coords = sorted((2000*(b[j]-a[i])-rate*(a[i]+b[j]),
                     2000*(b[j]-a[i])+rate*(a[i]+b[j]), i, j) for i, j in pool)
    # Intersect strict lower-left orthants with two threshold sweeps.
    first = [r[0] for r in coords]
    by_w = sorted(range(len(coords)), key=lambda i:coords[i][1])
    closure = [0]*len(coords)
    mask = pos = 0
    for d in by_w:
        u, w, i, j = coords[d]
        while coords[by_w[pos]][1]+margin < w:
            mask |= 1 << by_w[pos]
            pos += 1
        closure[d] = mask & ((1 << bisect_left(first, u-margin))-1)
    parents = []
    for seen in closure:
        row = []
        while seen:
            c = seen.bit_length()-1
            row.append(c)
            seen ^= (closure[c] | (1 << c)) & seen
        parents.append(row)
    return [(i, j) for _, _, i, j in coords], parents


def witness(a, b, rate, err, count, chosen):
    """Color by chain depth and independently check every pair of cells."""
    assert len({i for i,j in chosen}) == len(chosen) == len({j for i,j in chosen})
    cells, prev = covers(a, b, rate, err, chosen)
    ranks = []
    groups = [[] for _ in range(count)]
    for idx, incoming in enumerate(prev):
        level = max((1+ranks[p] for p in incoming), default=0)
        assert level < count
        groups[level].append(cells[idx])
        ranks.append(level)
    groups = [sorted(group) for group in groups]
    validate(a, b, rate, err, groups)
    return groups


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


def problem(a, b, rate, err, count, pool):
    """Rows of Ax<=b over cell indicators then heights of incoming chains."""
    cells, prev = covers(a, b, rate, err, pool)
    n = len(cells)
    rows = [[] for _ in a]
    cols = [[] for _ in b]
    for z,(i,j) in enumerate(cells):
        rows[i].append(z)
        cols[j].append(z)
    # h_c is the longest selected chain strictly BELOW c.
    # h_c + x_c <= count and h_c + x_c <= h_d for every c -> d cover.
    cons = [(1, idx, []) for idx in rows+cols if idx]
    cons.extend((count, [z,n+z], []) for z in range(n))
    cons.extend((0, [p,n+p], [n+z]) for z, incoming in enumerate(prev) for p in incoming)
    return cells, cons


def bound(n, count, cons, dual, scale=10**6):
    """Check a rational dual bound, charging residuals to finite variable bounds."""
    rest = [scale]*n + [0]*n
    cost = 0
    for r, weight in dual:
        assert isinstance(r, int) and 0 <= r < len(cons)
        assert isinstance(weight, int) and weight >= 0
        rhs, add, sub = cons[r]
        cost += weight*rhs
        for k in add:
            rest[k] -= weight
        for k in sub:
            rest[k] += weight
    cost += sum(max(x, 0) for x in rest[:n])
    cost += count*sum(max(x, 0) for x in rest[n:])
    return cost//scale


def cut_rows(cell_ids, bits):
    # x_z <= 0 or -x_z <= -1. Branch over ALL assignments of the listed bits.
    return [(0, [z], []) if bit == 0 else (-1, [], [z]) for z, bit in zip(cell_ids,bits)]


def pack(dual):
    payload = b''.join(struct.pack('<II', r, w) for r, w in dual)
    return b64encode(zlib.compress(payload, 9)).decode('ascii')


def unpack(text):
    return list(struct.iter_unpack('<II', zlib.decompress(b64decode(text))))


def check(directory, certificates):
    for name, a, b, one in samples(directory):
        proof = certificates[name]
        assert len(proof['two']) == 2
        lower = validate(a, b, V, E, proof['two'])
        minimum = lower+1-one
        scores = depth(a, b, V, E)
        pool = [x for x in scores if scores[x] >= minimum]
        cells, cons = problem(a, b, V, E, 2, pool)
        tests = proof['split']
        assert all(type(z) == int and 0 <= z < len(cells) for z in tests)
        assert len(proof['bounds']) == 2**len(tests)
        upper = []
        for bits, dual in zip(product((0,1), repeat=len(tests)), proof['bounds']):
            rows = cons + cut_rows(tests, bits)
            upper.append(bound(len(cells), 2, rows, unpack(dual)))
        # Any better solution would survive in the reduced pool. Every
        # integer solution there lies in one of the tested branches.
        assert max(upper) <= lower < min(len(a),len(b))
        assert len(proof['three']) == 3
        third = validate(a, b, V, E, proof['three'])
        print(name, 'n m M1', len(a),len(b),one, 'M2 gain',lower,lower-one,
              'minlen cells rows', minimum,len(cells),len(cons),
              'branch bounds', upper, 'M3 range', third,min(len(a),len(b)))


if __name__ == '__main__':
    file = Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).with_name('joint.json')
    check(sys.argv[1], json.loads(file.read_text()))
