"""Pure-integer mass calculations for the two-block experiment."""
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
import json
from math import comb, log
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE, POWER = F(1, 20), F(4, 5)


def counts():
    raw = (HERE.parent / "choice-information/expected.json").read_bytes()
    if sha256(raw).hexdigest() != "fa75384fb330fedba21f7f6278eaf7d9d9db3f47b90a7b23c842450d97f8d80d":
        raise ValueError("Schedule digest has changed")
    ledger = json.loads(raw)
    field = "primary/donor/active"
    schedule = ledger["earlier_end"][field]
    details = ledger["renewal_details"][field]
    assert details["largest_by_method"]["end"] == "2015-03-02"
    assert details["total"]["end_issues"] == 974
    assert details["without_largest"]["end_issues"] == 615
    return schedule[10], schedule[3] - schedule[10]


@lru_cache(None)
def masses(n):
    """P and Q numerators, denominator 20**n."""
    return [(comb(n, i)*10**n, comb(n, i)*11**i*9**(n-i)) for i in range(n+1)]


@lru_cache(None)
def tails(n):
    result = [(0, 0)]
    for a, b in reversed(masses(n)):
        p, q = result[-1]
        result.append((p+a, q+b))
    return result[::-1]


def fixed(n):
    """Most powerful fixed-size test, spending any remaining size at one tie."""
    left = 20**n // 20
    power = 0
    for i in range(n, -1, -1):
        p, q = masses(n)[i]
        if p >= left:
            return F(power*p + left*q, p*20**n)
        left -= p
        power += q
    raise ArithmeticError


def policy(m, n, l, h, r):
    """Reject now for i>=h, continue for l<=i<h and reject then for i+j>=r."""
    assert 0 <= l <= h <= m+1 and 0 <= r <= m+n+1
    a, b = tails(m)[h]
    a *= 20**n
    b *= 20**n
    for i in range(l, h):
        p, q = masses(m)[i]
        u, v = tails(n)[min(n+1, max(0, r-i))]
        a += p*u
        b += q*v
    return (F(a, 20**(m+n)), F(b, 20**(m+n)),
            *(F(x-y, 20**m) for x, y in zip(tails(m)[l], tails(m)[h])))


def price(m, n, x, y, w):
    """Upper bound over every strategy and a new candidate for the LP."""
    assert x >= 0 and y >= 0 and 0 <= w <= 1
    r = next((k for k, (p, q) in enumerate(masses(m+n)) if x*q > y*p), m+n+1)
    total = 0
    actions = []
    for i, (p, q) in enumerate(masses(m)):
        a, b = tails(n)[min(n+1, max(0, r-i))]
        scores = [0, x*q*b-y*p*a-(w*p+(1-w)*q)*20**n, (x*q-y*p)*20**n]
        total += max(scores)
        actions.append(scores.index(max(scores)))
    # Monotone actions are useful in the search. The numeric bound uses
    # a separate maximum at every count and does not require monotonicity.
    candidate = (actions.count(0), len(actions)-actions.count(2), r)
    assert actions == sorted(actions)
    return F(total, 20**(m+n)), candidate


def divergence(p, q):
    return p*log(p/q)+(1-p)*log((1-p)/(1-q))


def solve(matrix, rhs):
    """Solve a tiny nonsingular linear system over rational numbers."""
    rows = [list(map(F, (*a, b))) for a, b in zip(matrix, rhs)]
    for k, row in enumerate(rows):
        j = next(j for j in range(k, len(rows)) if rows[j][k])
        rows[k], rows[j] = rows[j], row
        base = rows[k]
        rows[k] = [x/base[k] for x in base]
        for j, other in enumerate(rows):
            if k != j:
                rows[j] = [a - other[k]*b for a, b in zip(other, rows[k])]
    return [r[-1] for r in rows]


def certify(m, n, policies):
    results = [policy(m, n, *p) for p in policies]
    a, b, u, v = zip(*results)
    weights = solve([[1]*3, a, b], [1, SIZE, POWER])
    assert min(weights) >= 0 and sum(weights) == 1
    def mix(row):
        return sum(z*t for z, t in zip(weights, row))
    assert mix(a) == SIZE and mix(b) == POWER
    # For both supports proposed by the LP the larger cost is under Q.
    x, y, h = solve([(b1, -a1, -1) for a1, b1, _, _ in results], v)
    best, _ = price(m, n, x, y, F(0))
    assert best == h
    lower = POWER*x - SIZE*y - best
    assert lower == mix(v) == max(mix(u), mix(v))
    print("Blocks", m, n, "certified equal bounds")
    print("weight by policy", list(zip(policies, map(float, weights))))
    print("dual x, y, H", *map(float, (x, y, best)))
    print("size, power, continuation P, Q", *map(float, (mix(a), mix(b), mix(u), mix(v))))
    print("expected answers P, Q", *map(float, (m+n*mix(u), m+n*mix(v))))
    return weights, (x, y, h)


POLICIES = [[(207,223,343), (207,224,343), (208,224,343)],
            [(115,136,343), (115,137,344), (115,137,343)]]


if __name__ == "__main__":
    a, b = counts()
    certify(a, b, POLICIES[0])
    certify(b, a, POLICIES[1])
    for n in [342, 366, 405, 416, 533, 567, 577, 585, 602, 614, 617, 619, 642]:
        print("Fixed", n, "%.8f" % fixed(n))
    g = 11/9
    t = g*log(g)/(g-1)
    upper = t-1-log(t)
    p, q = float(SIZE), float(POWER)
    a, b = divergence(p,q), divergence(q,p)
    print("Final binary divergence", a, b)
    print("11/9 per-answer ceiling", upper)
    print("Mean floors, odds model", a/upper, b/upper)
    print("Mean floors, known pair", a/divergence(.5,.55), b/divergence(.55,.5))
