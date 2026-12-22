"""How many independent masked comparisons could resolve log growth?
Standard library. Bound the optimal randomized rejection probability.
"""
import csv
from fractions import Fraction as Q
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bounds import save

S = 10**36
TARGET, SIZE = Q(4, 5), Q(1, 20)


def masses(n, p):
    """Relative binomial mass table, scaled mode. Total rounding loss ≤ (n+1)^2."""
    r, s = p.numerator, p.denominator - p.numerator
    m = (n+1)*r//(r+s)
    d = {m: S}
    for j in range(m, 0, -1):
        v = d[j]*j*s//((n-j+1)*r)
        if not v:
            break
        d[j-1] = v
    for j in range(m, n):
        v = d[j]*(n-j)*r//((j+1)*s)
        if not v:
            break
        d[j+1] = v
    return d, sum(d.values())


def interval(n, null, alt=Q(19, 100)):
    """Return exact enclosing fractions for optimal power under alt < null."""
    assert 0 < alt < null < 1
    loss = (n+1)**2
    weights, total = masses(n, null)
    acc = 0
    for k in range(min(weights), max(weights)+1):
        if (acc+weights[k])*20 > total:
            break
        acc += weights[k]
    w = weights[k]
    # Conservative intervals for size*T, lower cumulative mass and mass at k.
    lo = (SIZE*total-acc-loss)/(w+loss)
    hi = (SIZE*(total+loss)-acc)/w
    assert 0 < lo <= hi < 1, (n, null, k)
    other, denom = masses(n, alt)
    a = sum(v for j, v in other.items() if j < k)
    b = other.get(k, 0)
    return k, (a+lo*b)/(denom+loss), min(1, (a+hi*b+loss)/denom)


def passes(n, null):
    _, lo, hi = interval(n, null)
    assert lo >= TARGET or hi < TARGET
    return lo >= TARGET


def minimum(null):
    low, high = 0, 1
    while not passes(high, null):
        low, high = high, high*2
    while high-low > 1:
        mid = (high+low)//2
        if passes(mid, null):
            high = mid
        else:
            low = mid
    assert not passes(high-1, null) and passes(high, null)
    return high


def down(v):
    return (v*10**12//1)/10**12


def main(out):
    result = []
    with (out/"growth.csv").open() as f:
        brackets = [x for x in csv.DictReader(f) if x["model"] == "three"]
    assert len(brackets) == 3
    for row in brackets:
        for key in ("root_high", "root_low"):
            p = Q(row[key])
            first = minimum(p)
            for n in (15, first-1, first):
                k, lo, hi = interval(n, p)
                result.append(dict(hours=row["hours"], endpoint=key, null=float(p),
                                   alternative=.19, first=first, n=n, randomize_at=k,
                                   power_low=down(lo), power_high=-down(-hi)))
    save(out/"precision.csv", result)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
