"""Finite sign tests for independent batches, using exact count laws."""
from collections import defaultdict
from fractions import Fraction as R
from itertools import product
from math import ceil, prod
from batches import count_law, examples, excess

RATES = tuple(R(1, 2**r) for r in range(1, 17))
ROWS = tuple(product(range(3), range(3), range(5), range(5)))


def U(m, j, l):
    a, b = 2*j-m, 2*l-m
    return R(a*a+b*b-2*m, 4)-R((m-1)*a*b, 2*m)


def scores(row):
    a, b, c, d = row
    G = U(2, a, b)
    return G, U(4, c, d)-3*G


K = [max(abs(scores(row)[q]) for row in ROWS) for q in (0, 1)]


def bounds(q):
    """Largest score movement when one mark in one batch is substituted."""
    changes = [0]*4
    for row in ROWS:
        for i, size in enumerate((2, 2, 4, 4)):
            if row[i] < size:
                other = list(row)
                other[i] += 1
                diff = abs(scores(row)[q]-scores(other)[q])
                changes[i] = max(changes[i], diff)
    return changes


def decide(repetitions):
    """Direct rule for small inputs. Every row holds four positive counts."""
    wealth = {(q, s): [R(1)]*len(RATES) for q in (0, 1) for s in (-1, 1)}
    for row in repetitions:
        assert tuple(row) in ROWS
        Urow = scores(row)
        for (q, s), weights in wealth.items():
            for i, rate in enumerate(RATES):
                weights[i] *= 1 + rate*s*Urow[q]/K[q]
    signs = []
    for q in (0, 1):
        passing = [s for s in (-1, 1)
                   if sum(wealth[q, s]) >= 80*len(RATES)]
        if len(passing) != 1:
            return 0
        signs.append(passing[0])
    return prod(signs)


def certificate(values):
    mean = sum(t*p for t, p in values.items())
    if not mean:
        return None
    s = 1 if mean > 0 else -1
    rho, rate = min((sum(p/(1+s*rate*t) for t, p in values.items()), rate)
                    for rate in RATES)
    if rho >= 1:
        return None
    return ceil(10/(1-rho)), rate


def main():
    changes = [bounds(q) for q in (0, 1)]
    guard = [R(sum(v), 1000) for v in changes]
    print('ranges +/-', *K, 'one-mark changes', changes, 'guard', *guard)
    print('case G-cost rate J-cost rate repetitions marks '
          'population |G|,|J| above guards')
    assert decide([]) == 0
    assert decide([(0, 2, 0, 0)]*80) == -1
    assert decide([(1, 1, 0, 4)]*180) == -1
    for name, M in examples():
        if name in ('0', '-1'):
            continue
        p2, p4 = count_law(M, 2), count_law(M, 4)
        laws = [defaultdict(R), defaultdict(R)]
        for row in ROWS:
            a, b, c, d = row
            p = p2[a]*p2[b]*p4[c]*p4[d]
            for q, score in enumerate(scores(row)):
                laws[q][score/K[q]] += p
        means = [sum(t*p for t, p in laws[q].items())*K[q] for q in (0, 1)]
        assert means == [excess(p2), excess(p4)-3*excess(p2)]
        answers = [certificate(law) for law in laws]
        if None in answers:
            print(name, 'No certificate', answers)
            continue
        n = max(a[0] for a in answers)
        print(name, *answers[0], *answers[1], n, 12*n,
              *(abs(m) > g for m, g in zip(means, guard)))


if __name__ == '__main__':
    main()
