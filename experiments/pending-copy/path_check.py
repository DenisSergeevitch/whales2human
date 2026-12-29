"""Verify the path envelopes by vertex enumeration and schedule projection."""
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pending
import check
import paths


def vertices(H, K):
    # Linear half-planes for (u1, u2). Include segments and points.
    planes = ((1, 0, 2*H), (-1, 0, H), (0, 1, 2*H), (0, -1, H),
              (1, -1, K), (-1, 1, K))
    out = set()
    for (a, b, h), (c, d, k) in combinations(planes, 2):
        scale = a*d-b*c
        if scale:
            p, q = (h*d-k*b)/scale, (k*a-h*c)/scale
            if all(x*p+y*q <= z for x, y, z in planes):
                out.add((p, q))
    return out


def movement(pair, H):
    # Sum endpoint displacements separately on the three different paths.
    x, y = pair.x + 4, pair.y + 4
    c, v = 1450, 10
    flight = v*(x+x)/(c-v)
    emitter = v*(x+flight)
    to_ear = emitter + v*(x+2*H)
    to_recorder = emitter + v*x
    from_wearer = v*(y+H) + v*y
    return min(3*H, (to_ear + to_recorder + from_wearer)/c)


def test(pair, H, model):
    K = {'motion': movement(pair, H), 'free': 3*H, 'fixed': Q(0)}[model]
    assert K == paths.change(pair, H, model)
    corners = vertices(H, K)
    d, lo, hi = paths.envelope(pair, H, model)
    assert min(pair.D-j-4 for i, j in corners) == lo
    for b in (Q(0), Q(3, 10), Q(1, 2), Q(1)):
        slack = max(pair.D-j+4 - b*(pair.d-i-4) for i, j in corners)
        assert slack == hi-b*d
    return corners


def main():
    rows = pending.select(pending.arguments(), verbose=False)
    checked, sweeps = 0, 0
    for R in (0, 5, 15, 20):
        H = Q(R*1000, 1440)
        data = [p for p in rows if p.clearance > 4+2*H]
        for model in ('fixed', 'motion', 'free'):
            sets = [test(p, H, model) for p in data]
            checked += len(data)
            for b in paths.SIZES:
                projections = []
                for p, corners in zip(data, sets):
                    projected = [branch for i, j in corners
                                 for branch in check.possibility(p.d-i, p.D-j, b, 2)]
                    projections.append(projected)
                for strict in (False, True):
                    take = [i for i, p in enumerate(data) if not strict or p.restricted]
                    boxes = [paths.envelope(data[i], H, model) for i in take]
                    for top in (50, 100):
                        result = check.count((projections[i] for i in take), top)
                        assert result == pending.sweep(boxes, b, top)
                        sweeps += 1
    print('motion bounds and polygon extrema agree for', checked, 'pair/scenario combinations')
    print('independent schedule projections agree in all', sweeps, 'sweeps')


if __name__ == '__main__':
    main()
