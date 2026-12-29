"""Independent checks for listener-belt. Run in the same folder as belt.py."""

import sys
from fractions import Fraction as Q
from itertools import product
from math import comb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import belt


def trials(s):
    """Two directions, eight binary labels per feature combination."""
    rows = []
    for _ in range(2):
        for h, c, x in product((-1, 1), repeat=3):
            rows.extend(((1, h, c, x), int(r < 4+h+c+s*x)) for r in range(8))
    assert len(rows) == 128
    return rows


def moments(rows):
    # Matrix of sums of products, including response as the last column.
    work = [[0]*5 for _ in range(5)]
    for features, y in rows:
        v = (*features, y)
        for i, a in enumerate(v):
            for j, b in enumerate(v):
                work[i][j] += a*b
    return [[Q(x, len(rows)) for x in line] for line in work]


def combine(left, right, weight):
    return [[x*(1-weight)+y*weight for x, y in zip(l, r, strict=True)]
            for l, r in zip(left, right, strict=True)]


def loss(train, test, dim):
    # Solve the normal equations directly without the sign formula.
    a = [r[:dim]+[r[4]] for r in train[:dim]]
    for i in range(1, dim):
        a[i][i] += Q(1, 10)
    for i in range(dim):
        a[i] = [x/a[i][i] for x in a[i]]
        for k in range(dim):
            if k != i:
                a[k] = [x-a[k][i]*y for x, y in zip(a[k], a[i], strict=True)]
    pred = [r[-1] for r in a]
    # Minimum and maximum over the full cube, to check no clipping.
    span = sum(map(abs, pred[1:]))
    assert 0 < pred[0]-span <= pred[0]+span < 1
    d = pred+[0]*(4-dim)+[-1]
    return 2*sum(x*y*z for x, row in zip(d, test, strict=True)
                 for y, z in zip(d, row, strict=True))


def independent_gain(counts, single):
    tables = [combine(single[0], single[1], Q(k, 10)) for k in counts]
    values = []
    for i, test in enumerate(tables):
        train = [r for j, r in enumerate(tables) if i != j]
        mat = [[sum(m[u][v] for m in train)/len(train) for v in range(5)] for u in range(5)]
        values.append(loss(mat, test, 3)-loss(mat, test, 4))
    return values


def percentile(values):
    """Multinomial coefficients for three kinds of held date."""
    total = 11**11
    cumulative = 0
    limits = []
    unique = sorted(set(values))
    counts = [values.count(u) for u in unique]
    assert len(unique) <= 3
    a, b, c = (unique+[0, 0])[:3]
    x, y, z = (counts+[0, 0])[:3]
    masses = []
    for i in range(12):
        for j in range(12-i):
            k = 11-i-j
            ways = comb(11, i)*comb(11-i, j)*x**i*y**j*z**k
            if ways:
                masses.append(((a*i+b*j+c*k)/11, ways))
    for value, count in sorted(masses):
        for cut in (1, 39):
            if cumulative*40 < cut*total <= (cumulative+count)*40:
                limits.append(value)
        cumulative += count
    assert cumulative == total
    return tuple(limits)


def check_fit():
    single = [moments(trials(s)) for s in (-1, 1)]
    reference = []
    for j in range(11):
        for k in range(11):
            values = independent_gain([10]*j+[0]*(10-j)+[k], single)
            assert values == belt.fitted(j, k)
            endpoints = percentile(values)
            assert endpoints == belt.panel(j, k)[1]["bootstrap"]
            mass = comb(10, j)*comb(10, k)*3**(j+k)
            reference.append((sum(values)/11, endpoints, mass))
    g = sum(value*w for value, _, w in reference)/4**20
    covered = sum(w for _, (a, b), w in reference if a <= g <= b)
    prob = Q(covered, 4**20)
    assert (g, prob) == (belt.measure(Q(3, 4), "independent")[0],
                         Q(208554794337, 274877906944))
    print("Gains", len(reference)*11, "intervals", len(reference), "mean", g, "coverage", prob)


def check_tails():
    checked = 0
    for i in range(101):
        p = Q(i, 100)
        # Any vertex law has one point at the required mean, or two
        # straddling it. No use of the formula for the optimal pair.
        laws = []
        if i % 10 == 0:
            laws.append((i//10, i//10, Q(1)))
        for a in range(11):
            for b in range(a+1, 11):
                if 10*a < i < 10*b:
                    laws.append((a, b, Q(10*b-i, 10*b-10*a)))
        weights = [comb(10, j)*i**j*(100-i)**(10-j) for j in range(11)]
        for threshold in range(111):
            prob = [sum(w for j, w in enumerate(weights) if 10*j+k >= threshold)
                    for k in range(11)]
            envelope = max(t*prob[a]+(1-t)*prob[b] for a, b, t in laws)/100**10
            assert envelope == belt.upper_tail(p, threshold, "Z")
            assert envelope >= Q(1, 40) or p <= belt.lower(threshold, "Z") + Q(1, 2**48)
            checked += 1
    print("Probability and threshold pairs", checked)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    check_fit()
    check_tails()
