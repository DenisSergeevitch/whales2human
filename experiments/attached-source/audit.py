"""Independent checks. Input reconstruction adapted from #3489 and #3461.

Uses no code from the proposal or certificate checker. Read pins and
clock constants from the text of the frozen plan.
"""
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D, getcontext, ROUND_CEILING
from pathlib import Path

from scipy.io import loadmat

getcontext().prec = 75
HERE = Path(__file__).parent
TICK = 10**24  # Exact decimal ticks per ms. Reject too many printed places.
HALF = D('.5')


def pin(root):
    table, clock = (HERE/'plan.md').read_text().split('```text')[1:]
    raw = table.split('```')[0].strip().splitlines()
    assert len(raw) == 4
    for row in raw:
        key, name = row.split()
        assert hashlib.sha256((root/name).read_bytes()).hexdigest() == key
    values = []
    for row in clock.split('```')[0].strip().splitlines():
        top, bottom = row.split(' = ')[1].split('/')
        values.append(D(top)/D(bottom))
    return [(D(0), D(1)), tuple(values)]


def parse(root):
    keys, series, focal = {}, {}, {}
    with (root/'s19a.csv').open(encoding='utf-8-sig') as source:
        for line, row in enumerate(csv.DictReader(source), 2):
            if row['Tag'] not in ('sw090a', 'sw090b'):
                continue
            keys[line] = row['Tag'], row['REC'], row['Bout']
            focal[line] = row['Focal']
            items = [D(row['TsTo'])]
            for h in range(1, int(row['nClicks'])):
                try:
                    d = D(row.get(f'ICI{h}') or 0)
                except ArithmeticError:
                    break
                if not d.is_finite() or d <= 0:
                    break
                items.append(items[-1]+d)
            ticks = [v*1000*TICK for v in items]
            assert all(int(x) == x for x in ticks)
            series[line] = list(map(int, ticks))
    near = set()
    for tag in ('sw090a', 'sw090b'):
        marks = sorted((t, i) for i, (a, _, _) in keys.items() if a == tag for t in series[i])
        for j, (t, i) in enumerate(marks):
            for k in range(j-1, -1, -1):
                u, l = marks[k]
                if t-u > TICK:
                    break
                if l != i:
                    near.update([(i, t), (l, u)])
    with (root/'pairs.csv').open(encoding='utf-8-sig') as source:
        links = [tuple(sorted((int(r['line']), int(r['other_line'])))) for r in csv.DictReader(source)
                 if r['table'] == 'S19A' and sorted([r['tag'], r['other_tag']]) == ['sw090a', 'sw090b']]
    counts = Counter(i for pair in links for i in pair)
    for first, other in [(2173, 2460)]:
        pairs, matched, kept_links = [], 0, set()
        for i, j in sorted(links):
            if max(counts[i], counts[j]) > 1 or keys[i] != keys[first] or keys[j] != keys[other]:
                continue
            a, b = series[i], series[j]
            matrix = [[abs((t-a[0])-(u-b[0])) <= TICK for u in b] for t in a]
            for t, row in zip(a, matrix):
                if sum(row) == 1:
                    k = row.index(True)
                    if sum(m[k] for m in matrix) == 1:
                        matched += 1
                        if (i, t) not in near and (j, b[k]) not in near:
                            pairs.append((i, D(t)/TICK, D(b[k])/TICK))
                            kept_links.add((i, j))
        assert {(i, j) for i, j in links if first <= i < first+4} == {(first+h, other+h) for h in range(4)}

        positive = [{link[k] for link in kept_links if D(focal[link[k]]) == 1} for k in (0, 1)]
        assert len(pairs) == 226 and len(positive[0]) == 16 and not positive[1]
        return pairs, positive[0]


def de_boor(knots, t):
    assert t >= 0
    k = int(t)
    work = list(knots[k:k+4])
    assert len(work) == 4
    for step in (3, 2, 1):
        out = []
        for j in range(step):
            a = (t-k+step-1-j)/step
            out.append(tuple((1-a)*x+a*y for x, y in zip(work[j], work[j+1])))
        work = out
    return work[0]


def sub(a, b):
    return tuple(x-y for x, y in zip(a, b, strict=True))


def norm(v):
    return sum(x*x for x in v).sqrt()


def pressure(root, pairs):
    data = []
    for side in range(2):
        times = [pair[side+1] for pair in pairs]
        lo = int((min(times)-HALF)//100)-1
        hi = int(((max(times)+HALF)/100).to_integral_value(rounding=ROUND_CEILING))+1
        tag = 'ab'[side]
        mat = loadmat(root/f'sw15_090{tag}prh10.mat', variable_names=['fs', 'p'])
        assert mat['fs'].item() == 10
        p = mat['p'].reshape(-1)
        data.append([(i*100, D.from_float(float(p[i]))) for i in range(lo, hi+1)])
    return data


def broad_checks(pairs, focus, clock):
    """Different integration rule, keeping the same dual certificates."""
    b, q = clock[1]
    times = [a/1000 for _, a, _ in pairs]
    high = [(b+q*(u+HALF)-(a-HALF))/1000 for _, a, u in pairs]

    def cap(i, R):
        g = high[i]
        return 3000*R/1495+1500*g+5*abs(g)

    for r in ('5', '3', '3.13'):
        x, i = min((cap(i, D(r)), i) for i, (line, _, _) in enumerate(pairs) if line in focus)
        print('single', r, f'{x:.9f}', i)

    indices = [138, 139, 140, 143]
    assert [pairs[i][0] for i in indices] == [2185, 2186, 2187, 2189]
    s = times[139]-times[138]
    t = times[140]-times[139]
    v = times[143]-times[140]
    peak = -1495*high[139]-D('.005')
    assert peak > 0 and v > 0

    def check(R, fixed, u, p, x, extra=None):
        R, u, p, x = map(D, (R, u, p, x))
        one = D(1)
        z = tuple(map(D, extra or ('0', '0')))
        shift = R if fixed else D(0)
        first, last, later = [cap(i, R)+D('.005')-shift for i in (138, 140, 143)]
        # Coefficients of X at 0, t+u and t+v in the functional.
        points = [(D(0), (p, D(0))), (t+u, (D(0), one)), (t+v, (-z[0], -z[1]))]

        def totals(fn):
            return tuple(sum(fn(w)*c[k] for w, c in points) for k in range(2))

        def squared(pair):
            a, b = pair
            return a*a+b*b+2*a*b*x, 2*a*b

        value, derivative = -p*peak, D(0)

        def add(limit, square, slope):
            nonlocal value, derivative
            if square:
                length = square.sqrt()
                value += limit*length
                derivative += limit*slope/(2*length)

        add(first, *squared(totals(lambda w: (t-w)/(t+s))))
        add(last, *squared(totals(lambda w: (w+s)/(t+s))))
        add(later, *squared(z))
        add(shift, *squared((p, one)))

        # Obtain integration kernels by subtracting the straight line
        # through the two endpoints from a unit acceleration impulse.
        def kernel(mark):
            return totals(lambda w: max(0, w-mark)-(w+s)/(t+s)*max(0, t-mark))

        cuts = [-s, D(0), t, t+u, t+v]
        assert cuts == sorted(cuts)
        for left, right in zip(cuts, cuts[1:]):
            n = 1024
            delta = (right-left)/n
            a, b = kernel(left)
            c, d = kernel(right)
            for j in range(n):
                # Integrate the squared norm of a linear function exactly,
                # then take the root to bound the average norm from above.
                A, B = a+(c-a)*j/n, b+(d-b)*j/n
                C, E = a+(c-a)*(j+1)/n, b+(d-b)*(j+1)/n
                xx = (A*A+A*C+C*C)/3
                yy = (B*B+B*E+E*E)/3
                xy = (2*A*B+A*E+B*C+2*C*E)/3
                add(4*delta, xx+yy+x*xy, xy)
        # At the chosen cosine the tangent bounds the concave sum.
        limit = value+abs(derivative)-x*derivative
        print('R', R, 'fixed', fixed, 'return', extra, 'upper', f'{limit:.9f}')
        return limit

    assert check('3.13', False, '.687656', '7.932556', '.576796') < 4
    assert check('3.14340', False, '.67044130', '6.92862218', '.58904438') < 4
    assert check('3.15244', True, '.68246228', '6.13111606', '.60365864') < 4
    for extra in [('0', '0'), ('-.001', '.0006')]:
        check('3.20', False, '.60809395', '4.58559479', '.62693433', extra)
        check('3.20', True, '.63784074', '4.41632794', '.63543641', extra)


def distance_lower(tracks, step, requirement):
    """Bound distance using chord errors, subdividing close intervals."""
    diff = [sub(b, a) for a, b in zip(*tracks)]
    if min(x[0] for x in diff) >= requirement:
        return

    def check(i, j, p, q, left):
        # For any point on the chord the squared norm is at least
        # min(|p|², |q|²) - |p-q|²/4. Add the acceleration allowance.
        lower = min(norm(p), norm(q))**2-norm(sub(p, q))**2/4
        if lower >= (requirement+2*((j-i)*step/1000)**2/4)**2:
            return
        assert left > 0
        m = (i+j)/2
        r = de_boor(diff, m)
        check(i, m, p, r, left-1)
        check(m, j, r, q, left-1)

    knots = [tuple((x+4*y+z)/6 for x, y, z in zip(*diff[k:k+3]))
             for k in range(len(diff)-2)]
    for i, (p, q) in enumerate(zip(knots, knots[1:])):
        check(D(i), D(i+1), p, q, 12)


def geometry(pairs, focal, clock, raw, name, m, radius):
    w = json.loads((HERE/(name+'.json')).read_text())
    assert w['echo'] == (name == 'echo')
    h = w['step']
    start = min(int((b+q*seq[0][0])//h) for seq, (b, q) in zip(raw, clock))
    d = D(w['offset_um'])/10**6
    assert 0 < d <= D(radius)
    tracks = [[], []]
    for row in w['controls_um']:
        x, *other, za, zb = [D(v)/10**6 for v in row]
        y = other[0] if other else D(0)
        tracks[0].append((-x, -y, za))
        tracks[1].append((x, y, zb))

    def at(side, t):
        return de_boor(tracks[side], t/h-start)

    def origin(e):
        x, y, z = at(0, e)
        return x+d, y, z

    assert max(norm(sub(x, y)) for x, y in zip(*tracks)) <= 20
    distance_lower(tracks, h, D(m))
    for track, (b, q), seq in zip(tracks, clock, raw):
        assert min(v[2] for v in track) > 0
        assert max(abs(de_boor(track, (b+q*t)/h-start)[2]-z) for t, z in seq) <= 1
        diff = track
        for limit in (5, 2):
            diff = [tuple(t*1000/h for t in sub(y, x)) for x, y in zip(diff, diff[1:])]
            assert max(map(norm, diff)) <= limit

    times, errors = [], []
    adj = D(w['adjustment_us'])/1000
    assert 0 < adj < HALF
    b, q = clock[1]
    speed = D('1.5')  # metres per ms
    for line, a, c in pairs:
        if line in focal:
            # Undo propagation at both endpoints at high precision.
            def emit(side, sign):
                z, rate = clock[side]
                t = z+rate*((a, c)[side]+sign*adj)
                r = at(side, t)
                e = t
                for _ in range(18):
                    e = t-norm(sub(r, origin(e)))/speed
                assert abs((t-e)*speed-norm(sub(r, origin(e)))) < D('1e-40')
                return e
            lo = max(emit(side, -1) for side in (0, 1))
            hi = min(emit(side, 1) for side in (0, 1))
            assert lo < hi
            # An independent choice within the same feasible interval.
            e = (lo+hi)/2
            point = origin(e)
            assert abs(norm(sub(point, at(0, e)))-d) < D('1e-40')
            for side, (z, rate) in enumerate(clock):
                t = e
                for _ in range(18):
                    t = e+norm(sub(point, at(side, t)))/speed
                assert abs((t-e)*speed-norm(sub(point, at(side, t)))) < D('1e-40')
                errors.append(abs((t-z)/rate-(a, c)[side]))
        else:
            change = min(adj, max(-adj, (a-b-q*c)/(1+q)))
            ta, tb = a-change, b+q*(c+change)
            pa, pb = at(0, ta), at(1, tb)
            if line == 2186 and w['echo']:
                pa = (pa[0], pa[1], -pa[2])
            vec = sub(pb, pa)
            scale = HALF-speed*HALF*(tb-ta)/norm(vec)
            assert 0 < scale < 1
            point = tuple(y+scale*x for y, x in zip(pa, vec))
            assert point[2] > 0
            e = ta-norm(sub(pa, point))/speed
            assert abs(tb-norm(sub(pb, point))/speed-e) < D('1e-40')
        times.append(e)

    assert len(errors) == 140 and max(errors) < adj
    assert len(times) == 226 and min(times) >= h*start
    times.sort()
    gap = min(y-x for x, y in zip(times, times[1:]))
    assert gap > 0
    print(name, 'distance_m', d, 'spacing_at_least_m', m,
          'focal_max_ms', f'{max(errors):.9f}', 'gap_ms', f'{gap:.9f}')


def main(root):
    clock = pin(root)
    pairs, focal = parse(root)
    print('pairs', len(pairs), 'focal series', len(focal))
    broad_checks(pairs, focal, clock)
    raw = pressure(root, pairs)
    for name, m, radius in [('direct', '8.283990', '5'), ('echo', '4.283990', '3'),
                            ('inverse', '4', '3.446071'), ('turn', '4', '3.327516'),
                            ('attached', '4', '3.231044')]:
        geometry(pairs, focal, clock, raw, name, m, radius)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main(Path(sys.argv[1]))
