"""Exact upper radius certificates. Distances in mm, physical times in ms."""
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
    return f'{ceil(1000*x)/10**6:.6f}'  # mm to m, or ms to s


class Tracks:
    def __init__(self, p, w, clock=CLOCK):
        self.h = h = w['step']
        assert type(h) is int and h in (250, 100, 50)
        self.start, last = grid(p, h, clock)
        data = w['controls_um']
        assert len(data) == last-self.start+1
        assert all(len(xyz) == 3 and all(type(u) is int for u in xyz) for xyz in data)
        assert all(za > 0 and zb > 0 for x, za, zb in data)
        self.data = data
        span2 = max((2*x)**2+(za-zb)**2 for x, za, zb in data)
        assert span2 <= (20*10**6)**2, 'receiver separation'
        self.separation = enclosure(F(span2, 10**6))[1]
        velocity, acceleration, errors = [], [], []
        for side, ((k, z), (b, q)) in enumerate(zip(p.pressure, clock)):
            diff = [(row[0], row[side+1]) for row in data]
            for order, output in ((1, velocity), (2, acceleration)):
                diff = [(s-x, t-y) for (x, y), (s, t) in zip(diff, diff[1:])]
                length2 = max(x*x+y*y for x, y in diff)
                output.append(F(length2, 10**12)*F(1000, h)**(2*order))
            errors.append(max(abs(self.at(b+q*j*100, side)[1]-d) for j, d in enumerate(z, k)))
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

        return (2*side-1)*coordinate(0), coordinate(1+side)


def ranges(a, b, delta):
    h0, h1 = enclosure((b[0]-a[0])**2+(b[1]-a[1])**2)
    assert h0 > C*abs(delta), 'triangle'
    lo, hi = (h0-C*delta)/2, (h1-C*delta)/2
    if a[1] < 0:
        # z_source * H = z_P H + (z_Q - z_P) d_A
        assert a[1]*h1+(b[1]-a[1])*lo > 0, 'source above water'
    else:
        assert a[1] > 0 and b[1] > 0
    return lo, hi, h0-C*abs(delta)


def verify(p, positive, w, clock=CLOCK):
    B, Q = clock[1]
    track = Tracks(p, w, clock)
    delta = F(w['adjustment_us'], 1000)
    assert 0 <= delta < MU and type(w['echo']) is bool
    print('echo', w['echo'], 'step', track.h, 'spacing_m', upper(track.separation),
          'pressure_error_m', upper(track.error))
    print('speed_m_s', upper(track.velocity*1000), 'accel_m_s2', upper(track.acceleration*1000))
    # A diagnostic of close approaches. No lower separation was imposed.
    knots = [h*track.h for h in range(track.start, track.start+len(track.data)-3)]
    minimum = min(sum((x-y)**2 for x, y in zip(track.at(F(t), 0), track.at(F(t), 1)))
                  for t in knots)
    print('at_some_knot_spacing_at_most_m', upper(enclosure(minimum)[1]))
    records, requirements, margins, errors = [], [], [], []
    for i, pair in enumerate(p.marks):
        ta, tb = choose(pair, positive, delta, clock)
        errors += [abs(pair[0][0]-ta), abs(pair[1][0]-(tb-B)/Q)]
        a = track.at(ta, 0)
        b = track.at(tb, 1)
        row = pair[0][1]
        if w['echo'] and row == 2186:
            assert row not in positive
            a = a[0], -a[1]
        lo, hi, margin = ranges(a, b, tb-ta)
        margins.append(margin)
        records.append((ta-hi/C, ta-lo/C))
        if row in positive:
            requirements.append((hi*F(C+V, C), i, row))
    assert max(errors) < MU
    records.sort()
    assert records[0][0] >= track.start*track.h
    gap = min((b[0]-a[1] for a, b in zip(records, records[1:])), default=None)
    assert gap is None or gap > 0, 'distinct emissions'
    radius, idx, row = max(requirements)
    print('max_error_ms', float(max(errors)), 'count', len(records), 'focal', len(requirements),
          'min_gap_ms', 'none' if gap is None else f'{floor(gap*10**6)/10**6:.6f}',
          'min_triangle_slack_mm', f'{floor(min(margins)*10**6)/10**6:.6f}')
    print('sufficient_m', upper(radius), 'index', idx, 'a_line', row)
    return radius


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    p, positive = selected(sys.argv[1])
    for name in ('direct', 'echo'):
        w = json.loads(Path(__file__).with_name(name+'.json').read_text())
        assert w['echo'] == (name == 'echo')
        verify(p, positive, w)
