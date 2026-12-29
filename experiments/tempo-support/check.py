"""T-3810. Independent count by shared label combinations and subset DP."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction
from functools import cache
from itertools import combinations, product
from math import prod, sqrt
from pathlib import Path
from statistics import mean


def input_rows(path, keep_first):
    raw = path.read_bytes()
    pin = '67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71'
    if hashlib.sha256(raw).hexdigest() != pin:
        raise ValueError('Unexpected CSV')
    later = set()
    for first, last in [(135, 148), (278, 279), (1029, 1030), (1032, 1038),
                        (2976, 2976), (3090, 3092), (3095, 3096),
                        (5917, 5917), (6101, 6101)]:
        later.update(range(first, last+1))
    repeated = defaultdict(list)
    lines = csv.reader(raw.decode('utf-8-sig').splitlines())
    header = next(lines)
    assert header[22:25] == ['codatype', 'codacontam', 'codamax']
    for row in lines:
        size = int(row[4])
        day = datetime.strptime(row[18], '%m/%d/%Y').date()
        assert list(map(int, row[15:18])) == [day.year, day.month, day.day]
        unit, recording, number, area = row[:4]
        category, mark, prob = row[22:25]
        if not all((area, unit, recording, category)) or size not in range(3, 11):
            continue
        ticks = tuple(Fraction(g)*10**9 for g in row[6:5+size])
        if min(ticks) <= 0:
            continue
        assert all(g.denominator == 1 for g in ticks)
        cell = ((day, area, unit), (size, category), recording)
        ok = mark.strip().lower() == 'clean' and Fraction(prob) >= Fraction(4, 5)
        repeated[day, area, ticks].append((cell, int(sum(ticks)), int(number), ok))
    for items in repeated.values():
        for key, total, number, passed in items:
            if (number not in later if keep_first else len(items) == 1):
                yield key, total, passed


def sum_of_centres(values):
    v = sorted(values)
    return v[(len(v)-1)//2]+v[len(v)//2]


def law(seq, size):
    """Include or skip each ordered item, saving only selected centre ranks."""
    counts = Counter({(0, 0): 1})
    for i, x in enumerate(sorted(seq)):
        new = Counter()
        for (n, s), paths in counts.items():
            if n+len(seq)-i > size:
                new[n, s] += paths
            if n < size:
                hits = ((size-1)//2, size//2).count(n)
                new[n+1, s+hits*x] += paths
        counts = new
    assert all(n == size for n, _ in counts)
    return {s: Fraction(w, counts.total()) for (_, s), w in counts.items()}


def compare(x, y):
    return (x > y) - (x < y)


def difference(a, b):
    return sum(px*py*compare(x, y) for x, px in a.items() for y, py in b.items())


def sd(tests, masses):
    """Check variance by orthogonal projections on one and two cells.

    A different comparison can never share more than two cells. The
    remaining variance therefore contributes on the diagonal only.
    """
    days = Counter(v[0] for v, u, w in tests)
    projections = Counter()
    unique = Fraction(0)

    @cache
    def pair(i, j, x, y):
        left = {x: 1} if x is not None else masses[i]
        right = {y: 1} if y is not None else masses[j]
        return difference(left, right)

    for v, u, w in tests:
        group = tests[v, u, w]
        weight = Fraction(1, len(days) * days[v[0]] * len(group))
        for keys in group:
            def conditional(fixed):
                val = 1
                for i, j in (keys[:2], keys[2:]):
                    if i in fixed and j in fixed:
                        val *= compare(fixed[i], fixed[j])
                    else:
                        val *= pair(i, j, fixed.get(i), fixed.get(j))
                return val
            # Work with the product of signs. Its square is a no-tie indicator.
            centre = conditional({})
            untied = prod(1 - sum(p*masses[j].get(x, 0) for x, p in masses[i].items())
                          for i, j in [keys[:2], keys[2:]])
            residual = untied - centre**2
            single = {}
            active = [i for i in keys if len(masses[i]) > 1]
            for i in active:
                for x, p in masses[i].items():
                    val = conditional({i: x}) - centre
                    single[i, x] = val
                    projections[((i, x),)] += weight * val
                    residual -= p * val**2
            for i, j in combinations(sorted(active), 2):
                for x, y in product(masses[i], masses[j]):
                    val = conditional({i: x, j: y}) - centre - single[i, x] - single[j, y]
                    projections[((i, x), (j, y))] += weight * val
                    residual -= masses[i][x]*masses[j][y] * val**2
            assert residual >= 0
            unique += weight**2 * residual
    var = unique + sum(val**2 * prod(masses[k][x] for k, x in key)
                       for key, val in projections.items())
    pair.cache_clear()
    return sqrt(var) / 2


def count(source, guard):
    all_calls, surviving, files = defaultdict(list), defaultdict(list), defaultdict(set)
    for key, total, ok in source:
        visit, label, name = key
        files[visit, label].add(name)
        all_calls[key].append(total)
        if ok:
            surviving[key].append(total)

    masses = {k: law(all_calls[k], len(s)) for k, s in surviving.items()}
    dates = defaultdict(lambda: defaultdict(list))
    tests = [0, 0]
    retained = defaultdict(list)
    # First pair repeated labels, then intersect files. A different
    # matrix orientation has no effect on whether both signs agree.
    by_visit = defaultdict(list)
    for visit, label in files:
        by_visit[visit].append(label)
    for v, labels in by_visit.items():
        for f, g in combinations(labels, 2):
            if guard and f[0] == g[0]:
                continue
            for u, w in combinations(sorted(files[v, f] & files[v, g]), 2):
                tests[0] += 1
                a = b = c = 1
                ok = True
                for t in [f, g]:
                    i, j = (v, t, u), (v, t, w)
                    a *= compare(sum_of_centres(all_calls[i]), sum_of_centres(all_calls[j]))
                    if i not in masses or j not in masses:
                        ok = False
                    else:
                        b *= compare(sum_of_centres(surviving[i]), sum_of_centres(surviving[j]))
                        c *= difference(masses[i], masses[j])
                tests[1] += ok
                if ok:
                    retained[v, u, w].append(((v, f, u), (v, f, w), (v, g, u), (v, g, w)))
                first = Fraction(1+a, 2)
                dates[v[0]][v, u, w].append((first, first if ok else None,
                                             (1+c)/2 if ok else None,
                                             Fraction(1+b, 2) if ok else None))
    daily = []
    for pairs in dates.values():
        scores = []
        for i in range(4):
            groups = [[row[i] for row in records if row[i] is not None]
                      for records in pairs.values()]
            scores.append(mean(mean(g) for g in groups if g) if any(groups) else None)
        daily.append(scores)

    def four(kept):
        return [mean(v for v in col if v is not None) for col in zip(*kept)]

    a, b, c, d = four(daily)
    print('tests', *tests, 'A B C D', *[f'{float(x):.8f}' for x in (a, b, c, d)])
    surplus = []
    for i in range(len(daily)):
        x, y, _, z = four(daily[:i]+daily[i+1:])
        surplus.append((x+z)/2 - y)
        if not guard:
            assert x > z and surplus[-1] >= 0
    print('dates', len(daily), sum(v[3] is not None for v in daily),
          'margin after deletion', f'{float(min(surplus)):+.7f}', f'{float(max(surplus)):+.7f}')
    print('SD', f'{sd(retained, masses):.8f}')
    assert a > b


if __name__ == '__main__':
    for keep_first in [False, True]:
        print('T-3340' if keep_first else 'T-1882')
        rows = list(input_rows(Path(sys.argv[1]), keep_first))
        for guard in [False, True]:
            count(rows, guard)
