"""Physical-time certificate. Adapts #3379 b92e369b for one affine map. mm and ms."""
import json
import sys
from fractions import Fraction as F
from math import ceil, floor, isqrt
from pathlib import Path
from calibration import calibrate, estimate, streams
from bounds import summary, fixed_distance, intersect, intervals, marks, TICKS, L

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
    def __init__(self, p, w, side, clock):
        self.step = h = w['step_ms']
        self.origin, self.rate = clock if side else (F(0), F(1))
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
        self.speed2, self.accel2 = motion(self.points, self.rate*h, 5, 2)
        self.pressure_error = max(abs(self.at(F(k*100))[1]-z) for k, z in enumerate(depth, base))
        assert self.pressure_error <= 1000, 'pressure'
        self.start = self.origin + self.rate*base*100
        self.end = self.origin + self.rate*(base+len(depth)-1)*100

    def at(self, t):
        k = t // self.step
        return position(self.points, k-self.j0, t/self.step-k)

    def jet(self, physical):
        """Position and derivative per physical millisecond."""
        t = (physical-self.origin)/self.rate
        k = t // self.step
        i, u = k-self.j0, t/self.step-k
        weights = ((1-u)**2/2, F(1,2)+u-u*u, u*u/2)
        vel = tuple(sum(w*(b-a) for a, b, w in zip(z, z[1:], weights))/(self.step*self.rate)
                    for z in zip(*self.points[i:i+4]))
        return self.at(t), vel

    def terms(self, i, t):
        r, z = self.at(t)
        h = 1 if i in self.reflected else -1
        return C*(self.origin+self.rate*t), r*r+(self.s+h*z)**2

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
        d_lo = C*(self.origin+self.rate*lo)-emit
        d_hi = C*(self.origin+self.rate*hi)-emit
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


def separation(rec, n):
    """Whole common span. Check the Bézier hull on every joint piece."""
    assert type(n) == int and n > 0
    c, s = F(n*n-1, n*n+1), F(2*n, n*n+1)
    lo = min(r.origin+r.rate*(min(r.t)-MU) for r in rec)
    hi = max(r.origin+r.rate*(max(r.t)+MU) for r in rec)
    grid = {lo, hi}
    for r in rec:
        assert r.start <= lo < hi <= r.end, 'short trajectory'
        for i in range(len(r.points)-3):
            t = r.origin+r.rate*(r.j0+i)*r.step
            if lo < t < hi:
                grid.add(t)

    def relative(t):
        return tuple((x-c*u, -s*u, y-v) for (x, y), (u, v)
                     in zip(rec[0].jet(t), rec[1].jet(t)))

    grid = sorted(grid)
    peak2 = F(0)
    left, v0 = relative(lo)
    for a, b in zip(grid, grid[1:]):
        right, v1 = relative(b)
        for point, velocity, delta in ((left, v0, b-a), (right, v1, a-b)):
            peak2 = max(peak2, sum(x*x for x in point),
                        sum((x+delta*v/3)**2 for x, v in zip(point, velocity)))
        left, v0 = right, v1
    assert peak2 <= 20000**2, 'joint separation'
    return peak2, len(grid)-1


def disjoint(rec):
    # A negative gap beyond 2 nm is disjoint even for the outer endpoints.
    gaps = [min(r.inside(i, 1) for r in rec) - max(r.inside(i, -1) for r in rec)
            for i in range(len(rec[0].t))]
    assert all(x > 0 or x < -F(2, NM) for x in gaps)
    return sum(x < 0 for x in gaps)


def certify(p, w, clock, sensitivity=False):
    assert w['first'] == p.first
    assert type(w['step_ms']) == int and w['step_ms'] in (250, 500)
    assert type(w['source_mm']) == int and 0 < w['source_mm'] <= 1_000_000
    assert len(w['returns']) == len(w['controls_tenth_mm']) == 2
    rec = [Receiver(p, w, j, clock) for j in range(2)]
    peak, pieces = separation(rec, w['bearing_den'])
    if sensitivity:
        errors = disjoint(rec)
        if errors:
            return errors, None
    emit = list(emissions(rec))
    checks = [r.arrival(i, u) for i, u in enumerate(emit) for r in rec]
    order = sorted(range(len(emit)), key=emit.__getitem__)
    gap, i, j = min(((emit[b]-emit[a])/C, a, b) for a, b in zip(order, order[1:]))
    assert len(emit) == len(p.marks) and gap > 0
    low = min(t[1] for t in checks)/1000
    high = max(t[2] for t in checks)/1000
    if sensitivity:
        return 0, max(t[0] for t in checks)
    print('checked', len(emit), 'H_ms', w['step_ms'], 'source_m', w['source_mm']/1000,
          'returns_A_B', *(len(r.reflected) for r in rec))
    print('joint pieces', pieces, 'separation upper m', root_up(peak/10**6))
    print('speed_m_s', *(root_up(r.speed2) for r in rec),
          'accel_m_s2', *(root_up(r.accel2) for r in rec))
    print('pressure_error_m', *(upper(r.pressure_error/1000) for r in rec),
          'local_time_error_ms', upper(max(t[0] for t in checks)))
    print('range_m', f'{floor(low*10**6)/10**6:.6f}', upper(high))
    print('min_gap_ms', f'{float(gap):.9f}', 'pair_indices', i, j,
          'A_line_ordinal', p.marks[i][0][1:], p.marks[j][0][1:])


def stress(p, w, clock, deleted):
    """Post hoc. Keep local paths and ray labels, allow emission times to change."""
    cache = {alt: certify(p, w, alt, sensitivity=True) for alt in set(deleted)}
    counts = [cache[t][0] for t in deleted]
    failed = [n for n in counts if n]
    errors = [x for n, x in cache.values() if n == 0]
    diff = max(abs(b-clock[0]+(q-clock[1])*pair[1][0])
               for b, q in cache for pair in p.marks)
    print('max registration shift at B marks ms', upper(diff))
    print('passing block deletions', counts.count(0), '/', len(counts),
          'distinct maps passing', len(errors), '/', len(cache),
          'max local error ms', upper(max(errors)) if errors else '-')
    if failed:
        print('disjoint pairs per failed deletion, min max', min(failed), max(failed))


def by_group(cases, votes, paths):
    """Post hoc. Neighboring votes less than one hour apart stay together."""
    groups = []
    for row in sorted(votes):
        if not groups or row[0]-groups[-1][-1][0] >= 3600000:
            groups.append([])
        groups[-1].append(row)
    for removed in groups:
        kept = [v for v in votes if v not in removed]
        b, q, n = estimate(kept)
        lo, hi, _, _ = intersect(intervals(list(marks(cases, q)), q, 20000))
        margin = min(b-lo, hi-b)
        assert abs(margin) > F(1, L*TICKS)
        counts = [disjoint([Receiver(p, w, j, (b, q)) for j in range(2)]) for p, w in paths]
        print('removed blocks', len(removed), 'edges', sum(x[2] for x in removed),
              'long pairs left', n, 'ppm', f'{float((q-1)*10**6):.9f}',
              '20m screen margin ms', f'{float(margin):.9f}', 'disjoint', *counts)


def main(directory, report):
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    cases = list(samples(directory))
    clock, deleted, votes = calibrate(streams(Path(directory)/'clall.txt'))
    with open(report, 'x', encoding='utf-8') as f:
        summary(cases, clock, f)
    if clock is None:
        print('No supported clock')
        return
    paths = []
    for p in cases:
        print('sample', p.first, 'pool', p.pool, 'unique', p.matched, 'kept', len(p.marks),
              'pressure', *(len(z) for k, z in p.pressure))
        path = Path(__file__).with_name(f'{p.first}.json')
        w = json.loads(path.read_text())
        paths.append((p, w))
        certify(p, w, clock)
    print('post hoc sensitivity')
    for p, w in paths:
        print('sample', p.first)
        fixed_distance(p, clock)
        stress(p, w, clock, deleted)
    print('post hoc second witness')
    alt = json.loads(Path(__file__).with_name('2173-alt.json').read_text())
    certify(cases[1], alt, clock)
    stress(cases[1], alt, clock, deleted)
    print('post hoc group deletions, interval counts in order 2092 2173 2173-alt')
    by_group(cases, votes, paths+[(cases[1], alt)])


if __name__ == '__main__':
    main(*sys.argv[1:])
