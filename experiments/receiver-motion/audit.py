"""Independent verifier in rational nanometers and ms, fixed-depth witnesses."""
from bisect import bisect_right
from fractions import Fraction as Q
from itertools import pairwise
from pathlib import Path
from math import sqrt, floor, ceil
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from marks import S, raw, sample
from pressure import read_depth


def line(x, y):
    assert len(x) == len(y) and min(y) > 0 and list(x) == sorted(set(x))

    def value(t):
        i = bisect_right(x, t)
        if i == 0 or i == len(x):
            return Q(y[0 if i == 0 else -1])
        a, b = x[i-1], x[i]
        return Q((t-a)*y[i]+(b-t)*y[i-1], b-a)
    return value


def verify(data, pressure, w):
    assert w['fixed'] is True and w['depth_adjust_um'] == [] and w['near'] is True
    first = w['start']
    C, V, mu, error = (1450, 20, Q(1), 5) if w['stress'] else (1500, 10, Q(1, 2), 1)
    C *= 10**6
    V *= 10**6
    src, emissions = w['source_um']*1000, w['emission_nm']
    assert type(src) is int and 0 < src <= 1000*10**9
    assert all(type(e) is int for e in emissions)
    pts = [(Q(x, S), Q(y, S)) for _, seq in sorted(data[first].items()) for x, y in seq]
    assert len(pts) == len(emissions) == len(set(emissions)) == (156 if first == 2092 else 226)
    gaps = [Q(b-a, C) for a, b in pairwise(sorted(emissions))]
    lag = [b-a for a,b in pts]
    center = (min(lag)+max(lag))/2
    print(first, 'stress', w['stress'], 's_m', src/1e9, 'clock_ms', float(center),
          'emissions', len(pts), 'min_gap_ms', f'{float(min(gaps)):.8f}')
    for k in (0, 1):
        b = center if k else 0
        t = [p[k] for p in pts]
        a0 = floor((min(t)-mu)/100)
        a1 = ceil((max(t)+mu)/100)
        assert 30 < a0 <= a1 < min(len(pressure[k]), (368510, 324230)[k])
        times = [100*j for j in range(a0, a1+1)]
        depth = [Q(float(pressure[k][j])) for j in range(a0,a1+1)]
        mm = [max(1, round(z*1000)) for z in depth]
        correction = max(abs(v-z*1000) for v,z in zip(mm,depth))
        assert correction <= error*1000
        height = line(times, [v*10**6 for v in mm])
        radii, rays = w['radius_um'][k], w['ray'][k]
        assert len(radii) == len(rays) == len(pts)
        assert all(type(r) is int and r > 0 for r in radii)
        assert all(type(h) is int and h in (0,1) for h in rays)
        radius = line(*zip(*sorted((u,r*1000) for u,r in zip(t,radii))))
        nodes = sorted(set(times+t))
        positions = [(x, radius(x), height(x)) for x in nodes]
        ds = [((h-g)/(y-x),(s-r)/(y-x)) for (x,r,g),(y,s,h) in pairwise(positions)]
        peak = max(v*v+u*u for v,u in ds)
        assert peak <= V*V
        # Supplemental check of the largest change of velocity at one knot.
        jump = max((v-y)**2+(u-x)**2 for (u,v),(x,y) in pairwise(ds))
        shift, ranges = [], []
        for start, ray, emit in zip(t,rays,emissions):
            def reached(y):
                extent = C*(y-b)-emit
                return extent > 0 and extent**2 >= (
                    radius(y)**2 + (src+(2*ray-1)*height(y))**2)
            x, y = start-mu, start+mu
            assert not reached(x) and reached(y)
            for _ in range(30):
                mid = (x+y)/2
                if reached(mid):
                    y = mid
                else:
                    x = mid
            assert start-mu < x < y < start+mu
            assert 0 < C*(x-b)-emit < C*(y-b)-emit <= 2000*10**9
            ranges.append((C*(x-b)-emit, C*(y-b)-emit))
            shift.append(max(abs(y-start), abs(x-start)))
        print('AB'[k], 'knots', len(mm), 'reflected', sum(rays),
              f'pressure_mm {float(correction):.6f} speed_mps {sqrt(peak)/1e6:.7f}',
              f'jump_mps {sqrt(jump)/1e6:.6f} shift_ms {float(max(shift)):.8f}',
              'range_m', floor(min(lo for lo,hi in ranges)/10**6)/1000,
              ceil(max(hi for lo,hi in ranges)/10**6)/1000)


if __name__ == '__main__':
    data = dict(sample(raw(sys.argv[1])))
    p = read_depth(sys.argv[1])
    for a in [2092, 2173]:
        for mode in ['primary', 'stress']:
            path = Path(__file__).with_name(f'{a}_{mode}_fixed.json')
            case = json.loads(path.read_text())
            assert case['start'] == a and case['stress'] == (mode == 'stress')
            verify(data, p, case)
