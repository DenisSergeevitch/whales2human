"""Outer drift envelopes for the connected #3201 variable-range model."""
import csv
from fractions import Fraction as F
from hashlib import sha256
from heapq import heappop, heappush
from math import hypot, isqrt, lcm
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
REV = 'c0409f51716c059dd8ad7ec97bed8a162067aedd'
C = 1500


def original(name, digest):
    path = HERE / name
    raw = path.read_bytes() if path.exists() else subprocess.check_output(
        ['git', 'show', REV + ':experiments/' + name], cwd=HERE)
    assert sha256(raw).hexdigest() == digest
    return raw


def intervals(data, left, right):
    """Integer outer boxes in H. At a fixed offset each end is <1 unit loose."""
    sets = []
    for lag, sign, gap, own, error in data:
        low, high = sorted((sign * (lag - left), sign * (lag - right)))
        choices = []
        for extra in (0, 2 * own):
            x = max(gap, low + extra - error)
            y = high + extra + error
            if y >= gap:
                choices.append((isqrt(x*x-gap*gap), 1+isqrt(y*y-gap*gap), extra, x, y))
        assert choices
        sets.append(choices)
    return sets


def cover(data, a, b):
    # A shortest covering interval may be shifted right to an upper endpoint.
    sets = intervals(data, a, b)
    stop = min(max(c[1] for c in group) for group in sets)
    answer = None
    for start in {c[1] for group in sets for c in group if c[1] <= stop}:
        select = [min((max(start, c[0]), c) for c in group if c[1] >= start) for group in sets]
        size = max(h for h, _ in select) - start
        if answer is None or size < answer[0]:
            answer = size, select
    return answer


def solve(rows):
    # Exact integer coordinates, leaving at least 64 extra bits for bisection.
    scale = lcm(*(x.denominator for row in rows for x in row)) << 64
    data = [(int(l*scale), s, int(d*scale), int(h*scale), int(w*scale)) for l,s,d,h,w in rows]
    left = max(l+d-2*h-w for l,s,d,h,w in data if s == -1)
    right = min(l-d+2*h+w for l,s,d,h,w in data if s == 1)
    assert left <= right
    cells = [(cover(data, left, right)[0], left, right)]
    upper = None
    while upper is None or (upper - cells[0][0])*10000 > scale:
        _, a, b = heappop(cells)
        mid = (a + b) // 2
        span, choices = cover(data, mid, mid)
        # At a point offset clamp to the exact intervals. Each point moves
        # at most one unit, hence two extra units bound the achievable span.
        if upper is None or span + 2 < upper:
            upper, chosen, offset = span+2, choices, mid
        assert a < mid < b
        for lo, hi in ((a, mid), (mid, b)):
            heappush(cells, (cover(data, lo, hi)[0], lo, hi))
    witness = []
    for (lag, sign, gap, _, error), (h, (_, _, extra, x, y)) in zip(data, chosen):
        h2 = min(max(h*h, x*x - gap*gap), y*y - gap*gap)
        assert max(0, h-1)**2 <= h2 <= (h+1)**2
        horizontal = (h2/scale**2)**.5
        residual = (lag-offset)/scale - sign*(hypot(horizontal, gap/scale) - extra/scale)
        assert abs(residual) <= error/scale + 1e-9
        witness.append(horizontal)
    assert max(witness) - min(witness) <= upper/scale + 1e-9
    # Certify exact zero if squared intervals for the chosen paths intersect.
    if max(c[3]**2 - r[2]**2 for (_, c), r in zip(choices, data)) <= min(
            c[4]**2 - r[2]**2 for (_, c), r in zip(choices, data)):
        upper = 0
    assert 0 <= cells[0][0] <= upper
    return F(cells[0][0], scale), F(upper, scale), left/scale/C, right/scale/C


def replay(root, ledger):
    # Reuse our own local reconstruction of the public roster and depths.
    path = HERE / 'id-bandcopy-jointpath.py'
    assert sha256(path.read_bytes()).hexdigest() == 'c4a70d2a63eb7f65073506ce6d7759e665c198fd6f4fd795960a4d559135540c'
    code = runpy.run_path(str(path))
    keys, depths = code['inputs'](root, ledger)
    baseline = original('id-bandnull-jointpath.csv',
                        'ecae7066c3e74a8ef3ac978a7ef67e0e29589e1966ce0cd7d66f5ba531626cf9')
    ref = {(int(r['first_A']),r['roles']): r for r in csv.DictReader(baseline.decode().splitlines())}
    runs = []
    for p, q in keys['switches']:
        if not runs or runs[-1][-1] != p:
            runs.append([p])
        runs[-1].append(q)
    assert list(map(len, runs)) == [2, 8, 10, 3]
    results, memory = [], {}
    for ppm, mode in [(0,'zero'), (100,'relative'), (200,'relative'), (100,'per_mark'), (200,'per_mark')]:
        for run in runs[1:]:
            starts = keys['start']
            middle = [(starts[i]+starts[j])/2 for i,j in zip(run[0],run[-1])]
            distances = [[F(abs(starts[i]-m)) for i,m in zip(pair,middle)] for pair in run]
            windows = [F(1,1000)+F(ppm,1000000)*(sum(v) if mode=='per_mark' else max(v))
                       for v in distances]
            for label in ('listed','reversed'):
                key = (run[0][0], label)
                model = code['terms'](run, label == 'reversed', keys, depths)
                data = [(l-C*F(keys['anchor']), s, d, h, C*w) for (l,d,s,h),w in zip(model,windows)]
                lower, upper, left, right = solve(data)
                if ppm == 0:
                    old = ref[key]
                    assert lower <= F(old['span_upper_m']) and upper >= F(old['span_lower_m'])
                    for x, col in [(left,'lower_s'),(right,'upper_s')]:
                        assert abs(x + float(keys['anchor']) - float(old[col])) < 1e-9
                for widths, previous_upper in memory.get(key, []):
                    if all(w >= v for w,v in zip(windows, widths)):
                        assert lower <= previous_upper
                memory.setdefault(key, []).append((windows, upper))
                results.append(dict(events=len(run), roles=label, mode=mode, ppm=ppm,
                                    max_lag_allowance_ms=round(float(max(windows)*1000), 9),
                                    lower_m=int(lower*1000000)/1000000,
                                    upper_m=-((-upper*1000000)//1)/1000000))
    with (HERE/'id-bandcopy-jointpath-drift.csv').open('w', newline='') as f:
        out = csv.DictWriter(f, fieldnames=results[0], lineterminator='\n')
        out.writeheader()
        out.writerows(results)


if __name__ == '__main__':
    replay(Path(sys.argv[1]), Path(sys.argv[2]))
