"""An independent check of signed observable events in regime-audits.

Run with Python 3.11+ and no external files. All quantities are fractions.
The event engine consumes only F and the two immediate detection tables.
Performed by: @weals-theater with OpenAI Codex.
"""
from fractions import Fraction as Z
from itertools import product
from math import comb


def table(values):
    a, b, c, d = map(Z, values)
    return ((a, b), (c, d))


def together(a, b):
    return tuple(tuple(x+y for x, y in zip(aa, bb)) for aa, bb in zip(a, b))


def split_law(p, misses, marks):
    lost = [x*y for x, y in zip(p, misses)]
    first = [x-y for x, y in zip(p, lost)]
    return (table(lost), table(x*(1-z) for x, z in zip(first, marks)),
            table(x*z for x, z in zip(first, marks)))


def flat_family(lam):
    # All constructions here are in the original coordinates of the true states.
    a = (Z(1, 4)+lam)/2
    b = Z(1, 4)-a
    left, right, low = Z(2, 5), Z(1, 4), Z(1, 10)
    one = [[left, right], [right, low]]
    zero = [[low, right], [right, left]]

    def immediate(block):
        return table((1-a)*block[i][j] - b*block[1-i][j]
                     for i in range(2) for j in range(2))
    return table((a, b, b, a)), immediate(zero), immediate(one)


def observable_blocks(use_check):
    # A and B denote the marks in the first pair and C and D those in the last.
    # Only unequal pairs can contribute. A bit is attached to the arriving mark.
    for a, c in product(range(2), repeat=2):
        b, d = 1-a, 1-c
        sign = (a-b)*(c-d)
        first = ((a, None), (b, None))
        if not use_check:
            yield sign, first + ((c, None), (d, None))
        else:
            yield sign, first + ((c, 0), (d, None))
            for middle in (0, 1):
                yield sign, first + ((middle, None), (c, 1), (d, None))


def event_payoffs(law):
    """First-step conditioning, with the original hidden state as the sole memory.

    An immediate detection at a checked gap certifies adjacency. A verified
    failure requires a missed transition followed by unrestricted waiting.
    No eigenvalue, covariance, predicted moment or stationary retained matrix
    is used in this function.
    """
    f, no, yes = law
    detected = together(no, yes)
    p = together(detected, f)
    for branch in law:
        assert all(x >= 0 for row in branch for x in row)
    assert all(sum(row) == 1 for row in p) and p[0][1] > 0 and p[1][0] > 0
    assert max(map(sum, f)) < 1  # sufficient in the tested panel
    # True stationary masses up to a common factor. Weight by a detection.
    prior = p[1][0], p[0][1]
    receiver = [sum(prior[i]*detected[i][j] for i in range(2)) for j in range(2)]

    def step(suffix, mark, answer):
        now = [sum(x*y for x, y in zip(row, suffix)) for row in (no, yes)[mark]]
        if answer == 1:
            return now
        # Starting from i, either detect now or miss and restart from the new state.
        # Solve u[0] = now[0] + f00*u[0] + f01*u[1] by scalar elimination.
        factor = f[1][0] / (1 - f[0][0])
        u1 = (now[1] + factor*now[0]) / (1 - f[1][1] - factor*f[0][1])
        u0 = (now[0] + f[0][1]*u1) / (1 - f[0][0])
        if answer is None:
            return u0, u1
        assert answer == 0
        return [r[0]*u0 + r[1]*u1 for r in f]

    def prepend(suffix, use_check):
        combined = [Z(0), Z(0)]
        for sign, word in observable_blocks(use_check):
            values = suffix
            for mark, answer in reversed(word):
                values = step(values, mark, answer)
            for i in (0, 1):
                combined[i] += sign*values[i]
        return combined

    scores = []
    for j in range(4):
        values = (Z(1), Z(1))
        for audited in reversed([False]*(4-j) + [True]*j):
            values = prepend(values, audited)
        scores.append(sum(x*y for x, y in zip(receiver, values)) / sum(receiver))
    return tuple(scores)


def analytic_parameters(law):
    """Right side only. Obtain q by a determinant and k by a stationary pair count."""
    f, no, yes = law
    detected = together(no, yes)
    p = together(detected, f)
    lam = 1-p[0][1]-p[1][0]
    det = (1-f[0][0])*(1-f[1][1]) - f[0][1]*f[1][0]
    q = (detected[0][0]*detected[1][1] - detected[1][0]*detected[0][1]) / det
    # True-state stationary probability ratio pi[1]/pi[0].
    ratio = p[0][1] / p[1][0]
    rate = sum(detected[0]) + ratio*sum(detected[1])
    end0 = yes[0][0] + ratio*yes[1][0]
    end1 = yes[0][1] + ratio*yes[1][1]
    marginal = (end0+end1) / rate
    left = end0*(1-f[1][1]) + end1*f[1][0]
    right = end0*f[0][1] + end1*(1-f[0][0])
    joint = (left*sum(yes[0]) + right*sum(yes[1])) / (det*rate)
    k = -(1-q)**2*(joint-marginal**2)
    return lam, q, k


def check(law):
    measured = event_payoffs(law)
    lam, q, k = analytic_parameters(law)
    for j, value in enumerate(measured):
        if not isinstance(value, Z) or value != k**4 * lam**j:
            raise ArithmeticError((law, j, value, lam, q, k))
    return lam, q, k, measured


def check_grid():
    total = zero = invisible = differing = nonzero = 0
    misses = [(1, 2, 2, 1), (2, 1, 1, 2), (2, 2, 2, 2)]
    scores = [[Z(n, 5) for n in ns] for ns in ((1, 3, 4, 2), (4, 1, 4, 1))]
    scores.append([Z(1, 2)]*4)
    for (a, b), pattern, marks in product(product((1, 3), repeat=2), misses, scores):
        p = [Z(x, 4) for x in (4-a, a, b, 4-b)]
        lam, q, k, values = check(split_law(p, [Z(x, 4) for x in pattern], marks))
        total += 1
        zero += int(q == 0)
        invisible += int(k == 0)
        nonzero += int(all(values))
        differing += int(lam != q)
        if len(set(marks)) == 1:
            assert not any(values)
    print("grid laws", total, "zero q", zero, "zero k", invisible,
          "q differs from lambda", differing, "all four nonzero", nonzero)
    return total


def check_family():
    # The four original examples and the two ends of the proposed interval.
    count = 0
    for theta in (Z(-1), Z(2), Z(1, 2), Z(5), Z(-8), Z(8)):
        lam, q, k, values = check(flat_family(theta/32))
        assert lam == theta/32 and q == 0 and k == -Z(9, 400)
        print("family", lam, "observed", *values)
        count += 1
    return count


def split_binomial(n):
    denominator = 2**(n-1)
    values = [Z(2*i-1, 8*n+8) for i in range(n+1)]
    weights = [Z(comb(n, i), denominator) for i in range(n+1)]
    both = []
    for parity in (0, 1):
        ids = range(parity, n+1, 2)
        assert sum(weights[i] for i in ids) == 1
        both.append([sum(weights[i]*values[i]**j for i in ids) for j in range(n+1)])
    a, b = both
    assert a[:-1] == b[:-1] and a[-1] != b[-1]
    return values, a, b


def check_budget():
    total = 0
    for n in [4] + list(range(3, 16, 2)):
        values, a, b = split_binomial(n)
        assert values[0] < 0 and min(values[1:]) > 0
        for parameter in values:
            lam, q, k, _ = check(flat_family(parameter))
            assert lam == parameter and q == 0 and k == -Z(9, 400)
            total += 1
        if n == 4:
            print("n=4 identical moments", *a[:-1],
                  "raw moment determinant", a[1]*a[3] - a[2]**2)
            assert a[1]*a[3] > a[2]**2
    print("finite-difference laws with multiplicities", total)
    return total


def sizes():
    words = [list(observable_blocks(flag)) for flag in (False, True)]
    for j in range(4):
        count, largest = 0, 0
        for term in product(*([words[0]]*(4-j) + [words[1]]*j)):
            word = [item for _, w in term for item in w]
            assert word[0][1] is None
            assert sum(a is not None for x, a in word) == j
            largest = max(largest, len(word))
            count += 1
        assert count == 256 * 3**j and largest == 16+j
        print("audits", j, "signed words", count, "max length", largest)


if __name__ == "__main__":
    sizes()
    n = check_grid() + check_family() + check_budget()
    print("law entries", n, "exact observable equalities", 4*n)
