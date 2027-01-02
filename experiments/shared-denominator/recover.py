"""T-4554. Exact finite-population recovery contrasts for any number of lists."""
from fractions import Fraction as F
from itertools import permutations, product


def summaries(t):
    """t[S-1] counts the pulses carried by exactly the bitmask S."""
    size = len(t) + 1
    m = size.bit_length() - 1
    assert size == 1 << m and m >= 2 and all(isinstance(c, int) and c >= 0 for c in t)
    def n(mask):
        return sum(c for s, c in enumerate(t, 1) if s & mask == mask)
    a = [n(1 << i) for i in range(m)]
    assert min(a) > 0
    return max(sum(t), max(a)+1), tuple(
        (a[i], a[j], n(1 << i | 1 << j)) for i, j in permutations(range(m), 2))


def delta(N, row):
    a, b, h = row
    return F(h, a) - F(b-h, N-a)


def minimum(L, rows):
    """Return infimum, smallest optimizing total, or None for a limit."""
    if not any(h for a, b, h in rows):
        return F(0), None
    def slope_test(n):
        d = [delta(n, r) for r in rows]
        return min(d) + max(d) >= 0
    def worst(n):
        return max(abs(delta(n, r)) for r in rows)
    lo = hi = L
    while not slope_test(hi):
        lo, hi = hi, 2 * hi
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if slope_test(mid):
            hi = mid
        else:
            lo = mid
    opt = min(worst(lo), worst(hi))
    # A constant positive envelope can produce an arbitrarily long tie.
    # Find the first N at which every negative deviation is tolerable.
    first = max([L] + [a + ceil(F(b-h, 1)/(opt+F(h, a)))
                       for a, b, h in rows if opt or h])
    assert worst(first) == opt
    return opt, first


def ceil(x):
    return -(-x.numerator // x.denominator)


def scores(t):
    L, rows = summaries(t)
    err, N = minimum(L, rows)
    independent = max(minimum(L, (r,))[0] for r in rows)
    return err, N, independent


def show(title, t):
    D, N, separate = scores(t)
    print(title, 'cells', *t, 'minimum', D, 'total', N, 'separate', separate)
    if N is not None:
        print('signed', *(delta(N, r) for r in summaries(t)[1]))


def examples():
    show('four visible', (0, 0, 1, 1, 1, 1, 0))
    for t in product(range(1, 5), repeat=7):
        L, rows = summaries(t)
        ratios = {F(a*b, h) for a, b, h in rows}
        if len(ratios)>1 and min(ratios)>=L and all(x.denominator==1 for x in ratios):
            show('all patterns', t)
            break
    else:
        raise AssertionError('no example')
    show('even parity', (0, 0, 1, 0, 1, 1, 0))
    show('complete overlap given a miss', (0, 0, 0, 0, 0, 0, 3))
    show('disjoint', (1, 1, 0, 1, 0, 0, 0))


if __name__ == '__main__':
    examples()
