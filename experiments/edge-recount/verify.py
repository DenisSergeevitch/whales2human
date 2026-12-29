"""Cross-check trend and truncation results via independent parsers and algorithms.

Usage: python -I verify.py PACIFIC MEDITERRANEAN DOMINICA PAIRS
"""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import permutations, product, combinations
from math import lcm
from pathlib import Path
from statistics import fmean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check


def scaled(x):
    # Fractions in nanoseconds. Preserve the observed ordering exactly.
    denominator = lcm(*(v.denominator for v in x))
    ticks = tuple(int(v*denominator) for v in x)
    order = sorted(ticks)
    ranks = tuple(2*order.index(v)+order.count(v) for v in ticks)
    return ticks, ranks


def dot(values, start=1):
    return sum(k*v for k,v in enumerate(values, start))


def halves(items, start, index, peak):
    """Count half-orders by timing moment and endpoint mark."""
    grouped = {}
    for seq in permutations(items):
        key = dot(seq, start)
        bucket = grouped.setdefault(key, [0,0])
        bucket[int(seq[index] == peak)] += 1
    return grouped


@lru_cache(maxsize=25000)
def partitions(values, target):
    """Join all left and right intervals with complementary moments."""
    m, peak = len(values), max(values)
    k = m//2
    table = Counter()
    for chosen in combinations(range(m), k):
        a = halves([values[i] for i in chosen], 1, 0, peak)
        b = halves([values[j] for j in range(m) if j not in chosen], k+1, -1, peak)
        for t, counts in a.items():
            other = b.get(target-t)
            if other:
                for i,j in product(range(2),repeat=2):
                    if counts[i]*other[j]:
                        table[i,j] += counts[i]*other[j]
    return table


def residual(scores):
    states = partitions(tuple(sorted(scores)), dot(scores))
    n = sum(states.values())
    top = max(scores)
    t = scores.count(top)
    answers = []
    for side in range(2):
        observed = scores[0 if side == 0 else -1] == top
        expected = sum(key[side]*c for key,c in states.items())/n
        answers.append((observed-expected)/t)
    return (*answers, sum(answers), len({i+j for i,j in states}) > 1)


def list_small():
    tests = 0
    for m in range(4,7):
        for x in product(range(3), repeat=m):
            expect = Counter()
            for order in permutations(x):
                if dot(order) == dot(x):
                    expect[int(order[0] == max(x)), int(order[-1] == max(x))] += 1
            assert partitions(tuple(sorted(x)), dot(x)) == expect
            tests += 1
    print('small conditional tables', tests)


def minimum(x):
    return int(max(x[1:-1]) < max(x))-Fraction(2,len(x))


def budgets(dataset, width, side):
    # Solve the threshold by independently scoring the actually extended row.
    original = Fraction(0)
    benefits, per_day = [], []
    for calls in dataset.values():
        day = []
        for x in calls:
            old = minimum(x)
            original += old/len(calls)
            choices = [old]
            if len(x) <= width:
                if side != 'last':
                    choices.append(minimum([min(x)]+x))
                if side != 'first':
                    choices.append(minimum(x+[min(x)]))
            day.append((old-min(choices))/len(calls))
        benefits += day
        per_day.append(sorted(day,reverse=True))
    histogram = sorted(Counter(benefits).items(), reverse=True)
    total = sum(benefits)
    if total < original:
        print(width, side, 'no crossing', f'{float((original-total)/len(dataset)):+.8f}')
        return
    used, rem = 0, original
    for delta,n in histogram:
        if rem > delta*n:
            used += n
            rem -= delta*n
        else:
            assert delta > 0
            extra = -(-rem//delta)
            assert rem-extra*delta <= 0 < rem-(extra-1)*delta
            print(width, side, 'minimum', used+extra)
            break
    if width == 9 and side == 'either':
        points = sorted({Fraction(j,len(day)) for day in per_day for j in range(len(day)+1)})
        def reaches(cap):
            return sum(sum(day[:int(cap*len(day))]) for day in per_day) >= original
        lo, hi = 0, len(points)-1
        while hi-lo > 1:
            mid = (lo+hi)//2
            if reaches(points[mid]):
                hi = mid
            else:
                lo = mid
        assert not reaches(points[lo]) and reaches(points[hi])
        print('adjacent cap failure and success', points[lo], points[hi])

def verify(calls):
    cases = {d:[x for x in rows if min(x) > 50000000 and 2*max(x) <= 3*min(x)]
             for d,rows in calls.items()}
    cases = {d:rows for d,rows in cases.items() if rows}
    margins, caches = [], {}
    for d,rows in calls.items():
        packed = [[] for _ in range(4)]
        for x in rows:
            if min(x)+500000 <= 50000000 or 2*(max(x)-500000) > 3*(min(x)+500000):
                continue
            always = (min(x)-500000 > 50000000 and
                      2*(max(x)+500000) <= 3*(min(x)-500000))
            options = []
            for j in range(len(x)):
                if x[j]+1000000 >= max(x):
                    a,b = int(j == 0), int(j+1 == len(x))
                    options.append((a-1/len(x), b-1/len(x), a+b-2/len(x), a-b))
            for col,data in enumerate(zip(*options)):
                packed[col].append((always, min(data), max(data)))
        if packed[0]:
            margins.append([(any(r[0] for r in col), check.avg(col,1), check.avg(col,2))
                            for col in packed])
    for channel in zip(*margins):
        print('bounds', *(f'{check.avg(channel,i):+.8f}' for i in [1,2]))
    for d,rows in cases.items():
        caches[d] = [(x.count(max(x)), *(residual(g) for g in scaled(x))) for x in rows]
    for clear in (False, True):
        for i in (1, 2):
            dates = {d:[r[i] for r in view if not clear or r[0] == 1] for d,view in caches.items()}
            dates = {d:v for d,v in dates.items() if v}
            moving = [sum(k[3] for k in view) for view in dates.values()]
            means = {d:tuple(map(fmean,zip(*view))) for d,view in dates.items()}
            center = tuple(map(fmean, zip(*means.values())))
            print('non-ties', clear, 'trend', i, 'movable', sum(moving), sum(v > 0 for v in moving),
                  *(f'{v:+.8f}' for v in center[:3]))
            for size in (10, 4):
                dropped = []
                for key in {d[:size] for d in dates}:
                    same = [value[2] for d,value in means.items() if d[:size] == key]
                    dropped.append((center[2]*len(means)-sum(same))/(len(means)-len(same)))
                print(size, f'{min(dropped):+.8f}', f'{max(dropped):+.8f}')
    for width in (9, 8):
        for side in ('either','first','last'):
            budgets(cases, width, side)


if __name__ == '__main__':
    list_small()
    for name, dataset in check.read_views(*map(Path,sys.argv[1:])):
        print('archive', name)
        verify(dataset)
