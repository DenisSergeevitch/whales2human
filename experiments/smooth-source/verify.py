"""Check exact controls, marked arrivals and fixed-ray conflicts. mm and ms."""
import json
import sys
from fractions import Fraction as F
from itertools import combinations
from math import ceil, floor, isqrt
from pathlib import Path

from sample import samples, MU

C = 1500
NM = 10**6  # nanometres per mm


def upper(x):
    return f'{ceil(x*10**6)/10**6:.6f}'


def root_up(x):
    n = isqrt(floor(x*10**12))
    return upper(F(n + (n*n < x*10**12), 10**6))


def position(points, index, u):
    """A cardinal cubic piece, including either end."""
    assert 0 <= u <= 1 and 0 <= index <= len(points)-4
    w = ((1-u)**3, 4-6*u*u+3*u**3, 1+3*u+3*u*u-3*u**3, u**3)
    return tuple(sum(a*z for a, z in zip(w, v))/6
                 for v in zip(*points[index:index+4]))


def motion(points, step, v, a):
    assert all(x > 0 and z >= 1 for x, z in points)
    delta = [(x-u, y-w) for (x, y), (u, w) in zip(points[1:], points)]
    d2 = [(x-u, y-w) for (x, y), (u, w) in zip(delta[1:], delta)]
    speed2 = max(x*x+y*y for x, y in delta) / step**2
    accel2 = 10**6 * max(x*x+y*y for x, y in d2) / step**4
    assert speed2 <= v*v and accel2 <= a*a, 'continuous bounds'
    return speed2, accel2


def signed(x, distance2):
    """Sign of x - sqrt(distance2)."""
    if x < 0:
        return -1
    return (x*x > distance2) - (x*x < distance2)


class Receiver:
    def __init__(self, p, w, side, v, a):
        self.step = h = w['step_ms']
        self.offset = p.offset[side]
        self.s = w['source_mm']
        self.t = [pair[side][0] for pair in p.marks]
        rays = w['returns'][side]
        assert all(type(i) == int and 0 <= i < len(self.t) for i in rays)
        assert sorted(set(rays)) == rays
        self.reflected = set(rays)
        base, depth = p.pressure[side]
        self.j0 = base*100//h
        j1 = (base+len(depth)-1)*100//h + 3
        controls = w['controls_tenth_mm'][side]
        assert len(controls) == j1-self.j0+1
        assert all(len(row) == 2 and all(type(y) == int for y in row) for row in controls)
        self.points = [(F(x, 10), F(z, 10)) for x, z in controls]
        self.speed2, self.accel2 = motion(self.points, h, v, a)
        self.pressure_error = max(abs(self.at(F(k*100))[1]-z) for k, z in enumerate(depth, base))
        assert self.pressure_error <= 1000, 'pressure'
        self.min_radius = min(x for x, z in self.points)  # diagnostic for #3389

    def at(self, t):
        k = t // self.step
        return position(self.points, k-self.j0, t/self.step-k)

    def terms(self, i, t):
        r, z = self.at(t)
        h = 1 if i in self.reflected else -1
        return C*(t-self.offset), r*r+(self.s+h*z)**2

    def inside(self, i, sign):
        """Bound F(t±µ) toward the inside using a 1 nm enclosure of distance."""
        total, d2 = self.terms(i, self.t[i]+sign*MU)
        low = isqrt(floor(d2*NM**2))
        return total - F(low + (sign == 1), NM)

    def arrival(self, i, emit):
        t = self.t[i]
        lo, hi = t-MU, t+MU

        def check(x):
            total, d2 = self.terms(i, x)
            return signed(total-emit, d2)

        assert check(lo) < 0 < check(hi), 'emission outside strict bracket'
        while hi-lo >= F(1, 10**6):
            mid = (lo+hi)/2
            if check(mid) < 0:
                lo = mid
            else:
                hi = mid
        d_lo = C*(lo-self.offset)-emit
        d_hi = C*(hi-self.offset)-emit
        assert 0 < d_lo <= d_hi <= 2_000_000, 'range'
        return max(abs(lo-t), abs(hi-t)), d_lo, d_hi


def emissions(receivers):
    used = set()
    for i in range(len(receivers[0].t)):
        left = max(r.inside(i, -1) for r in receivers)
        right = min(r.inside(i, 1) for r in receivers)
        e = F(round((left+right)*NM/2), NM)
        assert left < e < right and e not in used, 'empty or repeated midpoint'
        used.add(e)
        yield e


def certify(p, w, v, a):
    assert w['first'] == p.first
    assert type(w['step_ms']) == int and w['step_ms'] in (250, 500)
    assert type(w['source_mm']) == int and 0 < w['source_mm'] <= 1_000_000
    assert len(w['returns']) == len(w['controls_tenth_mm']) == 2
    rec = [Receiver(p, w, j, v, a) for j in range(2)]
    emit = list(emissions(rec))
    checks = [r.arrival(i, u) for i, u in enumerate(emit) for r in rec]
    order = sorted(range(len(emit)), key=emit.__getitem__)
    gap, i, j = min(((emit[b]-emit[a])/C, a, b) for a, b in zip(order, order[1:]))
    assert len(emit) == len(p.marks) and gap > 0
    low = min(t[1] for t in checks)/1000
    high = max(t[2] for t in checks)/1000
    print('budget', v, a, 'checked', len(emit), 'H_ms', w['step_ms'], 'source_m',
          w['source_mm']/1000, 'returns_A_B', *(len(r.reflected) for r in rec))
    print('peak_speed_m_s', *(root_up(r.speed2) for r in rec),
          'peak_accel_m_s2', *(root_up(r.accel2) for r in rec))
    print('pressure_error_m', *(upper(r.pressure_error/1000) for r in rec),
          'time_error_ms', upper(max(t[0] for t in checks)))
    print('range_m', f'{floor(low*10**6)/10**6:.6f}', upper(high), 'all_time_radius_floor_m',
          floor(min(r.min_radius for r in rec)/1000))
    print('gap_ms', f'{float(gap):.9f}', 'pair_indices', i, j,
          'A_line_ordinal', p.marks[i][0][1:], p.marks[j][0][1:])


def control(marks, v):
    """All unordered pairs, retaining the first strict maximum in index order."""
    count, largest, where = 0, F(0), ()
    for i, j in combinations(range(len(marks)), 2):
        da, db = (z[0]-x[0] for x, z in zip(marks[i], marks[j]))
        excess = abs(da-db) - 4*MU - F(v, C)*(abs(da)+abs(db)+4*MU)
        if excess > 0:
            count += 1
            if excess > largest:
                largest = excess
                where = (i, j, marks[i][0][1], marks[j][0][1])
    return count, largest, where


def main(directory):
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    for p in samples(directory):
        n = len(p.marks)
        print('sample', p.first, 'pool', p.pool, 'unique', p.matched, 'kept', n,
              'pressure', *(len(z) for k, z in p.pressure), 'offset_ms', float(p.offset[1]))
        for v in (5, 10):
            count, largest, where = control(p.marks, v)
            print('fixed_ray', v, 'violations', count, '/', n*(n-1)//2,
                  'max_excess_ms', f'{float(largest):.9f}', 'indices_A_lines', where)
        for r in ([3] if p.first == 2092 else [15, 14]):
            witness = Path(__file__).with_name(f'{p.first}-{r}.json')
            w = json.loads(witness.read_text(encoding='utf-8'))
            assert sum(map(len, w['returns'])) == r
            for v, a in ((5, 2), (10, 10)):
                certify(p, w, v, a)


if __name__ == '__main__':
    main(sys.argv[1])
