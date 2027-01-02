"""Independent fixed-quota projection bounds for T-4410. No row outputs."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import permutations, product, accumulate
from math import lcm
from random import Random


def strata(rows, a, b):
    """Separate types and connected components of names sharing dates."""
    catalog = defaultdict(lambda: defaultdict(list))
    for r in rows:
        catalog[r.kind][r.day].append((r.name, a*r.x+b*r.y))
    for by_day in catalog.values():
        touched = defaultdict(set)
        for day, obs in by_day.items():
            for n, _ in obs:
                touched[n].add(day)
        todo = set(touched)
        while todo:
            names = {todo.pop()}
            days = set()
            while True:
                more = set().union(*(touched[n] for n in names))-days
                if not more:
                    break
                days |= more
                names.update(n for d in more for n, _ in by_day[d])
            todo -= names
            order = sorted(names)
            section = {}
            for day in days:
                values = by_day[day]
                quotas = Counter(n for n, _ in values)
                section[day] = sorted(z for _, z in values), [quotas[n] for n in order]
            yield section


def sums(lengths):
    out = [0]
    for v in lengths:
        out += [x+v for x in out]
    return out


def stats(section):
    """Sizes and directional totals for the lowest observations allocated to a subset."""
    result = {}
    for d, (values, quotas) in section.items():
        cum = list(accumulate(values, initial=0))
        size = sums(quotas)
        assert size[-1] == len(values)
        result[d] = size, [cum[n] for n in size], sum(v*v for v in values)
    return result


def extrema(n, low, ss):
    """Exact minimum within-cell scatter and a joint upper bound."""
    if not n[-1]:
        return Q(0), Q(0)
    bits = [1 << i for i in range(len(n).bit_length()-1) if n[1 << i]]
    all_names = sum(bits)
    den = lcm(*(n[i] for i in bits))
    factors = {i: den//n[i] for i in bits}
    # Maximize the sum of squared totals over cell sizes by a common rank order.
    best = [0]*len(n)
    for mask in range(1, all_names+1):
        if mask & all_names != mask:
            continue
        best[mask] = max(best[mask-i] + (low[mask]-low[mask-i])**2*factors[i]
                         for i in bits if mask & i)
    minimum = ss-Q(best[all_names], den)
    # Lower-bound that sum by tangent lines at decreasing block means.
    upper = Q(ss)
    assigned = 0
    while assigned != all_names:
        left = all_names ^ assigned
        chosen, y, k = left, low[all_names]-low[assigned], n[left]
        part = (left-1)&left
        while part:
            t = low[assigned|part]-low[assigned]
            if t*k > y*n[part]:
                chosen, y, k = part, t, n[part]
            part = (part-1)&left
        upper -= Q(y*y, k)
        assigned |= chosen
    assert 0 <= minimum <= upper
    return minimum, upper


def direction(rows, a, b, folds):
    out = {d: [Q(0), Q(0)] for d in folds}
    for sec in strata(rows, a, b):
        blocks = stats(sec)
        ns, ls, vv = zip(*blocks.values())
        n = list(map(sum, zip(*ns)))
        low = list(map(sum, zip(*ls)))
        total = sum(vv)
        original = extrema(n, low, total)
        for day in folds:
            if day not in blocks:
                lo, hi = original
            else:
                size, prefix, ss = blocks[day]
                lo, hi = extrema([v-k for v, k in zip(n, size)],
                                 [v-y for v, y in zip(low, prefix)], total-ss)
            out[day][0] += lo
            out[day][1] += hi
    return out


def test():
    rng = Random(4410)
    count = exact = 0
    for _ in range(240):
        section = {}
        m = rng.randint(1, 4)
        for j in range(rng.randint(1, 3)):
            values = sorted(rng.randint(-8, 8) for _ in range(rng.randint(1, 4)))
            allocation = [0]*m
            for _ in values:
                allocation[rng.randrange(m)] += 1
            section[j] = values, allocation
        ns, ls, vv = zip(*stats(section).values())
        lo, hi = extrema(list(map(sum, zip(*ns))), list(map(sum, zip(*ls))), sum(vv))
        labels, data = [], []
        for v, k in section.values():
            data.extend(v)
            labels.append(set(permutations(a for a, b in enumerate(k) for _ in range(b))))
        values = set()
        for parts in product(*labels):
            cells = defaultdict(list)
            for name, value in zip(sum(parts, ()), data, strict=True):
                cells[name].append(value)
            values.add(sum(sum(t*t for t in z)-Q(sum(z)**2, len(z)) for z in cells.values()))
        assert lo == min(values) and hi >= max(values)
        count += 1
        exact += hi == max(values)
    print("Toy data sets, exact upper too", count, exact)


if __name__ == "__main__":
    test()
