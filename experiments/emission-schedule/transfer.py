"""Post hoc. Recheck #3379's published path and remove linked emissions with no refit."""
import json
import sys
from fractions import Fraction as F
from hashlib import sha256
from itertools import pairwise
from math import ceil, isqrt
from pathlib import Path

from scipy.io import loadmat

from sample import samples

PIN = '3438e5f83a833667f3b977b4a1cee540f18e4142ba8688941276f2f238a1df43'
NM = 10**6  # nm per mm


def intervals(root, w, events, side, offset):
    seq = [e.t[side] for e in events]
    lo, hi = (min(seq)-F(1, 2))//100, ceil((max(seq)+F(1, 2))/100)
    step, source = w['step_ms'], w['source_mm']
    assert step == 500 and source == 840000
    first = lo*100//step
    curve = w['controls_tenth_mm'][side]
    points = [(F(x, 10), F(z, 10)) for x, z in curve]
    assert len(curve) == hi*100//step-first+4
    # Both possible path distances are bounded on the control polygon.
    assert all(x > 0 and z >= 1 and x*x+(source+z)**2 <= 2000000**2 for x, z in points)
    for (a, b), (x, y) in pairwise(points):
        assert (x-a)**2+(y-b)**2 <= (5*step)**2

    def at(t):
        i, u = divmod(t/step, 1)
        assert 0 <= i-first <= len(points)-4
        weights = ((1-u)**3, 4-6*u*u+3*u**3, 1+3*u+3*u*u-3*u**3, u**3)
        return tuple(sum(a*b for a, b in zip(weights, values))/6
                     for values in zip(*points[i-first:i-first+4]))

    mat = root/f'sw15_090{"ab"[side]}prh10.mat'
    p = loadmat(mat, variable_names=['p'])['p'].ravel()
    for k in range(lo, hi+1):
        assert abs(1000*F(float(p[k]))-at(F(100*k))[1]) <= 1000
    for n, t in enumerate(seq):
        # The speed bound extends this cap to the entire ±.5 ms bracket.
        assert at(t)[1]+F(5, 2) <= events[n].z[side]
        ends = []
        for sign in (-1, 1):
            u = t+F(sign, 2)
            r, z = at(u)
            depth = source+(z if n in w['returns'][side] else -z)
            squared = (r*r+depth*depth)*NM**2
            d = isqrt(squared.numerator//squared.denominator)
            ends.append(1500*NM*(u-offset)-d-(sign > 0))
        yield ends


def main(root, path):
    data = path.read_bytes()
    assert sha256(data).hexdigest() == PIN
    w = json.loads(data)
    events = list(samples(root))[1].events
    delta = [mark.t[1]-mark.t[0] for mark in events]
    offset = (min(delta)+max(delta))/2
    a = intervals(root, w, events, 0, 0)
    b = intervals(root, w, events, 1, offset)
    values = []
    for (l, r), (u, v) in zip(a, b, strict=True):
        left, right = max(l, u), min(r, v)
        x = round((left+right)/2)
        assert left < x < right
        values.append(x)
    assert len(set(values)) == len(events) == 226
    for omit in (None, 2168, 2169):
        kept = [i for i, e in enumerate(events) if e.row[0][0] != omit]
        order = sorted(kept, key=values.__getitem__)
        gap, i, j = min((values[j]-values[i], i, j) for i, j in pairwise(order))
        print('omit', omit, 'distinct', len(kept), 'indices', i, j,
              'gap nm', gap, 'gap ms', f'{gap/(1500*NM):.9f}',
              'reference', gap >= 17173325*1500)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    main(*map(Path, sys.argv[1:]))

