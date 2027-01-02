"""Joint moments for preselected windows. See adaptive.md.

Use only when the verified adjacency bit is available for any gap
the policy may request. A missing answer is an error. Do not drop the
window, change policy, or substitute zero for an unknown bit.
"""

from fractions import Fraction
from math import isqrt
from typing import NamedTuple


class Choice(NamedTuple):
    gap: int
    missed: tuple
    adjacent: tuple


def _bit(x):
    if type(x) not in (int, bool) or x not in (0, 1):
        raise ValueError("use binary integer scores or answers")
    return int(x)


def design(bits, r=2):
    """Plan a decision tree from marks alone. Each gap is one-based.

    Returns a tuple of 2r scores or a Choice node. At most 2r-1 queries
    on a path. Worst-case preparation is exponential. Use for small r.
    """
    if type(r) is not int or r < 1:
        raise ValueError("r must be a positive integer")
    x = tuple(map(_bit, bits))
    if len(x) != 10*r - 1:
        raise ValueError("need exactly 10r-1 retained scores")

    def diff(t):
        return x[t] - x[t+1]

    def visit(t, n, state):
        factor, prefix = state
        first = factor * diff(t)
        if not first:
            return prefix + (0,) * n
        current = first * diff(t+2)
        for i in range(t+4, t+4*n, 2):
            current *= diff(i)
        out = prefix + (current,)
        if n == 1:
            return out
        a = visit(t+4, n-1, (first * diff(t+2), out))
        b = visit(t+5, n-1, (first * diff(t+3), out))
        if a == b:
            return a
        return Choice(t+2, a, b)

    return visit(0, 2*r, (1, ()))


def read(tree, verify):
    """verify(g) must return true adjacency after retained mark g."""
    while isinstance(tree, Choice):
        adjacent = _bit(verify(tree.gap))
        tree = tree.adjacent if adjacent else tree.missed
    return tree


def radii(n, counts, alpha=Fraction(1, 20)):
    """Simultaneous half-widths for the means of scores 1,...,2r-1.

    Each pair of counts contains (positive, negative) scores. Include
    zero scores in the common denominator n. Assumes iid windows.
    """
    counts = tuple(counts)
    if type(n) is not int or n < 1 or len(counts) % 2 != 1:
        raise ValueError("positive n and odd positive number of moments required")
    if type(alpha) is not Fraction or not 0 < alpha < 1:
        raise ValueError("supply an exact rational error budget")
    c = 1
    while Fraction(27, 10)**c * alpha < 4*len(counts):
        c += 1
    result = []
    for pos, neg in counts:
        if not all(type(v) is int and v >= 0 for v in (pos, neg)) or pos + neg > n:
            raise ValueError("invalid score counts")
        radius = 2*c + 2*sum(isqrt(c*v) + (isqrt(c*v)**2 < c*v) for v in (pos, neg))
        result.append(Fraction(radius, n))
    return tuple(result)


def signs(n, counts, polynomials, alpha=Fraction(1, 20)):
    """Return certified lambda signs. Empty output means abstain.

    Supply low-to-high integer or rational coefficients for each p.
    The same simultaneous bounds cover even data-chosen polynomials.
    """
    counts = tuple(counts)
    errors = radii(n, counts, alpha)
    r = (len(counts) + 1) // 2
    means = [Fraction(a-b, n) for a, b in counts]
    found = set()
    for poly in polynomials:
        p = tuple(poly)
        if len(p) > r or not p or not all(type(x) in (int, Fraction) for x in p):
            raise ValueError("need exact coefficients up to degree r-1")
        q = [0] * len(counts)
        for i, x in enumerate(p):
            for j, y in enumerate(p):
                q[i+j] += x*y
        value = sum(m*x for m, x in zip(means, q))
        margin = sum(e*abs(x) for e, x in zip(errors, q))
        if value > margin:
            found.add(1)
        if value < -margin:
            found.add(-1)
    return found
