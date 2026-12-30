"""T-4410. Certified slopes for all permutations preserving date and type."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import sample as s


def minimum(days, far):
    """Minimize a piecewise quadratic. Data sorted within each day."""
    n = first = second = 0
    events = []
    for z, k in days:
        if not k:
            continue
        n += k
        start = z[-k:] if far else z[:k]
        first += sum(start)
        second += sum(v*v for v in start)
        if k == len(z):
            continue
        if far:
            replacements = zip(z[-k:], z[:k])
        else:
            replacements = zip(z[:-k], z[k:])
        for old, new in replacements:
            events.append((old+new, new-old))
    if n < 1:
        return F(0)
    # Twice the center changes at each event. Use common denominator 4n.
    def cost(left, right):
        if left is not None and 2*first < n*left:
            z = left
        elif right is not None and 2*first > n*right:
            z = right
        else:
            return 4*(n*second-first*first)
        return n*(4*second-4*first*z+n*z*z)

    best = None
    left = None
    for right, change in sorted(events):
        value = cost(left, right)
        if best is None or value < best:
            best = value
        first += change
        second += change*right
        left = right
    value = cost(left, None)
    if best is not None:
        value = min(best, value)
    return F(value, 4*n)


def variance(days):
    lo = minimum(days, False)
    hi = minimum(days, True)
    assert 0 <= lo <= hi
    return lo, hi


def direction(rows, a, b, folds):
    """All full and requested leave-date-out bounds for ax+by."""
    quotas = defaultdict(lambda: defaultdict(Counter))
    data = defaultdict(lambda: defaultdict(list))
    for r in rows:
        quotas[r.kind][r.name][r.day] += 1
        data[r.kind][r.day].append(a*r.x+b*r.y)

    result = {d: [F(0), F(0)] for d in folds}
    for kind, by_name in quotas.items():
        values = {d: sorted(z) for d, z in data[kind].items()}
        lower, upper = F(0), F(0)
        changes = defaultdict(lambda: [F(0), F(0)])
        for counts in by_name.values():
            parts = {d: (values[d], k) for d, k in counts.items()}
            lo, hi = variance(list(parts.values()))
            lower += lo
            upper += hi
            for day in parts.keys() & folds:
                x, y = variance([part for d, part in parts.items() if d != day])
                changes[day][0] += x-lo
                changes[day][1] += y-hi
        totals = {d: (len(z), sum(z), sum(v*v for v in z)) for d, z in values.items()}
        n, x, xx = map(sum, zip(*totals.values()))
        for d in folds:
            m, y, yy = totals.get(d, (0, 0, 0))
            pooled = xx-yy-F((x-y)**2, n-m) if n > m else F(0)
            lo, hi = lower+changes[d][0], min(upper+changes[d][1], pooled)
            assert 0 <= lo <= hi
            result[d][0] += lo
            result[d][1] += hi
    return result


def all_slopes(rows, folds, projection=direction):
    # x + t (y - c x) is proportional to y + (1/t - c) x.
    rs = sorted({F(sign)*F(2)**j - c for sign in (-1, 1)
                 for j in range(-4, 5) for c in (0, 1)})
    bounds = projection(rows, 1, 0, folds)
    Q = {}
    for r in rs:
        data = projection(rows, r.numerator, r.denominator, folds)
        Q[r] = {d: (lo/r.denominator**2, hi/r.denominator**2)
                for d, (lo, hi) in data.items()}
    result = {}
    for d, (left, right) in bounds.items():
        if left <= s.UNIT:
            raise ValueError("the variance guard failed")
        lower, upper = [], []
        for u, v in combinations(rs, 2):
            lo = (Q[v][d][0]-Q[u][d][1])/(2*(v-u))
            hi = (Q[v][d][1]-Q[u][d][0])/(2*(v-u))
            lower.append(lo/(right if lo >= 0 else left) - (u+v)/2)
            upper.append(hi/(left if hi >= 0 else right) - (u+v)/2)
        result[d] = max(lower), min(upper)
        assert result[d][0] <= result[d][1]
    return result


def outward(pair, digits=6):
    lo, hi = pair
    scale = 10**digits
    return lo*scale//1, -((-hi*scale)//1)


if __name__ == "__main__":
    for key, rows in s.inputs():
        slopes = all_slopes(rows, {None} | {r.day for r in rows})
        print(key, "bounds times 10^6")
        print("full", *outward(slopes.pop(None)))
        print("training", len(slopes),
              *outward((min(v[0] for v in slopes.values()), max(v[1] for v in slopes.values()))))
