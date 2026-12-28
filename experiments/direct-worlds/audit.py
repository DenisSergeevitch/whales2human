"""Independent integer selection, Decimal geometry and exact plane checks.

Uses no code from the proposal or certificate checker. Read pins and
clock constants from the text of the frozen plan.
"""
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D, getcontext, ROUND_CEILING, ROUND_FLOOR
from itertools import combinations, product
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
    for first, other in [(2092, 2377), (2173, 2460)]:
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
        # Post hoc challenge only. These labels never enter the fits.
        positive = [{link[k] for link in kept_links if D(focal[link[k]]) == 1} for k in (0, 1)]
        yield first, pairs, matched, positive


def screen(pairs, b, q):
    # Given a candidate gap, map in reverse through both receivers'
    # cone inequalities. Use physical milliseconds at both ends.
    print('separation lower', '%.8f' % max((abs(a-b-q*c)-HALF*(1+q))*D('1.495') for _, a, c in pairs))
    for width in (1, 2):
        bad = []
        for (i, (l, a, c)), (j, (m, f, g)) in combinations(enumerate(pairs), 2):
            both = []
            for delta, r in ((f-a, 1), (g-c, q)):
                limits = [r*(delta+shift)*D(1500+v)/D(1500-v)
                          for shift, v in product((-width, width), (-5, 5))]
                both.append((min(limits), max(limits)))
            gap = max(u for u, _ in both)-min(v for _, v in both)
            if gap > 0:
                bad.append((gap, i, j, l, m))
        left = sum(any(row != l and row != m for _, _, _, l, m in bad)
                   for row in {x[0] for x in pairs})
        print('width', width, 'conflicts', len(bad), 'after deletions', left,
              'largest', ('%.9f' % max(bad)[0], max(bad)[1:]) if bad else '-')


def de_boor(knots, t):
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


def check_paths(root, pairs, clock, w):
    h = w['step_ms']
    scale = D(10**7)    # source data in metres
    ranges = []
    for side, times in enumerate(zip(*(pair[1:] for pair in pairs))):
        lo = int((min(times)-HALF)//100)-1
        hi = int(((max(times)+HALF)/100).to_integral_value(rounding=ROUND_CEILING))+1
        ranges.append((lo, hi))
    j0 = min(int((b+q*lo*100)//h) for (lo, _), (b, q) in zip(ranges, clock))
    tracks = [[tuple(D(v)/scale for v in pt) for pt in row] for row in w['controls_tenth_um']]
    for side, ((lo, hi), (b, q), tr) in enumerate(zip(ranges, clock, tracks)):
        key = 'ab'[side]
        raw = loadmat(root/f'sw15_090{key}prh10.mat', variable_names=['fs', 'p'])
        assert raw['fs'].item() == 10
        pressure = raw['p'].reshape(-1)
        error = max(abs(de_boor(tr, (b+q*k*100)/h-j0)[2]-D.from_float(float(pressure[k])))
                    for k in range(lo, hi+1))
        assert error <= 1 and min(pt[2] for pt in tr) > 0
        deriv = tr
        peaks = []
        for _ in range(2):
            deriv = [tuple(x*1000/h for x in sub(v, u)) for u, v in zip(deriv, deriv[1:])]
            peaks.append(max(map(norm, deriv)))
        assert peaks[0] <= 5 and peaks[1] <= 2
        print(key, hi-lo+1, 'pressure speed acceleration', *(f'{v:.8f}' for v in [error]+peaks))
    d = max(norm(sub(a, b)) for a, b in zip(*tracks, strict=True))
    assert d <= w['limit_m'] == 20
    print('receiver separation bound', f'{d:.8f}')
    return tracks, j0


def independent_plane(w, j0, side, start, end, s, t):
    # Integer test for the perpendicular bisector across every covered interval.
    lo = int(start//w['step_ms'])-j0
    hi = int(end//w['step_ms'])-j0+4
    scale = 10000
    assert 0 <= lo < hi <= len(w['controls_tenth_um'][side])
    for pos in w['controls_tenth_um'][side][lo:hi]:
        if sum((x-y)*(2*z-scale*(x+y)) for x, y, z in zip(s, t, pos)) != 0:
            return False
    return True


def check_assignments(pairs, w, clock, tracks, j0):
    row0, h = w['first'], w['step_ms']
    sources = w['direct_mm']
    assert norm(tuple(D(x) for x in sub(*sources))) >= 50000

    window = [b+q*(t+delta) for line, a, c in pairs if line in [row0+2, row0+3]
              for (b, q), t in zip(clock, (a, c)) for delta in (-HALF, HALF)]
    assert all(independent_plane(w, j0, s, min(window), max(window), *sources) for s in range(2))
    print('continuous equal-distance window ms', f'{max(window)-min(window):.9f}')
    tests = ['ABAB', 'ABBA', 'single']
    if 'third_mm' in w:
        sources = sources+[w['third_mm']]
        assert all(norm(tuple(D(x) for x in sub(a, c))) >= 50000 for a, c in combinations(sources, 2))
        tests += ['ABAB+C', 'ABBA+C']
        five = [(a, c) for line, a, c in pairs if line == 2184]
        assert len(five) == 5
        row = [b+q*(t+delta) for pair in five for t, (b, q) in zip(pair, clock) for delta in (-HALF, HALF)]
        assert all(independent_plane(w, j0, s, min(row), max(row), sources[0], sources[2]) for s in range(2))
        print('third window ms', f'{max(row)-min(row):.9f}')
    assert all(0 < r[2] <= 1_000_000 for r in sources+[w['single_mm']])
    spans = defaultdict(list)
    for line, a, c in pairs:
        spans[line].append((a, c))
    stored = []
    for case in tests:
        labels = {line: int(line in w['use_B']) for line in spans}
        if case.startswith('ABBA'):
            labels[row0+2] = 1
            labels[row0+3] = 0
        if case.endswith('+C'):
            assert labels[2184] == 0
            labels[2184] = 2
        if case != 'single':
            assert ''.join('AB'[labels[line]] for line in range(row0, row0+4)) == case[:4]
            for l, m in combinations(labels, 2):
                if labels[l] == labels[m]:
                    assert any(max(spans[l][0][k], spans[m][0][k]) >= min(spans[l][-1][k], spans[m][-1][k])
                               for k in range(2))
        times, rows, errors = [], defaultdict(list), []
        for i, (line, a, c) in enumerate(pairs):
            endpoints, choices = [], []
            for s, ((b, q), t, tr) in enumerate(zip(clock, (a, c), tracks)):
                direct = sources[labels[line]]
                x, y, z = w['single_mm']
                mirror = [x, y, -z if i in w['returns'][s] else z]
                assert independent_plane(w, j0, s, b+q*(t-HALF), b+q*(t+HALF), direct, mirror)
                src = tuple(D(v)/1000 for v in (mirror if case == 'single' else direct))
                choices.append((t, b, q, src, tr))
                limits = []
                for delta in (-HALF, HALF):
                    u = b+q*(t+delta)
                    distance = norm(sub(de_boor(tr, u/h-j0), src))
                    nm = (distance*10**9).to_integral_value(rounding=ROUND_FLOOR)+(delta > 0)
                    limits.append(D('1.5')*u-nm/D(10**9))
                endpoints.append(limits)
            lo, hi = max(x[0] for x in endpoints), min(x[1] for x in endpoints)
            e = ((lo+hi)/2).quantize(D('0.000000001'))
            assert lo < e < hi
            times.append(e)
            rows[line].append(e)
            # Arrival as the fixed point of travel time (contraction <= 1/300).
            for t, b, q, src, tr in choices:
                u = b+q*t
                for _ in range(10):
                    dist = norm(sub(de_boor(tr, u/h-j0), src))
                    new = (e+dist)/D('1.5')
                    if abs(new-u) < D('1e-15'):
                        break
                    u = new
                else:
                    raise AssertionError('Arrival failed to converge')
                assert 0 < dist < 2000
                errors.append(abs((new-b)/q-t))
                assert errors[-1] < HALF
        assert len(set(times)) == len(pairs)
        if case != 'single':
            for seq in rows.values():
                assert seq == sorted(seq)
            for l, m in combinations(rows, 2):
                if labels[l] == labels[m]:
                    assert rows[l][-1] < rows[m][0] or rows[m][-1] < rows[l][0]
        if case == 'ABAB':
            stored = times
        else:
            assert times == stored
        order = sorted(times)
        print(case, 'max error ms', f'{max(errors):.9f}', 'shortest gap ms',
              f'{min((y-x)/D("1.5") for x, y in zip(order, order[1:])):.9f}',
              'same emissions as ABAB', sum(a == b for a, b in zip(times, stored)))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    root = Path(sys.argv[1])
    clock = pin(root)
    for first, pairs, matched, positive in parse(root):
        print('sample', first, matched, len(pairs), len({x[0] for x in pairs}))
        screen(pairs, *clock[1])
        w = json.loads((HERE/f'{first}.json').read_text())
        controls, k = check_paths(root, pairs, clock, w)
        check_assignments(pairs, w, clock, controls, k)

        if first == 2173:
            print('post hoc third-source extension, new tracks')
            w = json.loads((HERE/'2173-third.json').read_text())
            controls, k = check_paths(root, pairs, clock, w)
            check_assignments(pairs, w, clock, controls, k)
        focal_a, focal_b = positive
        print('post hoc Focal=1 links a b', len(focal_a), len(focal_b))
        if first == 2173:
            assert {2177, 2191}.issubset(focal_a)
            assert 2177 not in w['use_B'] and 2191 in w['use_B']
            print('different emitters on two Focal=1 lines', 2177, 2191)
