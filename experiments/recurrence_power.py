"""Deterministic power brackets for independent, fixed-history forecasts.

Each issue contains two alternative orders of the same two starts. The
null proximity multiplier is 3. The alternative multiplies it by sqrt(3)
or its reciprocal. Both laws preserve each triangle's row and column sums.

Use make_law for each issue. Pass the four histograms from each active
law to combine, then call bounds. Check the total projection error with
check_errors for the whole product, including any independent replicas.
All probabilities except the diagnostic KL weights use integer or rational
arithmetic. The logarithm in Grid.bin only proposes an index.
"""
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from functools import lru_cache
from itertools import accumulate
from math import floor, fsum, isqrt, log, log1p
from struct import iter_unpack
import sys


BASE = 10**40     # Exact decimal input factors
D = BASE**2       # Denominator of their product
S = 1 << 144      # Integer scaling factors
X = S**3          # Denominator of the raked cells
AUDIT = 1 << 160  # Units for upper bounds on projection error
Z = 1 << 63       # Histogram mass units
TV = Fraction(1, 10**9)
ALPHA = Fraction(1, 20)


def integer_factor(value):
    """Treat the decimal representation of an exported factor as exact."""
    number = Decimal(str(value))
    if not number.is_finite() or number <= 0 or not -40 <= number.adjusted() <= 40:
        raise ValueError("Expected a finite positive factor in the supported range")
    a, b = number.as_integer_ratio()
    if BASE % b:
        raise ValueError("Factor needs more than 40 decimal places")
    return a * (BASE // b)


def unpack(order):
    parts = tuple(order)
    if len(parts) == 2:
        a, b = map(tuple, parts)
    elif len(parts) == 198:
        a, b = parts[:99], parts[99:]
    else:
        raise ValueError("Each order requires two vectors of 99 factors")
    if len(a) != 99 or len(b) != 99:
        raise ValueError("Wrong number of triangular factors")
    return tuple(map(integer_factor, a)), tuple(map(integer_factor, b))


def target(a, b):
    """Unscaled row and column totals for cells i <= j."""
    rows = [x*y for x, y in zip(a, list(accumulate(b[::-1]))[::-1])]
    cols = [x*y for x, y in zip(b, accumulate(a))]
    return rows, cols


def weighted_prefix(values, scale):
    """Give the most recent five positions extra weight."""
    c = [0, *accumulate(values)]
    return [scale*c[i] - (scale-S)*c[max(0, i-5)] for i in range(1, len(c))]


def charge(delta, cell):
    """Round up (correction squared)/(original cell mass).

    The correction is delta/(D*X), the original mass is cell/X.
    """
    if cell <= 0 or cell*D + delta < 0:
        raise ArithmeticError("The feasibility correction failed")
    return -(-(AUDIT*delta*delta) // (D*D*X*cell))


def rake(rows, cols, seed, scale):
    """Alternate integer row and column updates and certify their error."""
    r = [x*X // D for x in rows]
    c = [x*X // D for x in cols]
    b = [v*S // BASE for v in seed]
    for iteration in range(1, 50_001):
        a = [u//v for u, v in zip(r, weighted_prefix(b[::-1], scale)[::-1])]
        b = [u//v for u, v in zip(c, weighted_prefix(a, scale))]
        if iteration % 5 == 0:
            left = [x*y for x, y in zip(a, weighted_prefix(b[::-1], scale)[::-1])]
            if all((abs(u-v) << 90) <= v for u, v in zip(left, r)):
                break
    else:
        raise ArithmeticError("Raking did not converge")
    right = [x*y for x, y in zip(b, weighted_prefix(a, scale))]
    dr = [z*X - t*D for z, t in zip(rows, left)]
    dc = [z*X - t*D for z, t in zip(cols, right)]
    assert sum(dr) == sum(dc)
    last = len(rows)-1

    def cell(i, j):
        return a[i]*b[j]*(scale if j-i < 5 else S)

    # A feasible table can absorb all residual row errors in the last
    # column and all column errors in the first row. Fix their corner once.
    error = sum(charge(dr[i], cell(i, last)) for i in range(1, last+1))
    error += sum(charge(dc[j], cell(0, j)) for j in range(last))
    error += charge(dr[0]-sum(dc[:-1]), cell(0, last))
    return a, b, sum(left), error, iteration


class Grid:
    """Group likelihood ratios between successive powers of 1 + 1/step."""

    def __init__(self, step):
        self.rate = Fraction(step+1, step)
        self.h = log1p(1/step)

    @lru_cache(maxsize=8192)
    def edge(self, k):
        r = self.rate**k
        n, d = r.numerator, r.denominator
        return (n << 80) // d, n, d

    def bin(self, p, q):
        if p == q:
            return 0
        k = floor(log(q/p) / self.h)
        y = q << 80

        def below(j):
            low, n, d = self.edge(j)
            if y < p*low:
                return True
            if y >= p*(low+1):
                return False
            return q*d < p*n

        while below(k):
            k -= 1
        while not below(k+1):
            k += 1
        return k

    def bracket(self, bins):
        # Coarsen to an index for an attainable rule. For an upper bound
        # split mass between the exact endpoint ratios a/b and c/d.
        out = [defaultdict(int) for _ in range(4)]
        for k, (p, q) in bins.items():
            out[0][k] += Z*p // X
            out[1][k] += Z*q // X
            _, a, b = self.edge(k)
            _, c, d = self.edge(k+1)
            den = c*b - a*d
            left, right = c*p - d*q, b*q - a*p
            assert left > 0 and right >= 0
            out[2][k] += Z*b*left // (X*den)
            out[2][k+1] += Z*d*right // (X*den)
            out[3][k] += Z*a*left // (X*den)
            out[3][k+1] += Z*c*right // (X*den)
        return tuple((min(w), tuple(w[i] for i in range(min(w), max(w)+1))) for w in out)


@lru_cache(maxsize=16)
def grid_for(step):
    return Grid(step)


@lru_cache(maxsize=1024)
def issue(orders, sign, step):
    """Build a single distribution from normalized integer input factors."""
    grid = grid_for(step)
    scale = isqrt(3*S*S) * (3 if sign > 0 else 1)
    p0 = q0 = X
    remaining = D
    ep = eq = iterations = 0
    bins = defaultdict(lambda: [0, 0])
    pieces = []

    def add(x, y):
        v = bins[grid.bin(x, y)]
        v[0] += x
        v[1] += y
        return y*log(y/x)

    for a, b in orders:
        rows, cols = target(a, b)
        remaining -= sum(rows)
        if remaining <= 0:
            raise ValueError("The two triangles must leave positive residual mass")
        pa, pb, mass_p, err_p, it_p = rake(rows, cols, b, 3*S)
        qa, qb, mass_q, err_q, it_q = rake(rows, cols, b, scale)
        p0 -= mass_p
        q0 -= mass_q
        ep += err_p
        eq += err_q
        iterations = max(iterations, it_p, it_q)
        for i in range(len(a)):
            pieces.append(fsum(add(pa[i]*pb[j]*(3*S if j-i < 5 else S),
                                   qa[i]*qb[j]*(scale if j-i < 5 else S))
                               for j in range(i, len(b))))
    if min(p0, q0) <= 0:
        raise ArithmeticError("No residual mass after scaling")
    pieces.append(add(p0, q0))
    assert tuple(map(sum, zip(*bins.values()))) == (X, X)
    ep += charge(remaining*X - p0*D, p0)
    eq += charge(remaining*X - q0*D, q0)
    # The log of the ideal-to-rounded cell ratio has row, column and
    # near terms. The first two cancel between feasible tables. The last
    # differs by less than 1/S from rounding sqrt(3), with L1 mass <= 2.
    eq += 2*(AUDIT//S)
    return grid.bracket(bins), ep, eq, fsum(pieces)/X, iterations


def make_law(treatment_sign, factors, step=512):
    """Return None if inactive, else (histograms, ep, eq, KL(Q||P), steps).

    Supply ((a1, b1), (a2, b2)) for the two possible role orders. Each
    vector has 99 positive factors. An order may also be one flat vector
    of length 198. Index i of a is first time i+1, index j of b is second
    time j+2. The strict triangle includes i <= j, using zero-based indices.

    Histograms are (coarse P, coarse Q, split P, split Q), each a pair of
    first index and integer mass vector with denominator Z. The two error
    allowances ep, eq bound projection KL in units of 1/AUDIT.
    """
    if type(treatment_sign) is not int or treatment_sign not in (-1, 0, 1):
        raise ValueError("Expected a sign of -1, 0 or 1")
    if type(step) is not int or step < 1:
        raise ValueError("Expected a positive integer grid resolution")
    if not treatment_sign:
        return None
    orders = tuple(map(unpack, factors))
    if len(orders) != 2:
        raise ValueError("Expected two role orders")
    return issue(orders, treatment_sign, step)


def check_errors(laws, replicas=1):
    """Check the TV allowance for either product by additivity of KL."""
    ep = eq = 0
    for law in laws:
        if law is not None:
            ep += law[1]
            eq += law[2]
    if type(replicas) is not int or replicas < 1:
        raise ValueError("Expected a positive replica count")
    if Fraction(replicas*max(ep, eq), AUDIT) > 2*TV**2:
        raise ArithmeticError("Projection error exceeds the TV allowance")


def multiply(first, second):
    """Exact convolution in base 2**128, then round each mass down."""
    (j, x), (k, y) = first, second
    assert 0 < sum(x) <= Z and 0 < sum(y) <= Z

    def pack(seq):
        return int.from_bytes(b"".join(v.to_bytes(16, "little") for v in seq), "little")

    # Even total pre-rescaling mass is at most Z**2 = 2**126.
    data = (pack(x)*pack(y)).to_bytes(16*(len(x)+len(y)-1), "little")
    out = [(b << 1) + (a >> 63) for a, b in iter_unpack("<QQ", data)]
    assert 0 < sum(out) <= Z
    while out[-1] == 0:
        out.pop()
    skip = next(i for i, v in enumerate(out) if v)
    return j+k+skip, tuple(out[skip:])


def product(a, b):
    return tuple(multiply(x, y) for x, y in zip(a, b, strict=True))


def combine(items):
    """Combine the four histograms from each independent active issue."""
    items = list(items)
    if not items:
        return ((0, (Z,)),)*4
    while len(items) > 1:
        pairs = [product(x, y) for x, y in zip(items[::2], items[1::2])]
        items = pairs + (items[-1:] if len(items) % 2 else [])
    return items[0]


def budget(p, q, alpha):
    """Reject at large index sums and randomize at the boundary."""
    (i, x), (j, y) = p, q
    remaining = alpha*Z
    hit = 0
    for k in range(max(i+len(x), j+len(y))-1, min(i, j)-1, -1):
        u = x[k-i] if i <= k < i+len(x) else 0
        v = y[k-j] if j <= k < j+len(y) else 0
        if u and remaining <= u:
            return (hit + remaining*v/u)/Z, k
        remaining -= u
        hit += v
    raise ArithmeticError("Insufficient mass")


def bounds(item):
    """Bracket power at size .05 and return the largest discarded mass."""
    p, q, upper_p, upper_q = item
    missing = [Fraction(Z-sum(t), Z) for _, t in item]
    assert min(missing) >= 0 and max(missing) < ALPHA-TV
    low, _ = budget(p, q, ALPHA-TV-missing[0])
    _, k = budget(upper_p, upper_q, ALPHA+TV)
    # Any nonnegative slope bounds power by the size charge plus the
    # total positive part of Q - slope*P. Pay for dropped Q mass as well.
    (i, x), (j, y) = upper_p, upper_q
    slope = Fraction(y[k-j], x[k-i]) if j <= k < j+len(y) else Fraction(0)
    a, b = slope.numerator, slope.denominator
    excess = sum(max(0, b*v - (a*x[t-i] if i <= t < i+len(x) else 0))
                 for t, v in enumerate(y, j))
    high = (ALPHA+TV)*slope + Fraction(excess, Z*b) + missing[3] + TV
    assert 0 < low-TV <= high
    return low-TV, min(high, Fraction(1)), max(missing)


def test():
    from itertools import product as all_choices
    from math import prod
    from random import Random

    # Enumerate original product atoms for an exact Neyman-Pearson comparison.
    rng = Random(2612)
    grid = Grid(16)
    for trial in range(24):
        issues, tables = [], []
        for _ in range(1 + trial % 4):
            def vector():
                cut = [0, *sorted(rng.sample(range(1, 128), 4)), 128]
                return [(b-a)*(X//128) for a, b in zip(cut, cut[1:])]
            atoms = list(zip(vector(), vector()))
            tables.append(atoms)
            bins = defaultdict(lambda: [0, 0])
            for p, q in atoms:
                k = grid.bin(p, q)
                assert grid.rate**k <= Fraction(q, p) < grid.rate**(k+1)
                bins[k][0] += p
                bins[k][1] += q
            issues.append(grid.bracket(bins))
        ordered = []
        for outcome in all_choices(*tables):
            p = prod(t[0] for t in outcome)
            q = prod(t[1] for t in outcome)
            ordered.append((Fraction(q, p), p))
        mass = X**len(tables)
        remain = Fraction(mass, 20)
        ref = Fraction(0)
        for lr, p in sorted(ordered, reverse=True):
            use = min(p, remain)
            ref += use*lr/mass
            remain -= use
            if not remain:
                break
        lo, hi, _ = bounds(combine(issues))
        assert lo <= ref <= hi and hi-lo < Fraction(1, 100)

    # At width five every cell is near. Width six adds an informative
    # rectangle. Verify the cell sums by direct matrix construction.
    for n in (5, 6):
        v = [BASE//10]*n
        r, c = target(v, v)
        for scale in (3*S, isqrt(3*S*S), 3*isqrt(3*S*S)):
            a, b, _, error, _ = rake(r, c, v, scale)
            matrix = [[a[i]*b[j]*(scale if j-i < 5 else S) if j >= i else 0
                       for j in range(n)] for i in range(n)]
            for side, goal in ((matrix, r), (zip(*matrix), c)):
                for cells, value in zip(side, goal, strict=True):
                    assert abs(D*sum(cells)-X*value)*10**21 < X*value
            if n == 5:
                assert all(abs(100*x-X)*10**21 < X for row in matrix for x in row if x)
            else:
                assert matrix[0][4]*matrix[1][5]*S == matrix[0][5]*matrix[1][4]*scale
            assert error*10**35 < AUDIT

    # Public factor layouts, both directions, invalid inputs and audit guards.
    a, b = [0.004]*99, [0.005]*99
    factors = ((a, b), (b, a))
    assert make_law(0, None) is None
    laws = [make_law(s, factors, 64) for s in (-1, 1)]
    assert laws[0] == make_law(-1, (a+b, b+a), 64)
    assert laws[1] == make_law(1, (map(str, a+b), map(str, b+a)), 64)
    assert all(law[3] > 0 for law in laws) and laws[0] != laws[1]
    check_errors(laws, 8)
    lo, hi, lost = bounds(combine(law[0] for law in laws))
    assert ALPHA < lo <= hi < 1 and lost < Fraction(1, 10**12)
    for invalid in (("bad", factors), (1, (a, b)), (1, ((a, b), (b, [0]*99)))):
        try:
            make_law(*invalid)
        except ValueError:
            continue
        raise AssertionError("Invalid input accepted")
    try:
        check_errors([(None, AUDIT, 0)])
    except ArithmeticError:
        pass
    else:
        raise AssertionError("Uncertified projection accepted")
    print("24 product tests, scaling, factor layouts and precision checks passed")


if __name__ == "__main__":
    if not __debug__ or sys.argv[1:] != ["--test"]:
        raise SystemExit("Require assertions and --test")
    test()
