"""Independent checks. Input reconstruction adapted from #3461.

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


def direct_tests(pairs, focal, clock, mu=HALF, extra=0, one_sided=False, removals=False):
    b, q = clock[1]
    lower, upper, bounds = [], [], []
    for i, (line, a, c) in enumerate(pairs):
        left = b+q*(c-mu)-extra-(a+mu)
        right = b+q*(c+mu)+extra-(a-mu)
        minimum = max(D(0), -right, left if not one_sided else 0)
        L = max(D(0), 1495*minimum-10*mu)
        lower.append((i, a/1000, L/1000))
        if line in focal:
            G = 1500*right+5*abs(right)+10*mu
            upper.append((i, a/1000, G/1000))
            bounds.append((max(D(0), -1495*right)/1000, (i,)))
    weight = D(1495)/3000
    for j, t, l in lower:
        for i, u, g in upper:
            r = (l-g-10*abs(t-u))*weight
            if r > 0:
                bounds.append((r, (i, j)))
        # Interpolate after adding 2(time-t)^2 at the two endpoints.
        before = [(i, t-u, g+2*(t-u)**2) for i, u, g in upper if u < t]
        after = [(k, u-t, g+2*(t-u)**2) for k, u, g in upper if u > t]
        for i, s, x in before:
            for k, v, y in after:
                top = l*(s+v)-x*v-y*s
                if top > 0:
                    bounds.append((weight*top/(s+v), (i, j, k)))
    if removals:
        for dim in (1, 2, 3):
            best, ids = max((r, ids) for r, ids in bounds if len(ids) == dim)
            print('order', dim, f'{best:.9f}', ids)
        deleted = Counter()
        for line in {l for l, _, _ in pairs}:
            r = max(v for v, indices in bounds if all(pairs[i][0] != line for i in indices))
            deleted[f'{r:.9f}'] += 1
        print('deleted', sorted(deleted.items()))
    return max(bounds)[0]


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


def geometry(root, pairs, focal, clock, name):
    w = json.loads((HERE/(name+'.json')).read_text())
    assert w['echo'] == (name == 'echo')
    h = w['step']
    raw = pressure(root, pairs)
    start = min(int((b+q*seq[0][0])//h) for seq, (b, q) in zip(raw, clock))
    tracks = [[(D(2*s-1)*v[0]/10**6, D(v[s+1])/10**6) for v in w['controls_um']]
              for s in range(2)]
    assert max(norm(sub(x, y)) for x, y in zip(*tracks)) <= 20
    for track, (b, q), seq in zip(tracks, clock, raw):
        assert min(v[1] for v in track) > 0
        assert max(abs(de_boor(track, (b+q*t)/h-start)[1]-z) for t, z in seq) <= 1
        d = track
        for limit in (5, 2):
            d = [tuple(t*1000/h for t in sub(y, x)) for x, y in zip(d, d[1:])]
            assert max(map(norm, d)) <= limit

    times, requirements, actual = [], [], []
    amplitude = D(w['adjustment_us'])/1000
    assert 0 <= amplitude < HALF
    b, q = clock[1]
    for line, a, c in pairs:
        change = amplitude
        if line not in focal:
            ideal = (a-b-q*c)/(1+q)
            change = sorted((-amplitude, ideal, amplitude))[1]
        ta, tb = a-change, b+q*(c+change)
        pa, pb = [de_boor(track, t/h-start) for track, t in zip(tracks, (ta, tb))]
        if line == 2186 and w['echo']:
            pa = (pa[0], -pa[1])
        vec = sub(pb, pa)
        distance = norm(vec)
        scale = HALF-D('0.75')*(tb-ta)/distance
        assert 0 < scale < 1
        point = tuple(y+scale*x for y, x in zip(pa, vec))
        assert point[1] > 0
        emit = ta-norm(sub(pa, point))/D('1.5')
        assert abs(tb-norm(sub(pb, point))/D('1.5')-emit) < D('1e-40')
        assert emit >= h*start
        if line == 2186 and w['echo']:
            # Post hoc. At the direct root the residual is zero and
            # its derivative is at least 1.495 m per millisecond.
            direct = ta
            for _ in range(20):
                r = de_boor(tracks[0], direct/h-start)
                direct = emit+norm(sub(r, point))/D('1.5')
            r = de_boor(tracks[0], direct/h-start)
            assert abs((direct-emit)*D('1.5')-norm(sub(r, point))) < D('1e-40')
            assert emit < direct < ta
            print('2186 a direct earlier_ms', f'{ta-direct:.9f}')
        times.append(emit)
        if line in focal:
            real = de_boor(tracks[0], emit/h-start)
            actual.append(norm(sub(real, point)))
            requirements.append(norm(sub(pa, point))*D(1505)/1500)
    times.sort()
    assert min(y-x for x, y in zip(times, times[1:])) > 0
    assert all(a <= r for a, r in zip(actual, requirements))
    assert len(requirements) == 70
    print(name, 'focal marks', len(requirements), 'upper m', f'{max(requirements):.9f}',
          'evaluated m', f'{max(actual):.9f}')
    return max(requirements)


def main(root):
    clock = pin(root)
    pairs, focal = parse(root)
    print('pairs', len(pairs), 'focal links', len(focal))
    x = direct_tests(pairs, focal, clock, removals=True)
    print('direct', f'{x:.9f}')
    for arg in [dict(one_sided=True), dict(mu=D(1)), dict(extra=D('.15'))]:
        print('sensitivity', arg, f'{direct_tests(pairs, focal, clock, **arg):.9f}')
    for d in [D(755)/16384, D(3025)/65536]:
        temp = [clock[0], (clock[1][0]+d, clock[1][1])]
        print('intercept', d, 'radius', f'{direct_tests(pairs, focal, temp):.9f}')
    for name in ('direct', 'echo'):
        geometry(root, pairs, focal, clock, name)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main(Path(sys.argv[1]))
