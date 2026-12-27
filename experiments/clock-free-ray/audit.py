"""Independent raw-data check by branching on retained ranks in arbitrary order."""
import csv
from bisect import bisect_left
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, pairwise
from pathlib import Path
import sys

UNIT = 10**13  # one ms
S19 = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
LINK = '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b'


def ticks(s):
    """Parse the pinned second strings directly into ticks, including exponents."""
    base, _, exponent = s.lower().partition('e')
    whole, _, part = base.partition('.')
    shift = 16 + int(exponent or 0) - len(part)
    assert shift >= 0
    return int(whole+part)*10**shift


def inputs(folder):
    def records(name, digest):
        path = folder/name
        assert sha256(path.read_bytes()).hexdigest() == digest
        with path.open(newline='', encoding='utf-8') as f:
            yield from enumerate(csv.DictReader(f), 2)

    tags = ('sw090a', 'sw090b')
    other = defaultdict(list)
    for _, r in records('pairs.csv', LINK):
        if r['table'] == 'S19A' and {r['tag'], r['other_tag']} == set(tags):
            i, j = int(r['line']), int(r['other_line'])
            other[i].append(j)
            other[j].append(i)

    group, times = {}, {}
    bins = defaultdict(list)
    for i, r in records('s19a.csv', S19):
        tag = r['Tag']
        if tag not in tags:
            continue
        group[i] = (tag, r['REC'], r['Bout'])
        times[i] = [ticks(r['TsTo'])]
        for j in range(1, int(r['nClicks'])):
            value = r.get('ICI'+str(j))
            if not value or value.lower() in ('nan', 'inf', '-inf') or ticks(value) <= 0:
                break
            times[i].append(times[i][-1]+ticks(value))
        for t in times[i]:
            bins[tag, t//UNIT].append((i, t))

    def clean(i, t):
        h = t//UNIT
        return all(i == j or abs(t-s) > UNIT for z in [h-1, h, h+1]
                   for j, s in bins[group[i][0], z])

    def hits(x, y):
        return [[j for j, t in enumerate(y)
                 if abs((s-x[0])-(t-y[0])) <= UNIT] for s in x]

    for a, b, rows, n in [(2092, 2377, 34, 156), (2173, 2460, 42, 226)]:
        series = {}
        for i in group:
            if group[i] != group[a] or len(other[i]) != 1:
                continue
            j, = other[i]
            if group[j] != group[b] or other[j] != [i]:
                continue
            x, y = times[i], times[j]
            forward, back = hits(x, y), hits(y, x)
            retained = []
            for u, options in enumerate(forward):
                if len(options) == 1:
                    v, = options
                    if back[v] == [u] and clean(i, x[u]) and clean(j, y[v]):
                        retained.append((x[u], y[v]))
            if retained:
                series[i, j] = retained
        assert len(series) == rows and sum(map(len, series.values())) == n
        yield series


def lists(series, omit=None):
    points = [p for row, pairs in series.items() if row != omit for p in pairs]
    a, b = map(sorted, zip(*points))
    # This check also guarantees strict order at either error radius.
    assert all(y-x > 2*UNIT for seq in (a, b) for x, y in zip(seq, seq[1:]))
    return a, b


def cost(p, d, q, e, free):
    """Numerator and denominator of the minimum squared K."""
    if free:
        return max(p*q, d*e), d*e
    if p*e > q*d:
        return max(p, d)**2, d*d
    return max(q, e)**2, e*e


def schedule(a, b, k):
    """Prefer neighborhoods of large adjacent distortions. Visit every rank."""
    m = len(a)-k

    def risk(i):
        x, y = a[i+1]-a[i], b[i+1]-b[i]
        return F(max(x, y), min(x, y))

    chosen = [-1, m]
    order = []
    for i in sorted(range(len(a)-1), key=risk, reverse=True):
        for h in range(i-k, i+2):
            if 0 <= h < m and h not in chosen:
                z = bisect_left(chosen, h)
                order.append((h, chosen[z-1], chosen[z]))
                chosen.insert(z, h)
    assert len(order) == m
    return order


def solve(a, b, w, k, free, V=None):
    """Exactly k omissions on each side. Any witness at V or optimize squared K."""
    assert 0 <= k < len(a) == len(b) and len(a) >= 2
    assert all(y-x > w for seq in (a, b) for x, y in pairwise(seq))
    order = schedule(a, b, k)
    m = len(order)
    offsets = {-1: (0, 0), m: (k, k)}
    assigned = []
    visited = 0
    ties = []
    best = None
    limit = ((1500+V)**4, (1500-V)**4) if V is not None else None

    def branch(depth, p, d, q, e):
        nonlocal best, limit, visited
        if depth == m:
            nu, de = cost(p, d, q, e, free)
            deleted = []
            for side in range(2):
                used = {r+offsets[r][side] for r in range(m)}
                deleted.append(tuple(t for t in range(len(a)) if t not in used))
            deleted = tuple(deleted)
            candidate = F(nu, de), deleted
            if best is None or candidate[0] < best[0]:
                ties.clear()
            if best is None or candidate[0] <= best[0]:
                ties.append(deleted)
            if best is None or candidate < best:
                best, limit = candidate, (nu, de)
            return
        r, before, after = order[depth]
        i0, j0 = offsets[before]
        i1, j1 = offsets[after]

        # At k=1, try removing an endpoint of the largest distortion first.
        def options(lo, hi):
            if k == 1 and r > order[0][0]:
                return range(hi, lo-1, -1)
            return range(lo, hi+1)

        for i in options(i0, i1):
            for j in options(j0, j1):
                visited += 1
                assert visited <= 2_000_000
                x, y = a[r+i], b[r+j]
                u, c, v, f = p, d, q, e
                for s, t in assigned:
                    dx, dy = abs(x-s), abs(y-t)
                    if (dx-w)*c > u*(dy+w):
                        u, c = dx-w, dy+w
                    if (dy-w)*f > v*(dx+w):
                        v, f = dy-w, dx+w
                num, den = cost(u, c, v, f, free)
                if limit and num*limit[1] > den*limit[0]:
                    continue
                offsets[r] = i, j
                assigned.append((x, y))
                branch(depth+1, u, c, v, f)
                if V is not None and best:
                    return
                assigned.pop()

    branch(0, 0, 1, 0, 1)
    return best, visited, sorted(ties)


def contacts(a, b, w, free, answer):
    """Ceiling graph in local coordinates, exact even at irrational K."""
    k2, (i, j) = answer
    x = [t for r, t in enumerate(a) if r not in i]
    y = [t for r, t in enumerate(b) if r not in j]
    assert len(x) == len(y)
    if len(x) == 1:
        assert k2 == 1
        return
    # Recompute the pair bounds in time order.
    p, d, q, e = 0, 1, 0, 1
    for r, s in combinations(range(len(x)), 2):
        u, v = x[s]-x[r], y[s]-y[r]
        if (u-w)*d > (v+w)*p:
            p, d = u-w, v+w
        if (v-w)*e > (u+w)*q:
            q, e = v-w, u+w
    P, Q = F(p, d), F(q, e)
    assert k2 == (max(1, P*Q) if free else max(1, P, Q)**2)
    L = 1/P if free else F(1)/max(1, P, Q)
    H = L*k2
    # The graph is the minimum of broken lines through upper left corners.
    # Slopes L on the left and H on the right. Choose the latest contact.
    # Double the input so every corner is integral, then scale x by N
    # and y by N*M. The inverse of the minimum is a maximum.
    N, M = L.numerator*H.numerator, L.denominator*H.denominator
    lo, hi = int(L*M), int(H*M)
    assert (F(lo, M), F(hi, M)) == (L, H)
    corners = [(N*(2*s-w), 2*t+w) for s, t in zip(x, y)]
    previous = None
    for left, top in corners:
        xx = min(left+2*N*w, max(l+(top-h)*(lo if top >= h else hi) for l, h in corners))
        yy = min(N*M*h+(xx-l)*(hi if xx >= l else lo) for l, h in corners)
        assert left <= xx <= left+2*N*w and N*M*(top-2*w) <= yy <= N*M*top
        if previous:
            dx, dy = xx-previous[0], yy-previous[1]
            assert dx > 0 and lo*dx <= dy <= hi*dx
        previous = xx, yy


def speed(k2):
    """Round m/s to three decimals by comparing exact half-mm/s boundaries."""
    lo, hi = 0, 1_500_000
    while lo < hi:
        mid = (lo+hi)//2
        z = 2*mid+1
        diff = (3_000_000+z)**4*k2.denominator-(3_000_000-z)**4*k2.numerator
        if diff > 0 or (diff == 0 and mid % 2 == 0):
            hi = mid
        else:
            lo = mid+1
    return f'{lo//1000}.{lo%1000:03d}'


def sharp(a, b, w, free):
    zero, _, _ = solve(a, b, w, 0, free)
    one, _, ties = solve(a, b, w, 1, free)
    assert one[0] <= zero[0]
    contacts(a, b, w, free, zero)
    for dropped in ties:
        contacts(a, b, w, free, (one[0], dropped))
    if one[0] == zero[0]:
        ties.insert(0, zero[1])
    return zero, min(zero, one), ties


def run(folder):
    for number, series in enumerate(inputs(folder), 1):
        a, b = lists(series)
        print('exchange', number, 'n', len(a), 'series', len(series))
        for w in (UNIT, 2*UNIT):
            for free in (True, False):
                print('mu', w/(2*UNIT), 'free', int(free))
                zero, best, ties = sharp(a, b, w, free)
                print('  zero', zero[0], speed(zero[0]), 'up_to_one', best[0],
                      speed(best[0]), 'optimal omissions', *ties)
                for V in (5, 10):
                    visits = []
                    for k in range(13):
                        ok, nodes, _ = solve(a, b, w, k, free, V)
                        visits.append(nodes)
                        if ok is not None:
                            contacts(a, b, w, free, ok)
                            assert ok[0] <= F(1500+V, 1500-V)**4
                            print('  V', V, 'minimum', k, 'omit', ok[1], 'branches', *visits)
                            break
                    else:
                        raise AssertionError('no witness at <=12')
        print('drop_A drop_B n K2_zero K2_up_to_one speed_up_to_one cost_at_10')
        threshold = F(151, 149)**4
        for row in sorted(series):
            a, b = lists(series, row)
            zero, best, _ = sharp(a, b, UNIT, True)
            k = 0 if zero[0] <= threshold else (1 if best[0] <= threshold else '>1')
            print(*row, len(a), zero[0], best[0], speed(best[0]), k)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
