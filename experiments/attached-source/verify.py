"""Attached and free point verification. Distances in mm, physical times in ms."""
import json
import sys
from fractions import Fraction as F
from math import ceil, floor, isqrt
from pathlib import Path

from geometry import choose, grid
from sample import C, V, MU, CLOCK, selected

N = 10**6  # nm per mm


def enclosure(distance2):
    a = isqrt(floor(distance2*N*N))
    return F(a, N), F(a+1, N)


def upper(x):
    return f'{ceil(1000*x)/10**6:.6f}'  # mm to m


def spacing_certified(rows, lower, depth=8):
    """Cubic Bézier controls, common scale. Verify projection on midpoint."""
    def combine(*weights):
        return tuple(sum(a*b for a, b in zip(col, weights)) for col in zip(*rows))

    mid = combine(1, 3, 3, 1)
    length = sum(x*x for x in mid)
    if length < 64*lower**2:
        return False
    for row in rows:
        dot = sum(x*y for x, y in zip(mid, row))
        if dot < 0 or dot*dot < lower**2*length:
            break
    else:
        return True
    if depth <= 0:
        return False
    left = [combine(8), combine(4, 4), combine(2, 4, 2), mid]
    right = [mid, combine(0, 2, 4, 2), combine(0, 0, 4, 4), combine(0, 0, 0, 8)]
    return all(spacing_certified(group, 8*lower, depth-1) for group in (left, right))


def bezier(rows):
    p, q, r, s = rows
    return [tuple(sum(x*y for x, y in zip(col, weights)) for col in zip(p, q, r, s))
            for weights in ((1, 4, 1, 0), (0, 4, 2, 0), (0, 2, 4, 0), (0, 1, 4, 1))]


class Tracks:
    def __init__(self, p, w, clock=CLOCK):
        self.h = h = w['step']
        assert type(h) is int and h in (250, 100, 50)
        self.start, last = grid(p, h, clock)
        data = w['controls_um']
        assert len(data) == last-self.start+1
        dims = len(data[0])
        assert dims in (3, 4)
        assert all(len(row) == dims and all(type(u) is int for u in row) for row in data)
        if dims == 3:
            data = [[x, 0, a, b] for x, a, b in data]
        assert all(za > 0 and zb > 0 for x, y, za, zb in data)
        self.data = data
        self.floor = min(F(2*x, 1000) for x, y, za, zb in data)
        relative = [(2*x, 2*y, zb-za) for x, y, za, zb in data]
        if dims == 4:
            assert all(spacing_certified(bezier(relative[i:i+4]), 6*4000000)
                       for i in range(len(relative)-3)), 'lower spacing'
            self.floor = F(4000)
        self.d = F(w['offset_um'], 1000)
        assert self.floor > 0 and self.d > 0
        span2 = max((2*x)**2+(2*y)**2+(za-zb)**2 for x, y, za, zb in data)
        assert span2 <= (20*10**6)**2, 'receiver separation'
        self.separation = enclosure(F(span2, 10**6))[1]
        velocity, acceleration, errors = [], [], []
        for side, ((k, z), (b, q)) in enumerate(zip(p.pressure, clock)):
            diff = [(row[0], row[1], row[side+2]) for row in data]
            for order, output in ((1, velocity), (2, acceleration)):
                diff = [tuple(t-s for s, t in zip(a, b)) for a, b in zip(diff, diff[1:])]
                length2 = max(x*x+y*y+z*z for x, y, z in diff)
                output.append(F(length2, 10**12)*F(1000, h)**(2*order))
            errors.append(max(abs(self.at(b+q*j*100, side)[2]-d) for j, d in enumerate(z, k)))
        assert max(velocity) <= V**2 and max(acceleration) <= 2**2, 'motion'
        assert max(errors) <= 1000, 'pressure'
        self.error = max(errors)
        self.velocity = enclosure(max(velocity))[1]
        self.acceleration = enclosure(max(acceleration))[1]

    def at(self, t, side):
        d = t.denominator*self.h
        k, u = divmod(t.numerator, d)
        i = k-self.start
        assert 0 <= i <= len(self.data)-4
        w = ((d-u)**3, 4*d**3-6*u*u*d+3*u**3, d**3+3*u*d*d+3*u*u*d-3*u**3, u**3)

        def coordinate(j):
            return F(sum(v*row[j] for v, row in zip(w, self.data[i:i+4])), 6000*d**3)

        return (2*side-1)*coordinate(0), (2*side-1)*coordinate(1), coordinate(2+side)


def ranges(a, b, delta):
    h0, h1 = enclosure(sqrange(a, b))
    assert h0 > C*abs(delta), 'triangle'
    lo, hi = (h0-C*delta)/2, (h1-C*delta)/2
    if a[2] < 0:
        # z_source * H = z_P H + (z_Q - z_P) d_A
        assert a[2]*h1+(b[2]-a[2])*lo > 0, 'source above water'
    else:
        assert a[2] > 0 and b[2] > 0
    return lo, hi, h0-C*abs(delta)


def sqrange(x, y):
    return sum((u-v)**2 for u, v in zip(x, y))


def source(track, e):
    x, y, z = track.at(e, 0)
    return x+track.d, y, z


def window(track, mark, side, correction):
    b, q = CLOCK[side]
    interval = []
    for sign in (-1, 1):
        t = b+q*(mark[0]+sign*correction)
        rx = track.at(t, side)
        e = t-track.d/C
        for _ in range(6):
            d = enclosure(sqrange(source(track, e), rx))[0]
            e = t-d/C
        interval.append((e, t, rx))
    return interval


def attached(pair, track, correction):
    intervals = [window(track, mark, r, correction) for r, mark in enumerate(pair)]
    lo = max(row[0][0] for row in intervals)
    hi = min(row[1][0] for row in intervals)
    # Endpoint iterations and rounding choose a proposal only.
    e = F(round((lo+hi)*10**8/2), 10**8)
    point = source(track, e)
    margins = []
    for left, right in intervals:
        for sign, (_, t, rx) in zip((-1, 1), (left, right)):
            bound = enclosure(sqrange(rx, point))[int(sign == 1)]
            margins.append(sign*(C*(t-e)-bound))
    assert min(margins) > 0, ('arrival signs', pair[0][1:], float(min(margins)))
    return e, min(margins)


def verify(p, positive, w, radius):
    track = Tracks(p, w)
    correction = F(w['adjustment_us'], 1000)
    assert 0 < correction < MU and type(w['echo']) is bool
    assert track.d <= radius*1000
    print('echo', w['echo'], 'step', track.h, 'displacement_m', float(track.d/1000))
    print('spacing_m', float(track.floor/1000), upper(track.separation),
          'pressure_error_m', upper(track.error))
    print('speed_m_s', upper(track.velocity*1000), 'accel_m_s2', upper(track.acceleration*1000))
    records, margins, signs = [], [], []
    for pair in p.marks:
        row = pair[0][1]
        if row in positive:
            e, margin = attached(pair, track, correction)
            records.append((e, e))
            signs.append(margin)
        else:
            ta, tb = choose(pair, positive, correction)
            b0, q = CLOCK[1]
            assert abs(pair[0][0]-ta) <= correction
            assert abs(pair[1][0]-(tb-b0)/q) <= correction
            a = track.at(ta, 0)
            b = track.at(tb, 1)
            if w['echo'] and row == 2186:
                a = a[0], a[1], -a[2]
            lo, hi, margin = ranges(a, b, tb-ta)
            margins.append(margin)
            records.append((ta-hi/C, ta-lo/C))
    records.sort()
    assert records[0][0] >= track.start*track.h
    gap = min(b[0]-a[1] for a, b in zip(records, records[1:]))
    assert gap > 0, 'distinct emissions'
    assert len(records) == 226 and len(signs) == 70
    print('max_error_ms', float(correction), 'count', len(records),
          'focal', len(signs), 'min_gap_ms', f'{floor(gap*10**6)/10**6:.6f}')
    print('min_endpoint_margin_mm', f'{floor(min(signs)*10**6)/10**6:.6f}',
          'min_triangle_slack_mm', f'{floor(min(margins)*10**6)/10**6:.6f}')
    return track.floor/1000


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    p, positive = selected(sys.argv[1])
    for name, radius, m in [('direct', 5, 8), ('echo', 3, 4),
                            ('inverse', F('3.446071'), 4), ('turn', F('3.327516'), 4),
                            ('attached', F('3.231044'), 4)]:
        print(name)
        w = json.loads(Path(__file__).with_name(name+'.json').read_text())
        assert w['echo'] == (name == 'echo')
        assert verify(p, positive, w, radius) >= m
