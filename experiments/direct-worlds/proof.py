"""Exact certificate for 3D paths, in mm and ms. Based on #3435 040a3c04."""
import json
import sys
from itertools import combinations
from fractions import Fraction as F
from math import ceil, floor, isqrt
from pathlib import Path

from sample import C, CLOCK, MU, V, conflicts, overlaps, samples, separation_floor, spans

NM = 10**6


def root_down(x):
    return F(isqrt(floor(x * NM**2)), NM)


def squared(a, b):
    return sum((x-y)**2 for x, y in zip(a, b, strict=True))


def point(x, divisor=1):
    assert len(x) == 3 and all(type(v) is int for v in x)
    return tuple(F(v, divisor) for v in x)


def limits(p, step, clock=CLOCK):
    starts, ends = [], []
    for (k, z), (b, q) in zip(p.pressure, clock, strict=True):
        starts.append(b+100*k*q)
        ends.append(b+100*(k+len(z)-1)*q)
    return min(starts)//step, max(ends)//step + 3


class Track:
    def __init__(self, controls, step, start, scale=10):
        self.scale = scale
        self.raw = controls
        self.xyz = [point(row, scale) for row in controls]
        self.step = step
        self.start = start
        assert all(z > 0 for x, y, z in self.xyz)
        v = [tuple((b-a)/step for a, b in zip(u, w))
             for u, w in zip(self.xyz, self.xyz[1:])]
        self.speed2 = max(sum(x*x for x in vel) for vel in v)
        self.accel2 = max(squared(u, w) for u, w in zip(v, v[1:])) * F(10**6, step**2)
        assert self.speed2 <= V**2 and self.accel2 <= 2**2, 'motion'

    def at(self, physical):
        k = physical // self.step
        i = k - self.start
        assert 0 <= i <= len(self.xyz)-4
        d = physical.denominator*self.step
        u = physical.numerator-k*d
        weights = ((d-u)**3, 4*d**3-6*u*u*d+3*u**3, d**3+3*u*d*d+3*u*u*d-3*u**3, u**3)
        den = 6*d**3*self.scale
        return tuple(F(sum(a*x for a, x in zip(weights, row)), den)
                     for row in zip(*self.raw[i:i+4]))


def paths(p, w, clock=CLOCK):
    step = w['step_ms']
    assert type(step) is int and step in (250, 500)
    first, last = limits(p, step, clock)
    assert len(w['controls_tenth_um']) == 2
    rec = []
    pressure_error = F(0)
    for points, (k, z), (b, q) in zip(w['controls_tenth_um'], p.pressure, clock):
        assert len(points) == last-first+1
        tr = Track(points, step, first, 10000)
        rec.append(tr)
        pressure_error = max(pressure_error,
                             max(abs(tr.at(b+100*t*q)[2]-d) for t, d in enumerate(z, k)))
    assert pressure_error <= 1000, 'pressure'
    separation2 = max(squared(a, b) for a, b in zip(rec[0].xyz, rec[1].xyz))
    assert w['limit_m'] in (20, 30, 40) and separation2 <= (w['limit_m']*1000)**2
    return rec, pressure_error, separation2


def arrival(track, t, rate, src, emit):
    """Bisection via squared distances. emit is emission time multiplied by c."""
    def sign(x):
        d = C*x - emit
        if d < 0:
            return -1
        dif = d*d - squared(track.at(x), src)
        return (dif > 0) - (dif < 0)

    lo, hi = t-rate*MU, t+rate*MU
    assert sign(lo) < 0 < sign(hi), 'arrival'
    while hi-lo >= rate * F(1, 10**6):
        mid = (lo+hi)/2
        if sign(mid) > 0:
            hi = mid
        else:
            lo = mid
    dmin, dmax = C*lo-emit, C*hi-emit
    assert 0 < dmin <= dmax <= 2_000_000, 'slant'
    return max(abs(lo-t), abs(hi-t))/rate, dmin, dmax


def emit_pair(pair, rec, labels, clock=CLOCK):
    """Round the midpoint inside the inward intersection to one nanometre."""
    left, right, rays = [], [], []
    for mark, track, src, (b, q) in zip(pair, rec, labels, clock, strict=True):
        t = b+q*mark[0]
        lo, hi = t-q*MU, t+q*MU
        left.append(C*lo-root_down(squared(track.at(lo), src)))
        right.append(C*hi-root_down(squared(track.at(hi), src))-F(1, NM))
        rays.append((track, t, q, src))
    l, h = max(left), min(right)
    e = F(round((l+h)*NM/2), NM)
    assert l < e < h, 'timing'
    return e, [arrival(*args, e) for args in rays]


def direct_rules(p, labels, times):
    assert set(labels) == set(spans(p))
    assert all(labels[a] != labels[b] for a, b in overlaps(p)), 'row overlap'
    groups = {}
    for (a, b), e in zip(p.marks, times, strict=True):
        groups.setdefault(a[1], []).append((a[2], b[2], e))
    for rows in groups.values():
        assert all(all(x < y for x, y in zip(a, b)) for a, b in zip(rows, rows[1:])), 'order'
    gaps = []
    for source in set(labels.values()):
        ranges = sorted((row[0][2], row[-1][2]) for i, row in groups.items() if labels[i] == source)
        for (_, end), (start, _) in zip(ranges, ranges[1:]):
            assert end < start, 'interleaving'
            gaps.append((start-end)/C)
    return min(gaps, default=None)


def identity(track, t0, t1, source_a, source_b):
    # Difference of squared ranges is affine in position. Equality at
    # every relevant control is enough on the entire interval.
    start = t0//track.step-track.start
    end = t1//track.step-track.start+3
    assert 0 <= start <= end < len(track.xyz)
    return all(squared(x, source_a) == squared(x, source_b) for x in track.xyz[start:end+1])


def check_symmetry(p, rec, src, lines):
    times = [b + q*(mark[0]+delta)
             for pair in p.marks if pair[0][1] in lines
             for mark, (b, q) in zip(pair, CLOCK) for delta in (-MU, MU)]
    assert all(identity(r, min(times), max(times), *src) for r in rec), 'bisector'
    print('A_lines', lines, 'equal_range_window_ms', show(max(times)-min(times), lower=True))


def equal_pairs(p, rec, labels, src, single, mirrors):
    total = 0
    for i, pair in enumerate(p.marks):
        x, y, z = single
        direct = src[labels[pair[0][1]]]
        if all(identity(rec[k], b+q*(mark[0]-MU), b+q*(mark[0]+MU),
                        direct, (x, y, -z if i in mirrors[k] else z))
               for k, (mark, (b, q)) in enumerate(zip(pair, CLOCK))):
            total += 1
    return total


def verify_world(p, rec, sources, labels=None, mirrors=None, clock=CLOCK):
    assert (labels is None) != (mirrors is None)
    if labels is not None:
        assert set(labels.values()) == set(range(len(sources)))
        assert all(squared(x, y) >= 50000**2 for x, y in combinations(sources, 2)), 'source separation'
    else:
        assert len(sources) == 1 and len(mirrors) == 2
        for row in mirrors:
            assert row == sorted(set(row))
            assert all(type(k) is int and 0 <= k < len(p.marks) for k in row)
    assert all(0 < z <= 1_000_000 for x, y, z in sources)
    emissions, checks = [], []
    for i, pair in enumerate(p.marks):
        if labels is None:
            x, y, z = sources[0]
            choices = [(x, y, -z if i in row else z) for row in mirrors]
        else:
            choices = [sources[labels[pair[0][1]]]]*2
        e, ranges = emit_pair(pair, rec, choices, clock)
        emissions.append(e)
        checks.extend(ranges)
    assert len(set(emissions)) == len(p.marks)
    rowgap = None if labels is None else direct_rules(p, labels, emissions)
    order = sorted(emissions)
    gap = min(((b-a)/C for a, b in zip(order, order[1:])), default=None)
    return max(c[0] for c in checks), min(c[1] for c in checks), max(c[2] for c in checks), gap, rowgap


def show(x, scale=1, lower=False):
    if x is None:
        return '-'
    fn = floor if lower else ceil
    return f'{fn(x*10**6/scale)/10**6:.6f}'


def report(name, out):
    err, lo, hi, gap, rowgap = out
    print(name, 'error_ms', show(err), 'range_m', show(lo, 1000, True), show(hi, 1000),
          'gap_ms', show(gap, lower=True), 'same_source_interseries_ms', show(rowgap, lower=True))


def verify(p, w):
    assert w['first'] == p.first
    rec, pressure, separation = paths(p, w)
    print('trajectory', p.first, 'pressure_m', show(pressure, 1000), 'spacing_m',
          show(root_down(separation)+F(1, NM), 1000))
    for r in rec:
        print('speed_m_s', show(root_down(r.speed2)+F(1, NM)),
              'acceleration_m_s2', show(root_down(r.accel2)+F(1, NM)))
    src = [point(x) for x in w['direct_mm']]
    check_symmetry(p, rec, src, [p.first+2, p.first+3])
    if 'third_mm' in w:
        assert p.first == 2173
        assert [b[1] for a, b in p.marks if a[1] == 2184] == [2471]*5
        src.append(point(w['third_mm']))
        check_symmetry(p, rec, [src[0], src[2]], [2184])
    print('source_separations_m', *(show(root_down(squared(a, b)), 1000, True)
                                     for a, b in combinations(src, 2)))
    single = point(w['single_mm'])
    echoes = w['returns']
    for indices in echoes:
        # Require one ray on all retained marks of a series.
        lines = {p.marks[i][0][1] for i in indices}
        assert indices == [i for i, (a, b) in enumerate(p.marks) if a[1] in lines]
        print('reflected_mark_count', len(indices), 'A_lines', sorted(lines))

    reference = verify_world(p, rec, [single], mirrors=echoes)
    report('single', reference)
    err, lo, hi = reference[:3]
    # For a displacement up to 40 mm, the arrival shifts at most
    # 40/(C-V) physical ms. This robustness check is post hoc.
    assert (MU-err)*min(q for b, q in CLOCK)*(C-V) > 40
    assert 50 < lo < hi < 2_000_000-50
    assert all(40 < s[2] < 1_000_000-40 for s in src+[single])
    assert all(squared(a, b) > 50080**2 for a, b in combinations(src, 2))

    labels = {i: int(i in w['use_B']) for i in spans(p)}
    assert w['use_B'] == sorted(i for i in labels if labels[i])
    assert w['patterns'] == ['ABAB', 'ABBA']
    for count in range(2, len(src)+1):
        for pattern in w['patterns']:
            alt = labels.copy()
            alt.update({p.first+i: int(c == 'B') for i, c in enumerate(pattern)})
            if pattern == 'ABAB':
                assert labels == alt
            if count == 3:
                assert alt[2184] == 0
                alt[2184] = 2
            same = equal_pairs(p, rec, alt, src, single, echoes)
            assert same == len(p.marks)
            # Equality of distances at every admissible time implies
            # identical emission intervals, selected emissions and roots.
            result = verify_world(p, rec, src[:count], labels=alt)
            assert result[:4] == reference[:4]
            print(pattern, 'sources', count, 'common_pairs', same,
                  'series', *(list(alt.values()).count(j) for j in range(count)),
                  'pairs', *(sum(alt[a[1]] == j for a, b in p.marks) for j in range(count)),
                  'same_source_interseries_ms', show(result[-1], lower=True))


def direct_screen(p):
    print('sample', p.first, 'pool', p.pool, 'matched', p.matched, 'retained', len(p.marks),
          'series', len(spans(p)), 'span_edges', len(list(overlaps(p))),
          'pressure', *(len(x) for _, x in p.pressure))
    print('direct_receiver_floor_m', show(separation_floor(p), 1000, True))
    for tol in (MU, F(1)):
        bad = list(conflicts(p, tol))
        print('error_ms', float(tol), 'conflicts', len(bad), '/', len(p.marks)*(len(p.marks)-1)//2)
        still = [line for line in spans(p)
                 if any(line not in (p.marks[i][0][1], p.marks[j][0][1]) for _, i, j in bad)]
        print('robust_deletions', len(still), 'no_exclusion',
              sorted(set(spans(p))-set(still)) if bad else 'all')
        if bad:
            g, i, j = max(bad)
            print('max_gap_ms', show(g, lower=True), 'indices', i, j, 'A_line_and_ordinal',
                  p.marks[i][0][1:], p.marks[j][0][1:])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    for p in samples(sys.argv[1]):
        direct_screen(p)
        verify(p, json.loads(Path(__file__).with_name(f'{p.first}.json').read_text()))

        if p.first == 2173:
            print('post hoc third-source extension, new tracks')
            verify(p, json.loads(Path(__file__).with_name('2173-third.json').read_text()))
