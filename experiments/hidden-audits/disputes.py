"""Known balanced assignment. A separate sequential test auditing only disputes."""
from fractions import Fraction as Q
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import budget


def tail(n, k, prob):
    """Integer recurrence for a binomial upper tail, including k."""
    a, d = prob.numerator, prob.denominator
    b = d-a
    term, total = a**n, 0
    for j in range(n, k-1, -1):
        total += term
        if j != k:
            term, remainder = divmod(term*j*b, (n-j+1)*a)
            assert not remainder
    return Q(total, d**n)


def critical(n):
    def passes(k):
        return 31**k * 19**(n-k) >= 20 * 30**k * 20**(n-k)
    lo, hi = 0, n
    assert not passes(lo) and passes(hi)
    while hi-lo > 1:
        mid = (lo+hi)//2
        if passes(mid):
            hi = mid
        else:
            lo = mid
    return hi


def evaluate(n, cap):
    a, d, h, b = budget.laws(Q(1, 2))
    charge = sum(d) + sum(h)
    # The independent reporting coin has chances 1, 0 or 1/5.
    prob = sum(a) + d[0] + h[0] + (h[1] + sum(b))/5
    k = critical(n)
    terminal = tail(n, k, prob)
    exhausted = tail(n, cap, charge)
    under_null = tail(n, k, Q(3, 5))
    assert under_null <= Q(1, 20)
    certified = max(Q(0), terminal-exhausted)
    print(f'questions {n}, cap {cap}, success p={prob}, threshold {k},'
          f' planned paid={float(n*charge):.4f}')
    print(f'  terminal={float(terminal):.8f} charge tail={float(exhausted):.8f}'
          f' lower={float(certified):.8f} at least 80%={certified >= Q(4, 5)}')


if __name__ == '__main__':
    for n, cap in ((2500, 200), (5000, 350), (7500, 500)):
        evaluate(n, cap)
