"""Exact signed sums for the shortest-window trace construction in T-4245.

Run with Python 3.11+ and assertions enabled. No data or local imports.
Matrices are in row-major order in the original two hidden states.
"""
from fractions import Fraction as Fr
from itertools import product

I = (1, 0, 0, 1)
ZERO = (0,) * 4
ONE = (1, 1)
SCORES = ((0, 1), (1, 0), (-1, 1))


def add(x, y, sign=1):
    return tuple(a + sign * b for a, b in zip(x, y, strict=True))


def prob(p, weights):
    return tuple(a * b for a, b in zip(p, weights, strict=True))


def mul(x, y):
    a, b, c, d = x
    e, f, g, h = y
    return a*e+b*g, a*f+b*h, c*e+d*g, c*f+d*h


def apply(mat, col):
    a, b, c, d = mat
    x, y = col
    return a*x+b*y, c*x+d*y


def mean(row, col):
    return sum(prob(row, col))


def det(x):
    return x[0]*x[3] - x[1]*x[2]


def inverse(x):
    a, b, c, d = x
    return tuple(Fr(i, det(x)) for i in (d, -b, -c, a))


def laws():
    # The original four levels, with both orientations of the mark contrast.
    for lam, orientation in product(
        (Fr(-1,32), Fr(1,16), Fr(1,64), Fr(5,32)), (1, -1)
    ):
        a, b = (Fr(1,4) + lam)/2, (Fr(1,4) - lam)/2
        miss = a, b, b, a
        m = Fr(2,5), Fr(1,4), Fr(1,4), Fr(1,10)
        if orientation < 0:
            m = m[2:] + m[:2]
        r = add(I, miss, -1)
        yield miss, mul(r, add((Fr(1,2),)*4, m, -1)), mul(r, m)
    # Symmetric and asymmetric transition, miss and marking laws.
    for a, b in product((Fr(1,4), Fr(3,4)), repeat=2):
        p = 1-a, a, b, 1-b
        for weights in ((1,2,2,1), (2,1,1,2), (2,2,2,2)):
            miss = prob(p, tuple(Fr(i,4) for i in weights))
            direct = add(p, miss, -1)
            for odds in ((1,3,4,2), (4,1,4,1), (Fr(5,2),)*4):
                one = prob(direct, tuple(Fr(i,5) for i in odds))
                yield miss, add(direct, one, -1), one

    # q = 1/10 with two singular score operators. The third is essential.
    p = tuple(Fr(i,20) for i in (11, 9, 9, 11))
    one = tuple(Fr(i,20) for i in (9, 6, 3, 2))
    yield ZERO, add(p, one, -1), one


def check_positions(n, j):
    """Expand all length choices, counting sign and placement multiplicities."""
    positions = set()
    count = 0
    shortest, longest = 3*n+5, 0
    for use_one in product((0, 1), repeat=n-1):
        traces = sum(use_one)
        for keep_q in product((0, 1), repeat=j+1):
            # Two commutators and all trace placements, A and the leading B.
            length = 4 + traces + 1 + keep_q[0]
            before = []
            for slot in range(1, n+1):
                if slot <= j:
                    before.append(length)
                    length += keep_q[slot]
                if slot < n:
                    length += 2 - use_one[slot-1]
            length += 1  # final A
            assert len(set(before)) == j
            assert all(0 < index < length for index in before)
            assert length <= 2*n + j + 5
            positions.add(tuple(before))
            shortest = min(shortest, length)
            longest = max(longest, length)
            count += 4 * 2**traces  # two commutators, either side per trace
    assert count == 4 * 3**(n-1) * 2**(j+1)
    assert (shortest, longest) == (2*n+4, 2*n+j+5)
    return len(positions), 3*count, longest


def signed_sum(w, q, direct, a, scored_direct, n, j):
    """Sum expansions by the number of transfers to the first commutator.

    A tail is two columns concatenated. The first is its ordinary signed
    probability given either starting state. The second requires adjacency
    at the first mark of the tail, using only direct transition outcomes.
    A checked tail loses its second column until a new mark is prepended.
    """
    def mark(tail):
        return apply(a, tail[:2]) + apply(scored_direct, tail[:2])

    def difference(tail):
        assert len(tail) == 4
        prefixed = apply(q, tail[:2]) + apply(direct, tail[:2])
        return add(tail, prefixed, -1)

    sums = [mark(ONE)]
    for slot in range(n, 0, -1):
        if slot < n:
            # At the slot choose -AA or one A and a trace on the prefix.
            more = [ZERO] * (len(sums)+1)
            for k, tail in enumerate(sums):
                once = mark(tail)
                more[k] = add(more[k], mark(once), -1)
                more[k+1] = add(more[k+1], once)
            sums = more
        if slot <= j:
            # Pick the adjacency column after expanding I-Q.
            sums = [difference(tail)[2:] for tail in sums]

    # Sum all traces by placing A on either side each time.
    c = add(mul(a, q), mul(q, a), -1)
    u = c
    value = 0
    assert len(sums) == n
    for tail in sums:
        # No adjacency is required before the leading B. Its right
        # neighbor can itself be a check, leaving only an ordinary column.
        right = apply(a, add(tail[:2], apply(q, tail[:2]), -1))
        value -= mean(w, apply(u, apply(c, right)))
        u = add(mul(a, u), mul(u, a))
    return value


def evaluate(law, n):
    miss, d0, d1 = law
    direct = add(d0, d1)
    p = add(miss, direct)
    assert min(miss + d0 + d1) >= 0 and min(p[1:3]) > 0
    assert apply(p, ONE) == ONE and max(apply(miss, ONE)) < 1
    lam = p[0] + p[3] - 1
    renewal = inverse(add(I, miss, -1))
    q = mul(renewal, direct)
    assert min(q) >= 0 and apply(q, ONE) == ONE
    gap = q[1] + q[2]  # 1 minus the second retained eigenvalue
    w = q[2]/gap, q[1]/gap
    weights = []
    nonzero = 0
    for s0, s1 in SCORES:
        direct_score = tuple(s0*x + s1*y for x, y in zip(d0, d1, strict=True))
        a = mul(renewal, direct_score)
        h = mean(w, apply(a, apply(a, ONE))) - mean(w, apply(a, ONE))**2
        if not weights:
            orientation = (h > 0) - (h < 0)
        weight = gap**3 * h**2 * det(a)**(n-1)
        assert weight >= 0
        weights.append(weight)
        for j in range(n+1):
            actual = signed_sum(w, q, direct, a, direct_score, n, j)
            assert actual == weight * (1-lam)**j
            nonzero += int(actual != 0)
    assert bool(sum(weights)) == bool(orientation)
    return orientation, nonzero, sum(weights[:2]) == 0 < weights[2]


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    suite = list(laws())
    print("Synthetic laws", len(suite))
    for n in (3, 5, 7):
        results = [evaluate(law, n) for law in suite]
        assert results[-1][2]
        counts = [sum(x[0] == side for x in results) for side in (-1, 0, 1)]
        assert all(counts)
        print(f"n={n}  r={(n+1)//2}  largest window={3*n+5}")
        print("  negative, zero, positive covariance", *counts)
        print("  third score essential", sum(x[2] for x in results))
        print("  exact matches", len(suite) * 3 * (n+1),
              "nonzero", sum(x[1] for x in results))
        print("  j, distinct gap sets, signed terms over three scores, longest")
        for j in range(n+1):
            print(" ", j, *check_positions(n, j))


if __name__ == "__main__":
    main()
