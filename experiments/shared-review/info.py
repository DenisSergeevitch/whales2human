"""Sharp two-answer criterion. All probability calculations use exact rationals."""
from fractions import Fraction as Q


def laws(sham, plant):
    a, b = [list(map(int, row.ravel())) for row in (sham, plant)]
    left, right = sum(a), sum(b)
    assert left > 0 and right > 0 and len(a) == len(b)
    return [(Q(x, left), Q(y, right)) for x, y in zip(a, b) if x+y]


def upper(law, budget):
    """Best probability under the second truth at the stated first-truth budget."""
    gain = Q()
    for x, y in sorted(law, key=lambda p: p[1]/sum(p), reverse=True):
        step = min(x, budget)
        gain += y if not x else y*step/x
        budget -= step
    return gain


def dual(law, budget):
    """Independently verify the same maximum with a supporting line."""
    slopes = {Q()} | {y/x for x, y in law if x}
    return min(r*budget + sum(max(Q(), y-r*x) for x, y in law) for r in slopes)


def simulate(law, e):
    """Give each score bin a distribution on ++, --, +-, -+, or return None."""
    assert 0 < e < Q(1, 2)
    s, target = e*e + (1-e)**2, 1-2*e
    middle = 2-2*s
    weight = [x+y for x, y in law]
    signed = [y-x for x, y in law]
    order = sorted(range(len(law)), key=lambda i: signed[i]/weight[i])

    def tail(indices):
        remaining = s
        values = [Q()]*len(law)
        for i in indices:
            v = min(remaining, weight[i])
            values[i] = v/weight[i]
            remaining -= v
        assert not remaining
        return values

    def diff(values):
        return sum(x*y for x, y in zip(signed, values))

    high, low = tail(reversed(order)), tail(order)
    rest = [1-h-l for h, l in zip(high, low)]
    assert min(rest) >= 0
    a, b = diff(high), -diff(low)
    m = min(a, b)
    if m < target:
        return None

    if a != b:
        larger = high if a > b else low
        theta = abs(a-b) / (max(a, b) + abs(a-b)*s/middle)
        for i in range(len(law)):
            move = theta * (larger[i] - (s/middle)*rest[i])
            larger[i] -= move
            rest[i] += move
    assert diff(high) == -diff(low) == m and diff(rest) == 0

    swap = (m-target)/(2*m)
    out = []
    for h, l, r in zip(high, low, rest):
        row = (h + swap*(l-h), l + swap*(h-l), r/2, r/2)
        assert sum(row) == 1 and min(row) >= 0
        out.append(row)
    for truth in (0, 1):
        p = 1-e if truth else e
        got = tuple(sum(row[k] * z[truth] for z, row in zip(law, out))
                    for k in range(4))
        assert got == (p*p, (1-p)**2, p*(1-p), p*(1-p))
    return out


def criterion(law, e=Q(1, 5)):
    reverse = [(y, x) for x, y in law]
    best = tuple(upper(a, e*e) for a in (law, reverse))
    assert best == tuple(dual(a, e*e) for a in (law, reverse))
    ok = min(best) >= (1-e)**2
    assert ok == (simulate(law, e) is not None)
    return best, ok
