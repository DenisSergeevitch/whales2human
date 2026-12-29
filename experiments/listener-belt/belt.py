"""Expected gain after retraining. Exact synthetic calculation for listener-belt."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction as Q
from functools import cache
from itertools import product
from math import comb

COUNTS = range(11)
PANELS = tuple(product(COUNTS, repeat=2))
METHODS = ("bootstrap", "Z", "J", "pool")
RATES = (Q(1, 2), Q(3, 4), Q(9, 10))
LAWS = ("independent", "copied", "concentrated")


def sign_law(n, p):
    return [comb(n, j) * p**j * (1-p)**(n-j) for j in range(n+1)]


def last_law(p, name):
    """Distribution of K, the count among ten blocks on the last date."""
    if name == "independent":
        return sign_law(10, p)
    if name == "copied":
        return [1-p] + [Q(0)]*9 + [p]
    if name != "concentrated":
        raise ValueError(name)
    a, f = divmod(10*p, 1)
    return [(1-f)*(i == a) + f*(i == a+1) for i in COUNTS]


def target(p, last_var):
    """Independent dates, a common marginal p, variance of final mean sign."""
    m = 2*p - 1
    return (30*m*m - Q(25, 110)*(10*(1-m*m) + last_var))/968


def bounds(p):
    """Exact extremes for the target at given p."""
    d = (10*p) % 1
    return target(p, 4*p*(1-p)), target(p, d*(1-d)/25)


def gain_range(left, right):
    assert Q(0) <= left <= right <= 1
    # Lower curve minimized nearest 1/2. Upper curve convex on each
    # piece, so maxima are endpoints. Include all interior stationary
    # points as a check of the planned piecewise optimization.
    knots = sorted({left, right, *(Q(x, 10) for x in COUNTS if left < Q(x, 10) < right)})
    probes = knots.copy()
    for a, b in zip(knots, knots[1:]):
        x = (a+b)/2
        for y1, y2, y3 in zip(bounds(a), bounds(x), bounds(b), strict=True):
            curvature = y1 + y3 - 2*y2
            assert curvature > 0
            vertex = x - (b-a)*(y3-y1)/(4*curvature)
            if a < vertex < b:
                probes.append(vertex)
    lo = min(bounds(x)[0] for x in probes)
    hi = max(bounds(x)[1] for x in probes)
    assert lo == bounds(max(left, min(Q(1, 2), right)))[0]
    assert hi == max(bounds(x)[1] for x in knots)
    return lo, hi


def upper_tail(p, observed, method):
    """Largest inclusive upper tail. The 'pool' shortcut assumes iid signs."""
    if observed == 0:
        return Q(1)
    if method == "Z":
        a, rem = divmod(observed - 1, 10)
        weights = sign_law(10, p)
        return sum(weights[a+1:]) + weights[a]*min(1, 10*p/(rem+1))
    n = {"J": 10, "pool": 20}[method]
    return sum(sign_law(n, p)[observed:])


@cache
def lower(observed, method):
    if not observed:
        return Q(0)
    a, b = Q(0), Q(1)
    for _ in range(48):
        mid = (a+b)/2
        if upper_tail(mid, observed, method) >= Q(1, 40):
            b = mid
        else:
            a = mid
    return a


@cache
def interval(k, maximum, method):
    return gain_range(lower(k, method), 1-lower(maximum-k, method))


def fitted(j, k):
    """Held date gains. y = 10 times the date's mean sign."""
    signs = [10]*j + [-10]*(10-j) + [2*k-10]
    total = sum(signs)
    # x coefficient (5/44) times (total - y)/100 in training.
    slope = [Q(5*(total-y), 4400) for y in signs]
    return [b*y/20 - 2*b*b for y, b in zip(signs, slope, strict=True)]


def bootstrap(scores):
    """Inverse CDF at 1/40 and 39/40, by convolution of whole-date draws."""
    n = len(scores)
    unit = 968 * 100**2
    assert all((u*unit).denominator == 1 for u in scores)
    values = Counter(int(u*unit) for u in scores)
    ways = {0: 1}
    for _ in scores:
        extra = Counter()
        for v, count in values.items():
            for old, mass in ways.items():
                extra[old+v] += count*mass
        ways = extra
    assert sum(ways.values()) == n**n
    cuts = []
    total = 0
    for v, weight in sorted(ways.items()):
        total += weight
        while len(cuts) < 2 and 40*total >= (1, 39)[len(cuts)] * n**n:
            cuts.append(Q(v, unit*n))
    assert len(cuts) == 2
    return tuple(cuts)


@cache
def panel(j, k):
    scores = fitted(j, k)
    return (sum(scores)/11, {
        "bootstrap": bootstrap(scores), "Z": interval(10*j+k, 110, "Z"),
        "J": interval(j, 10, "J"), "pool": interval(j+k, 20, "pool"),
    })


def measure(p, law, paired=False):
    """Unconditional probabilities, including both extreme sign counts."""
    if paired:
        assert p == Q(1, 2) and law == "independent"
        w = sign_law(5, p)
        first = [w[j//2] if j % 2 == 0 else Q(0) for j in COUNTS]
    else:
        first = sign_law(10, p)
    last = last_law(p, law)
    mass = {(j, k): first[j]*last[k] for j, k in PANELS}
    assert sum(mass.values()) == 1
    gain = sum(prob*panel(*jk)[0] for jk, prob in mass.items())
    if not paired:
        v = sum(last[k]*(Q(k, 5)-2*p)**2 for k in COUNTS)
        assert target(p, v) == gain
    out = {}
    for method in METHODS:
        below = above = positive = width = Q(0)
        for jk, prob in mass.items():
            a, b = panel(*jk)[1][method]
            assert a <= b
            below += prob * (b < gain)
            above += prob * (a > gain)
            positive += prob * (a > 0)
            width += prob * (b-a)
        out[method] = 1-below-above, below, above, positive, width
    if not paired:
        assert all(out[name][0] >= Q(19, 20) for name in ("Z", "J"))
    return gain, out


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--counts", nargs=2, type=int, metavar=("J", "K"),
                        help="positive signs on ten single dates and the ten-block date")
    query = parser.parse_args().counts
    if query is not None:
        if not all(v in COUNTS for v in query):
            parser.error("J and K must each lie between zero and ten")
        print("Synthetic design only, gain times 10^8, rounded out")
        for method in ("Z", "J"):
            a, b = panel(*query)[1][method]
            print(method, (a*10**8)//1, -((-b*10**8)//1))
        return
    print("p last target method coverage below above lower_positive width")
    for p, law in [*product(RATES, LAWS), (Q(1, 2), "paired")]:
        g, out = measure(p, "independent" if law == "paired" else law, law == "paired")
        for method, numbers in out.items():
            print(p, law, "%.8f" % g, method, *("%.8f" % x for x in numbers))
    _, result = measure(Q(3, 4), "independent")
    actual = result["bootstrap"][0]
    print("Primary percentile coverage", actual)
    assert actual == Q(208554794337, 274877906944)
    ratio = result["Z"][-1] / result["J"][-1]
    print("Width Z/J", "%.9f" % ratio, "narrower" if ratio < 1 else "not narrower")


if __name__ == "__main__":
    main()
