"""Exact counts of ordered samples with replacement."""
from collections import Counter
from math import gcd


def lattice(scores):
    """Return frequency polynomial terms and greatest allowed index for sum <= 0.

    A negative minimum and a positive maximum are required here.
    """
    low = min(scores)
    step = gcd(*(x - low for x in scores))
    limit, remainder = divmod(-len(scores) * low, step)
    terms = Counter((x - low) // step for x in scores)
    return terms, limit, remainder == 0


def coefficients(terms, draws, limit):
    """Coefficients of P**draws up to limit, P[i] = terms[i].

    P Q' = draws P' Q for Q=P**draws. Comparing degrees k-1
    gives the recurrence below. No floating point probabilities.
    """
    a = terms[0]
    support = sorted((i, freq, (draws + 1) * i) for i, freq in terms.items()
                     if 0 < i <= limit)
    if limit > 200_000 or limit * len(support) > 6_000_000:
        raise ValueError('score lattice too wide for exact count, use fewer groups or coarser units')
    values = [a ** draws]
    for k in range(1, limit + 1):
        total = 0
        for i, freq, shift in support:
            if i > k:
                break
            total += (shift - k) * freq * values[k - i]
        value, residue = divmod(total, k * a)
        if residue or value < 0:
            raise ArithmeticError('invalid polynomial coefficient')
        values.append(value)
    return values


def nonpositive(scores):
    """Number <= 0, number exactly 0, over n**n draws of size n."""
    n = len(scores)
    if not 2 <= n <= 200 or any(type(x) is not int for x in scores):
        raise ValueError('expected 2 to 200 integer residuals')
    zero = scores.count(0) ** n
    if min(scores) >= 0:
        return zero, zero
    if max(scores) <= 0:
        return n ** n, zero
    # Count toward the nearer extreme. Reversing the tail retains the tie.
    reverse = -min(scores) > max(scores)
    terms, limit, aligned = lattice([-x for x in scores] if reverse else scores)
    counts = coefficients(terms, n, limit)
    equal = counts[-1] if aligned else 0
    mass = sum(counts)
    if reverse:
        mass = n ** n - mass + equal
    if not 0 <= equal <= mass <= n ** n:
        raise ArithmeticError('tail count outside sample space')
    return mass, equal
