"""T-4410. Date-only lower bound from one-dimensional clustering."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import accumulate


def scatter(values):
    return sum(x*x for x in values)-Q(sum(values)**2, len(values)) if values else Q(0)


def clusters(values, names, largest):
    """Minimum within at most names groups with common upper size largest."""
    n = len(values)
    names = min(names, n)
    if names == n:
        return Q(0)
    if names == 1:
        return scatter(values)
    values = sorted(values)
    sums = list(accumulate(values, initial=0))
    best = {0: Q(0)}
    for k in range(1, names+1):
        after = names-k
        first = max(k, n-largest*after)
        last = min(k*largest, n-after)
        best = {i:max(v+Q((sums[i]-sums[j])**2, i-j) for j, v in best.items()
                      if j < i <= j+largest) for i in range(first, last+1)}
    return sum(x*x for x in values)-best[n]


def components(groups, quota):
    remaining = set(groups)
    while remaining:
        days = {remaining.pop()}
        names = set(quota[next(iter(days))])
        while True:
            new = {d for d in remaining if not names.isdisjoint(quota[d])}
            if not new:
                break
            days |= new
            remaining -= new
            names.update(n for d in new for n in quota[d])
        yield {d: groups[d] for d in days}


def direction(rows, a, b, folds):
    by_day, by_type = defaultdict(Counter), defaultdict(lambda:defaultdict(list))
    for r in rows:
        by_day[r.day][r.name] += 1
        by_type[r.kind][r.day].append(a*r.x+b*r.y)
    out = {d:[Q(0), Q(0)] for d in folds}
    for groups in (c for g in by_type.values() for c in components(g, by_day)):
        fixed = defaultdict(dict)
        variable = {}
        for d, values in groups.items():
            quota = by_day[d]
            if len(quota) == 1:
                fixed[next(iter(quota))][d] = values
            else:
                variable[d] = clusters(values, len(quota), max(quota.values()))
        low0 = sum(variable.values(), Q(0))
        shifts = defaultdict(lambda:Q(0))
        for parts in fixed.values():
            old = scatter([v for values in parts.values() for v in values])
            low0 += old
            for day in parts.keys() & folds:
                shifts[day] = scatter([v for d, values in parts.items() if d != day for v in values])-old
        n = sum(len(z) for z in groups.values())
        sx = sum(sum(z) for z in groups.values())
        sq = sum(v*v for z in groups.values() for v in z)
        for day in folds:
            omit = groups.get(day, ())
            k = n-len(omit)
            upper = sq-sum(v*v for v in omit)-Q((sx-sum(omit))**2, k) if k else Q(0)
            lower = low0-variable.get(day, 0)+shifts[day]
            assert 0 <= lower <= upper
            out[day][0] += lower
            out[day][1] += upper
    return out
