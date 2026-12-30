"""Exact synthetic checks for an encounter mean and repeated sign votes."""

from fractions import Fraction as Q
from functools import cache
from itertools import product
from math import comb


def limits(k, n, g, sizes=None):
    """Sharp extrema of the equally weighted mean over g nonempty groups."""
    if any(type(x) is not int for x in (k, n, g)) or not (0 <= k <= n and 1 <= g <= n):
        raise ValueError("need integer successes 0..n and groups 1..n")
    if sizes is None:
        # One group can hold at most n-g+1 observations.
        def low(s):
            cap = n - g + 1
            return Q(s, cap * g) if s <= cap else Q(g - (n - s), g)
    else:
        ordered = list(sizes)
        if (len(ordered) != g or any(type(x) is not int or x < 1 for x in ordered)
                or sum(ordered) != n):
            raise ValueError("positive group sizes must match n and g")
        ordered.sort(reverse=True)

        def low(s):
            value = Q()
            for m in ordered:
                take = min(m, s)
                value += Q(take, m)
                s -= take
                if not s:
                    break
            return value / g

    return low(k), 1 - low(n - k)


def compositions(n):
    if not n:
        yield ()
        return
    for m in range(1, n + 1):
        for rest in compositions(n - m):
            yield (m,) + rest


@cache
def recursive(n, k, g):
    """Independent check. Split off each possible first group, optimize the sum."""
    if g == 1:
        return Q(k, n), Q(k, n)
    values = []
    for m in range(1, n - g + 2):
        for h in range(max(0, k - n + m), min(k, m) + 1):
            for bound in recursive(n - m, k - h, g - 1):
                values.append(Q(h, m) + bound)
    return min(values), max(values)


def check_limits():
    fixed = free = extra = 0
    for n in range(1, 11):
        by_count = {}
        for sizes in compositions(n):
            g = len(sizes)
            seen = {}
            for hits in product(*(range(m + 1) for m in sizes)):
                rate = sum(Q(h, m) for h, m in zip(hits, sizes)) / g
                k = sum(hits)
                seen.setdefault(k, set()).add(rate)
                by_count.setdefault((g, k), set()).add(rate)
            for k, values in seen.items():
                assert limits(k, n, g, sizes) == (min(values), max(values))
                fixed += 1
        for (g, k), values in by_count.items():
            assert limits(k, n, g) == (min(values), max(values))
            free += 1
    for n in range(1, 19):
        for g in range(1, n + 1):
            for k in range(n + 1):
                assert limits(k, n, g) == tuple(x / g for x in recursive(n, k, g))
                extra += int(n > 10)
    for args in [(0, 0, 0), (-1, 1, 1), (1, 1, 2), (1, 1, 1, [0]),
                 (1, 2, 1, [1]), (1, 2, 1, [1, 1]), (True, 1, 1)]:
        try:
            limits(*args)
        except ValueError:
            continue
        raise AssertionError(args)
    assert (fixed, free, extra) == (10240, 440, 1840)
    print("Extrema verified (known, unknown, extra unknown):", fixed, free, extra)
    assert limits(6, 10, 2, [2, 8]) == (Q(3, 8), Q(3, 4))
    assert limits(6, 10, 2) == (Q(1, 3), Q(7, 9))
    assert limits(6, 10, 2, [5, 5]) == (Q(3, 5), Q(3, 5))
    for sizes in (None, [2, 8], [5, 5]):
        print("6/10, sizes", sizes, "low and high", *limits(6, 10, 2, sizes))


def sign_check(copies, expected):
    """20 independent signs. Copies affect the cutoff, never the probability law."""
    n = 20 * copies
    weights = [comb(n, i) for i in range(n + 1)]
    reject = []
    for k in range(21):
        r = copies * k
        tail = 2 * sum(weights[:min(r, n - r) + 1])
        # Cross-check by including all outcomes no more probable than r.
        by_mass = sum(w for w in weights if w <= weights[r])
        assert min(tail, 2**n) == by_mass
        reject.append(20 * tail <= 2**n)
    count = sum(comb(20, k) for k in range(21) if reject[k])
    assert count == expected == sum(reject[i.bit_count()] for i in range(2**20))
    power = sum(Q(comb(20, k) * 3**k, 4**20) for k in range(21) if reject[k])
    print(f"{copies} vote(s) per encounter, reject at k =", [k for k in range(21) if reject[k]])
    print(f"Null {count}/{2**20} = {count / 2**20:.4%}, power at 3/4 = {float(power):.4%}")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("run without -O")
    check_limits()
    sign_check(1, 43400)
    sign_check(4, 275960)
    print("All checks passed.")
