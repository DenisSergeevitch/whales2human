"""T-4410. Direct held assignments and exact training-sum hulls for S19A."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bounds
import components
import sample


def hull(points):
    pts = sorted(set(points))
    if len(pts) < 3:
        return pts

    def side(order):
        out = []
        for x, y in order:
            while len(out) >= 2:
                u, v = out[-2]
                p, q = out[-1]
                if (p-u)*(y-v) > (q-v)*(x-u):
                    break
                out.pop()
            out.append((x, y))
        return out[:-1]
    return side(pts)+side(reversed(pts))


@lru_cache(maxsize=None)
def subset(xy, k):
    """Convex hull of all k-point sums from one date and type."""
    total = tuple(map(sum, zip(*xy)))
    if k == len(xy):
        return [total]
    if 2*k > len(xy):
        return [(total[0]-x, total[1]-y) for x, y in subset(xy, len(xy)-k)]
    cells = [[(0, 0)]]+[[] for _ in range(k)]
    for x, y in xy:
        for i in range(k, 0, -1):
            cells[i] = hull(cells[i]+[(u+x, v+y) for u, v in cells[i-1]])
    return cells[k]


def vertices(train, test, n):
    polygon = [(0, 0)]
    for rows, k in train:
        z = subset(tuple((r.x, r.y) for r in rows), k)
        polygon = hull((x+a, y+b) for (x, y), (a, b) in product(polygon, z))
    levels = {n*r.y for r in test}
    for (x, y), (p, q) in zip(polygon, polygon[1:]+polygon[:1]):
        yield x, y
        for t in levels:
            if min(y, q) < t < max(y, q):
                yield x+Q((p-x)*(t-y), q-y), t


def costs(train, test, n, beta):
    if n < 2:
        return [(0,)*len(test)]
    out = set()
    for x, y in vertices(train, test, n):
        p, q = x.numerator, x.denominator
        def value(r):
            dy = (n*r.y-y)*q*10**6
            dx = (n*r.x*q-p)*beta
            return (abs(dy)-abs(dy-dx))//(n*q*10**9)
        out.add(tuple(value(r) for r in test))
    return sorted(out)


def assign(table):
    """Exact minimum on these profiles. Every three-name stratum has a singleton."""
    pairs = sorted(table, key=lambda x: x[0])
    if len(pairs) == 1:
        return min(map(sum, pairs[0][1]))
    extra = None
    if len(pairs) == 3:
        k, options = pairs.pop(0)
        assert k == 1
        extra = list(map(min, zip(*options)))
    (n, left), (m, right) = pairs
    best = None
    for a, b in product(left, right):
        order = sorted((x-y, j) for j, (x, y) in enumerate(zip(a, b, strict=True)))
        assert len(order) == n+m+int(extra is not None)
        value = sum(b)+sum(z for z, _ in order[:n])
        if extra is not None:
            value += min(extra[j]-b[j]+(order[n][0]-z if i < n else 0)
                         for i, (z, j) in enumerate(order))
        if best is None or value < best:
            best = value
    return best


def lower(rows, intervals):
    groups = defaultdict(lambda: defaultdict(list))
    for r in rows:
        groups[r.kind][r.day].append(r)
    totals = []
    strata = Counter()
    scored = 0
    for day in sorted(intervals):
        sides = []
        for which, beta in enumerate(bounds.outward(intervals[day])):
            loss = n_rows = 0
            for dates in groups.values():
                if day not in dates:
                    continue
                test = dates[day]
                quotas = Counter(r.name for r in test)
                if which == 0:
                    strata[len(quotas)] += 1
                table = []
                for name, k in quotas.items():
                    data = [(v, sum(r.name == name for r in v)) for d, v in dates.items() if d != day]
                    train = [(v, m) for v, m in data if m]
                    n = sum(m for _, m in train)
                    n_rows += k if n >= 2 else 0
                    table.append((k, costs(train, test, n, beta)))
                loss += assign(table)
            sides.append((loss, n_rows))
        assert sides[0][1] == sides[1][1]
        if n_rows:
            totals.append(Q(min(sides)[0], n_rows*10**9))
            scored += n_rows
    return sorted(strata.items()), len(totals), scored, sum(totals)/len(totals)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    for key, rows in sample.inputs():
        if key == "S19A":
            estimates = components.slopes(rows)
            print("Full slope times 10^6", *bounds.outward(estimates.pop(None)))
            strata, days, scored, bound = lower(rows, estimates)
            print(key, "names per stratum", strata)
            print("Dates, rows, gain lower times 10^9", days, scored, bound*10**9//1)
