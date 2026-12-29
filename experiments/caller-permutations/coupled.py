"""T-4410. Couple reciprocal x scatter across all directional bounds."""
from fractions import Fraction as Q
from itertools import combinations


def cut(poly, a, b, side):
    # Keep side*(slope-a*reciprocal-b) >= 0.
    heights = [side*(y-a*x-b) for x, y in poly]
    if min(heights) >= 0:
        return poly
    out = []
    for i, current in enumerate(poly):
        u, v = heights[i-1], heights[i]
        if u*v < 0:
            previous = poly[i-1]
            out.append(tuple((u*y-v*x)/(u-v) for x, y in zip(previous, current)))
        if v >= 0:
            out.append(current)
    assert out
    return list(dict.fromkeys(out))


def coupled(x, rays):
    assert x[0] > 10**12
    start, stop = 1/x[1], 1/x[0]
    lines = []
    for u, v in combinations(sorted(rays), 2):
        intercept = -(u+v)/2
        a = (rays[v][0]-rays[u][1])/(2*(v-u))
        b = (rays[v][1]-rays[u][0])/(2*(v-u))
        lines.extend([(a, intercept, 1), (b, intercept, -1)])
    lo = max(a*(start if a >= 0 else stop)+b for a, b, s in lines if s == 1)
    hi = min(a*(stop if a >= 0 else start)+b for a, b, s in lines if s == -1)
    assert lo <= hi
    poly = [(start, lo), (stop, lo), (stop, hi), (start, hi)]
    for a, b, side in lines:
        if side > 0 and a*(stop if a > 0 else start)+b <= lo:
            continue
        if side < 0 and a*(start if a > 0 else stop)+b >= hi:
            continue
        poly = cut(poly, a, b, side)
    for x1, y1 in poly:
        assert start <= x1 <= stop
        floor = max(l*x1-2*r*y1-r*r for r, (l, _) in rays.items())
        ceiling = min(u*x1-2*r*y1-r*r for r, (_, u) in rays.items())
        assert floor <= ceiling
    return min(y for _, y in poly), max(y for _, y in poly)


def all_slopes(rows, direction, grid=None):
    if grid is None:
        grid = {sign*Q(2)**j-c for sign in (-1, 1) for j in range(-4, 5) for c in (0, 1)}
    folds = {None} | {r.day for r in rows}
    x = direction(rows, 1, 0, folds)
    tables = {}
    for r in sorted(grid):
        values = direction(rows, r.numerator, r.denominator, folds)
        tables[r] = {d: (lo/r.denominator**2, hi/r.denominator**2)
                     for d, (lo, hi) in values.items()}
    return {d: coupled(x[d], {r: v[d] for r, v in tables.items()}) for d in folds}


if __name__ == "__main__":
    from pathlib import Path
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import bounds
    import joint_projection
    import sample
    for name, rows in sample.inputs():
        values = all_slopes(rows, joint_projection.direction)
        print(name, "coupled slopes times 10^6")
        print("full", *bounds.outward(values.pop(None)))
        print("training", len(values),
              *bounds.outward((min(v[0] for v in values.values()), max(v[1] for v in values.values()))))
