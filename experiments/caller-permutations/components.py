"""T-4410. Couple directional inequalities separately in each component."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bounds
import coupled
import joint_projection as jp
import sample as s


def parts(rows):
    by_kind = defaultdict(list)
    for r in rows:
        by_kind[r.kind].append(r)
    for v in by_kind.values():
        days, names = defaultdict(set), defaultdict(set)
        for r in v:
            days[r.day].add(r.name)
            names[r.name].add(r.day)
        rest = set(days)
        while rest:
            group = {min(rest)}
            while True:
                codes = {g for d in group for g in days[d]}
                extra = {d for g in codes for d in names[g]}-group
                if not extra:
                    break
                group.update(extra)
            rest -= group
            yield [r for r in v if r.day in group]


def polygon(x, q):
    """Outer polygon in coordinates (Mxx, Mxy), including singular components."""
    l, h = x
    def limits(u, v):
        return (q[v][0]-q[u][1])/(2*(v-u)), (q[v][1]-q[u][0])/(2*(v-u))
    b, c = limits(F(0), F(1))
    first = [(a, y-a/2) for a, y in ((l, b), (h, b), (h, c), (l, c))]
    poly = list(dict.fromkeys(first))
    if len(poly) == 1:
        return poly
    for u, v in combinations(sorted(q), 2):
        lo, hi = limits(u, v)
        a = -(u+v)/2
        poly = coupled.cut(poly, a, lo, 1)
        poly = coupled.cut(poly, a, hi, -1)
    return poly


def extreme(polygons, select):
    slope = F(0)
    while True:
        picked = [select(poly, key=lambda a: a[1]-slope*a[0]) for poly in polygons]
        x, y = (sum(t) for t in zip(*picked))
        nxt = y/x
        if slope == nxt:
            return slope
        slope = nxt


def slopes(rows, grid=None):
    if grid is None:
        grid = {sign*F(2)**j-c for sign in (-1, 1) for j in range(-4, 5) for c in (0, 1)}
    folds = {None} | {r.day for r in rows}
    polys = {d: [] for d in folds}
    for v in parts(rows):
        local = {None} | {r.day for r in v}
        x = jp.direction(v, 1, 0, local)
        tables = {}
        for r in sorted(grid):
            values = jp.direction(v, r.numerator, r.denominator, local)
            tables[r] = {d: (lo/r.denominator**2, hi/r.denominator**2)
                         for d, (lo, hi) in values.items()}
        observed = {d: polygon(x[d], {r: a[d] for r, a in tables.items()}) for d in local}
        for d in folds:
            polys[d].append(observed[d if d in local else None])
    out = {}
    for d, region in polys.items():
        assert sum(min(a[0] for a in poly) for poly in region) > s.UNIT
        out[d] = extreme(region, min), extreme(region, max)
    return out


if __name__ == "__main__":
    import shared
    for key, rows in reversed(list(s.inputs())):
        both = slopes(rows)
        print(key, "components times 10^6", *bounds.outward(both.pop(None)))
        print("training", *bounds.outward((min(v[0] for v in both.values()),
                                           max(v[1] for v in both.values()))))
        n, m, v = shared.lower(rows, both)
        print(key, "shared", n, m, "gain lower times 10^9", v*shared.N//1, flush=True)
