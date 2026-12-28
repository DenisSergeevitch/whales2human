"""Exact paired-comparison tails, allowing bounded mistakes and hidden routes."""
from fractions import Fraction as R
from functools import lru_cache
from itertools import product
from math import comb, factorial, prod

GAMMA = R(2)
ALPHA = R(1, 40)


def support(table, odds):
    """Weights indexed by the common shift from the observed forward counts."""
    x, y = table[:3], table[3:6]
    N = [a+b for a, b in zip(x, y)]
    mass = {t: odds**(t+x[2])*prod(comb(n, a+t) for n, a in zip(N, x))
            for t in range(-min(x), min(y)+1)}
    return {t: w/sum(mass.values()) for t, w in mass.items()}


@lru_cache(None)
def upper(table):
    law = support(table, GAMMA)
    answer = sum(p for t, p in law.items() if t >= 0)
    # Independent check from the local recurrence for adjacent allocations.
    x, y = table[:3], table[3:6]
    w, all_, tail = R(1), R(0), R(0)
    for t in range(-min(x), min(y)+1):
        all_ += w
        if t >= 0:
            tail += w
        w *= GAMMA*R(prod(b-t for b in y), prod(a+t+1 for a in x))
    assert answer == tail/all_
    return answer


def reverse(table):
    return table[3:6]+table[:3]+table[6:]


def shift(table, t):
    return tuple(x+t for x in table[:3])+tuple(y-t for y in table[3:6])+table[6:]


def edits(tables, remove):
    out = set(tables)
    for table in tables:
        for i, original in enumerate(table):
            if original:
                for j in ([-1] if remove else range(7)):
                    out.add(tuple(x-(i==l)+(j==l) for l, x in enumerate(table)))
    return out


def robust(table, e, k):
    states = {table}
    for _ in range(e):
        states = edits(states, False)
    for _ in range(k):
        states = edits(states, True)
    p = max(map(upper, states))
    q = max(upper(reverse(a)) for a in states)
    print(e, k, len(states), p, q, 'forward' if p <= ALPHA < q else
          'reverse' if q <= ALPHA < p else 'abstain')


def power(table):
    for odds in (GAMMA, R(8)):
        law = support(table, odds)
        report = sum(p for t, p in law.items() if upper(shift(table, t)) <= ALPHA)
        # Compare with explicit multinomial enumeration on the conditional support.
        x, y = table[:3], table[3:6]
        N = [a+b for a, b in zip(x, y)]
        count, tail = R(0), R(0)
        for trial in product(*(range(n+1) for n in N)):
            if len(set(a-b for a, b in zip(x, trial))) != 1:
                continue
            cells = trial+tuple(n-a for n, a in zip(N, trial))
            mass = odds**trial[2]/prod(factorial(k) for k in cells)
            count += mass
            if upper(cells+(0,)) <= ALPHA:
                tail += mass
        assert report == tail/count
        print('odds, conditional rejection probability', odds, report, float(report))


if __name__ == '__main__':
    first = (12, 11, 10, 3, 4, 5, 0)
    second = (9, 8, 9, 5, 4, 5, 0)
    for example in (first, second):
        print('observed', example)
        for budget in ((0, 0), (0, 2), (1, 2)):
            robust(example, *budget)
    power(first)
