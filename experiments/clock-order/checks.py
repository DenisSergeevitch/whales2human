"""Check the converse against direct feasibility on small synthetic orders."""
import sys
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from clock import matrix, limits
from joint import certify


def generated():
    a = (10, 20, 30)

    def classify(b, d):
        # Nonlinear changes of pace, common to both roles in each repetition.
        p = matrix([x*x for x in a], [x*x for x in b])
        q = matrix([x**3 for x in a], [x**3 for x in d])
        return tuple(value > 0 for value, _ in limits(p, q)[:2])

    assert classify((9, 22, 35), (11, 24, 37)) == (False, False)
    assert classify((9, 22, 35), (11, 18, 25)) == (True, False)
    assert classify((11, 19, 31), (9, 21, 29)) == (True, True)


def orders(n, m):
    for a in combinations(range(n + m), n):
        yield matrix(tuple(map(F, a)), tuple(F(i) for i in range(n + m) if i not in a))


def direct(n, m, p, q, error, scale):
    # Variables x_i, y_j, offset. Order q uses B = offset + scale * y_j.
    h = [[(i+1, 1), (i, -1)] for i in range(n + m - 1) if i != n-1]
    for event, matrix_ in enumerate((p, q)):
        for (i, j), d in matrix_.items():
            if abs(d) > 2 * error:
                s = 1 if d > 0 else -1
                row = [(i-1, -s), (n+j-1, s * (scale if event else 1))]
                if event:
                    row.append((n+m, s))
                h.append(row)
    return certify(h, n + m + 1)


if __name__ == "__main__":
    generated()
    for error in (0, F(1, 2)):
        cases = Counter()
        for n, m in product((3, 4), repeat=2):
            for p, q in combinations(orders(n, m), 2):
                # The two orders may be exchanged. Equal orders always fit.
                rigid, rates = [value <= error for value, _ in limits(p, q)[:2]]
                same = direct(n, m, p, q, error, 1)
                flexible = same or any(direct(n, m, p, q, error, k) for k in (2, F(1, 2)))
                assert (rigid, rates) == (same, flexible)
                cases[rigid, rates] += 1
        print("error", error, "cases", sum(cases.values()), cases)
