"""T-4911. Recalculate full schedules by direct placement of defective packets."""
from fractions import Fraction as Q
from functools import cache
from math import comb
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "audit-packets"))
from decision import boundaries, fixed_counts, mix


@cache
def prefix(n, k, t, f):
    """Mass of one specified length-t word with f flags at sensitivity 4/5."""
    assert 0 <= f <= t <= n and 0 <= k <= n
    if f > k:
        return Q()
    # j = number of defective unflagged packets in this prefix.
    numerator = sum(comb(t-f, j) * comb(n-t, k-f-j) * 5**(k-f-j)
                    for j in range(k-f+1))
    return Q(4**f * numerator, 5**k * comb(n, k))


def schedule(n, design):
    """Earliest permitted time at each flag count by likelihood-ratio monotonicity."""
    result = []
    for f in range(design//4 + 1):
        def passes(t):
            return (prefix(n, 0, t, f) + prefix(n, design//4, t, f)
                    >= 40 * prefix(n, design, t, f))
        lo, hi = max(1, f), n+1
        while lo < hi:
            middle = (lo+hi)//2
            if passes(middle):
                hi = middle
            else:
                lo = middle+1
        if lo > n:
            break
        assert passes(lo) and (lo == max(1, f) or not passes(lo-1))
        result.append(lo)
    assert result == sorted(result) and result
    return result


def crossings(looks):
    """Count first-passage prefixes, jumping from threshold to threshold."""
    # A surviving prefix with more flags than the last threshold can never pass.
    alive = [1] + [0]*(len(looks)-1)
    last = 0
    for f, t in enumerate(looks):
        added = t-last
        new = [sum(v*comb(added, j-i) for i, v in enumerate(alive[:j+1]))
               for j in range(len(looks))]
        assert all(x == 0 for x in new[:f])
        yield new[f]
        new[f] = 0
        alive, last = new, t


def evaluate(n, design, actuals):
    looks = schedule(n, design)
    counts = list(crossings(looks))
    # Independently reproduce using all time steps and a binomial mixture over
    # the number of flags in the complete random permutation (T-4420).
    reference = boundaries(n, design, Q(4, 5))[20]
    assert all(b == sum(t <= i for t in looks) - 1 for i, b in enumerate(reference))
    table = fixed_counts(reference, max(actuals))
    print("N", n, "| design K", design, "| earliest looks from 0 flags", *looks)
    for actual in actuals:
        terms = [ways * prefix(n, actual, t, f)
                 for f, (ways, t) in enumerate(zip(counts, looks, strict=True))]
        risk = sum(terms)
        assert risk == mix(table, actual, Q(4, 5))
        print("  actual K", actual, "| first clean", f"{float(terms[0]):.9f}",
              "| later", f"{float(risk-terms[0]):.9f}", "| all", f"{float(risk):.9f}",
              "| exceeds 5%", risk > Q(1, 20))


if __name__ == "__main__":
    for n in (2829, 2863):
        evaluate(n, 78, (78, 77))
        evaluate(n, 77, (77,))
    for n in (1563, 1597):
        evaluate(n, 45, (45,))
