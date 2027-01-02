"""T-4030. Costs of selecting the late endpoint. Standard library only."""
from fractions import Fraction as F
from itertools import product
from math import lcm, log, prod
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import ERROR, P, Q, bound, chain, mass

NULL, ALT, CONTROL = F(1, 2), *P
LEVEL, TARGET, LIMIT = F(1, 20), F(4, 5), 20000
R, S = F(4, 5), F(9, 10)
SCREEN = ((1-Q)*(R*R+S*S)/(R+S), 2*Q*R*S/(R+S))
THIN = 2*min(R, S)**2/(R+S)


def rates(p, e=ERROR, q=Q):
    """P(error at later end | repeat), P(error at later end | change)."""
    assert bound(p, q) < e < F(1, 2)
    changed = (q - (1-2*e)*p)/2
    return (e-changed)/(1-q), changed/q


def check_strata():
    # Sum the four-state kernels separately for each ordered Y pair.
    for p in P:
        m = chain(p)
        for y, v in product((0, 1), repeat=2):
            cells = [(mass(s)*step, t[0] != v)
                     for (s, t), step in m.items() if s[1] == y and t[1] == v]
            got = sum(w for w, err in cells if err)/sum(w for w, _ in cells)
            assert got == rates(p)[y ^ v]


def pmfs(p):
    a, b = rates(p)
    u, v = (w/sum(SCREEN) for w in SCREEN)
    cross = ERROR + (1-2*ERROR)*p
    # Ordered from most to least evidence for the alternative.
    return ((1-a, a), (b, 1-b), (v*b, 1-u*a-v*b, u*a), (1-cross, cross))


def weights(row, n):
    """Integer coefficients of (a + b*z + c*z**2)**n, in increasing order."""
    den = lcm(*(p.denominator for p in row))
    a, b, *rest = [int(den*p) for p in row]
    c = rest[0] if rest else 0
    assert a+b+c == den and a > 0
    prev, last = 0, a**n
    yield den**n
    yield last
    for k in range(1, (len(row)-1)*n + 1):
        # Compare coefficients of A G' = n A' G for G = A**n.
        num = b*(n+1-k)*last + c*(2*n+2-k)*prev
        value, remainder = divmod(num, k*a)
        assert not remainder
        prev, last = last, value
        yield last


def cutoff(row, n):
    coeff = weights(row, n)
    total = next(coeff)
    before = 0
    for k, val in enumerate(coeff):
        if (before+val)*LEVEL.denominator >= total*LEVEL.numerator:
            return k, F(total*LEVEL.numerator - before*LEVEL.denominator,
                        val*LEVEL.denominator)
        before += val
    raise ArithmeticError("missing boundary")


def power(row, n, cut):
    k, fraction = cut
    coeff = weights(row, n)
    total = next(coeff)
    before = sum(next(coeff) for _ in range(k))
    return F(before*fraction.denominator + next(coeff)*fraction.numerator,
             total*fraction.denominator)


def verify_weights(row):
    # Independent enumeration of ordered samples, including ties.
    n = 6
    coeff = weights(row, n)
    den = next(coeff)
    expected = [F(0)] * ((len(row)-1)*n + 1)
    for sample in product(range(len(row)), repeat=n):
        expected[sum(sample)] += prod(row[i] for i in sample)
    assert expected == [F(v, den) for v in coeff]
    assert power(row, n, cutoff(row, n)) == LEVEL


def budget(null, alt):
    # Randomized likelihood-ratio tests for a binomial law with a fixed
    # direction can always match a smaller sample by ignoring extra draws.
    assert len(null) == len(alt) == 2
    if alt[0] <= null[0]:
        return "overlap"

    def passes(n):
        return power(alt, n, cutoff(null, n)) >= TARGET

    low, high = 0, 256
    while not passes(high):
        if high == LIMIT:
            return "above limit"
        low, high = high, min(2*high, LIMIT)
    while high - low > 1:
        mid = (low+high)//2
        if passes(mid):
            high = mid
        else:
            low = mid
    assert not passes(high-1) and passes(high)
    return high


def divergence(alt, null):
    return sum(float(a)*log(float(a/b)) for a, b in zip(alt, null))


def planning():
    zero, alt, control = map(pmfs, (NULL, ALT, CONTROL))
    info = [divergence(a, b) for a, b in zip(alt, zero)]
    for row in zero + alt + control:
        verify_weights(row)
    cost = (*SCREEN, sum(SCREEN), THIN)
    print("signed score KL", round(info[2], 9))
    info[2] = sum(float(w/sum(SCREEN))*v for w, v in zip(SCREEN, info[:2]))
    for i, name in enumerate(("repeat", "change", "random", "thin")):
        print(name, "screen", cost[i], "screens for 500", round(float(500/cost[i]), 2),
              "KL per role", round(info[i], 9),
              "KL per screen", round(info[i]*float(cost[i]), 9))
        print("null", *zero[i], "alternative", *alt[i])
        print("budget boundary fraction power control")
        for n in (250, 500, 1000, 2000, 5000):
            cut = cutoff(zero[i], n)
            assert power(zero[i], n, cut) == LEVEL
            boundary = cut[0] if i in (0, 3) else n-cut[0]
            vals = cut[1], power(alt[i], n, cut), power(control[i], n, cut)
            print(n, boundary, *(f"{float(x):.7f}" for x in vals))
        if i != 2:
            first = budget(zero[i], alt[i])
            print("first", first, "expected screens", round(float(first/cost[i]), 2))
    # A cost comparison derived after the main design.
    print("crossover screen cost", round((info[0]-info[2])/
          (info[2]/float(cost[0])-info[0]/float(cost[2])), 6))


def uncertain():
    for de, dq in ((F(".01"), F(0)), (F(0), F(".005")),
                   (F(".01"), F(".005")), (F(".002"), F(".002"))):
        lo, hi = ERROR-de, ERROR+de
        left, right = Q-dq, Q+dq
        # Hardest boundary null and least favorable design alternative.
        z = rates(NULL, lo, right)[0], rates(NULL, hi, right)[1]
        a = rates(ALT, hi, left)[0], rates(ALT, lo, left)[1]
        print("uncertainty e,q", de, dq)
        for side in (0, 1):
            null = (1-z[0], z[0]) if not side else (z[1], 1-z[1])
            alt = (1-a[0], a[0]) if not side else (a[1], 1-a[1])
            n = budget(null, alt)
            print(("repeat", "change")[side], z[side], a[side], n)
            if n == "overlap":
                # Exhibit a feasible null with exactly the alternative law.
                e = (2*(1-right)*a[0]+right-NULL if not side
                     else 2*right*a[1]-right+NULL)
                assert lo <= e <= hi and rates(NULL, e, right)[side] == a[side]
                print("matching null e,q", e, right)
    # Additional sensitivity of the thinned design at upper error endpoints.
    for e in (F(".052"), F(".06")):
        cross = e+(1-2*e)*ALT
        print("thin at e", e, budget((NULL, NULL), (1-cross, cross)))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to check the assertions.")
    check_strata()
    planning()
    uncertain()
