"""Continuous gap, computed on the exact half-grid of the printed midpoint times."""
from collections import Counter
from decimal import Decimal
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fit import U, model, components
from marks import raw, sample


def fmt(x):
    return f'{Decimal(int(2*x))/(2*U):f}'


def brute():
    rand = Random(3350)
    for _ in range(2000):
        n = rand.randrange(1, 10)
        weights = {i: rand.randrange(1, 16) for i in range(n)}
        rules = {(rand.randrange(n), rand.randrange(2), rand.randrange(n), rand.randrange(2))
                 for _ in range(rand.randrange(25))}
        answer = min(((sum(x[i]*weights[i] for i in range(n)), x)
                      for x in product((0, 1), repeat=n)
                      if all(x[i] != u or x[j] != v for i, u, j, v in rules)), default=None)
        want = None if answer is None else (answer[0], tuple(i for i in range(n) if answer[1][i]))
        assert components(rules, weights) == want
    print('2000 weighted minimum and lexicographic witness comparisons passed')


def exact(points):
    evaluate = model(points)
    low, high = 0, 201
    while high-low > 1:
        g = (high+low)//2
        if evaluate(g)[0]:
            low = g
        else:
            high = g
    assert low > 0 and high <= 200
    low, high = low*2*U, high*2*U
    while low+1 < high:
        mid = (high+low)//2
        if evaluate(Fraction(mid, 2*U))[0]:
            low = mid
        else:
            high = mid
    g = Fraction(low, 2*U)
    spans, (cost, h, ones) = evaluate(g)
    assert spans and not evaluate(Fraction(high, 2*U))[0]
    print('max g', fmt(g*U), 'H', *(f'[{fmt(a)},{fmt(b)}]' for a, b in spans))
    print('minimum reflected', cost, 'H', fmt(h), 'lines', *ones)
    ids = Counter()
    used = []
    for i, t, lag in points:
        ids[i] += 1
        used.append((i, ids[i], t-(i in ones)*h))
    for (i, p, t), (j, q, s) in combinations(used, 2):
        assert abs(t-s) >= g*U
        if abs(t-s) == g*U:
            print('tight retained marks', i, p, j, q, 'reflected', int(i in ones), int(j in ones))
    return g, cost, h, ones


if __name__ == '__main__':
    brute()
    parts = list(sample(raw(sys.argv[1])))
    offsets = [b-a for _, s in parts for seq in s.values() for a, b in seq]
    center = (min(offsets)+max(offsets))//2
    pools = [[(i, a+b-center, 2*(b-a-center)) for i, seq in s.items() for a, b in seq]
             for _, s in parts]
    for label, group in zip(('first', 'second', 'joint'), pools+[pools[0]+pools[1]]):
        print(label)
        exact(group)
