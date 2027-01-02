"""Exact paired exchange tail checks. Python integers throughout until display."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from math import prod


def choices(keys):
    for bits in product(range(2), repeat=len(keys)):
        yield dict(zip(keys, bits, strict=True))


def agrees(edge, choices):
    """Edge endpoints each expose the original and the alternative count."""
    _, left, right = edge
    return left[1 + choices.get(left[0], 0)] == right[1 + choices.get(right[0], 0)]


def variables(edge):
    return tuple(sorted({c[0] for c in edge[1:] if c[0] >= 0}))


def tallies(edges, assignment):
    counts = [0, 0]
    for e in edges:
        counts[e[0]] += agrees(e, assignment)
    return tuple(counts)


def joint(edges):
    """Count assignments over the unforgotten variables and two partial sums."""
    ends = defaultdict(list)
    last = {}
    for e in edges:
        keys = variables(e)
        stop = max(keys, default=-1)
        ends[stop].append(e)
        for k in keys:
            last[k] = max(last.get(k, -1), stop)
    states = {((), *tallies(ends[-1], {})): 1}
    front = []
    peak = 1
    for v in sorted(last):
        keep = [k for k in front + [v] if last[k] > v]
        table = {}
        for choice in choices(front + [v]):
            old = tuple(choice[k] for k in front)
            new = tuple(choice[k] for k in keep)
            table[old, choice[v]] = (new, *tallies(ends[v], choice))
        acc = Counter()
        for (prior, a, b), count in states.items():
            for coin in (0, 1):
                bits, da, db = table[prior, coin]
                acc[bits, a + da, b + db] += count
        peak = max(peak, len(acc))
        if peak > 1_000_000:
            raise RuntimeError("state limit")
        states = acc
        front = keep
    assert not front and sum(states.values()) == 1 << len(last)
    return Counter({(a, b): k for (_, a, b), k in states.items()}), peak


def distribution(edges, size, moments, verify=False):
    """Return a map from date contrasts minus the observation to multiplicity."""
    law, peak = joint(edges)
    if verify:
        keys = sorted({v for e in edges for v in variables(e)})
        assert law == Counter(tallies(edges, x) for x in choices(keys))
    observed, mean, variance = moments
    diff = Counter()
    for (a, b), count in law.items():
        diff[Fraction(a, size[0]) - Fraction(b, size[1]) - observed] += count
    n = sum(law.values())
    assert sum(x * k for x, k in diff.items()) / n == mean - observed
    assert sum((x + observed - mean) ** 2 * k for x, k in diff.items()) / n == variance
    return diff, peak


def count_above(laws):
    """How often is each date strictly above its own conditional expectation?"""
    counts = Counter({0: 1})
    observed = 0
    for law in laws:
        total = sum(law.values())
        cut = sum(x * k for x, k in law.items()) / total
        observed += cut < 0
        high = sum(k for x, k in law.items() if x > cut)
        updated = Counter()
        for d, n in counts.items():
            updated[d] += n * (total - high)
            updated[d + 1] += n * high
        counts = updated
    mass = sum(counts.values())
    assert mass == prod(sum(law.values()) for law in laws)
    return observed, Fraction(sum(n for d, n in counts.items() if d >= observed), mass), counts


def tail(law):
    return Fraction(sum(k for x, k in law.items() if x >= 0), sum(law.values()))


def rounded(laws, grid, upper, verify=False):
    """Convolve floor or ceiling integer scores. Each coefficient gets enough bits
    for *all* assignments. Multiplying therefore cannot carry between powers.
    """
    total = prod(sum(law.values()) for law in laws)
    stride = total.bit_length()
    rounded_laws = []
    for law in laws:
        h = Counter()
        for x, count in law.items():
            y = x * grid
            score = -(-y.numerator // y.denominator) if upper else y.numerator // y.denominator
            h[score] += count
        rounded_laws.append(h)
    length = 1 + sum(max(h) - min(h) for h in rounded_laws)
    if stride * length > 100_000_000:
        raise OverflowError("packed width")
    polys = []
    for h in rounded_laws:
        smallest = min(h)
        polys.append(sum(count << ((key - smallest) * stride) for key, count in h.items()))
    # Total over coefficients from exponent k onwards can be read modulo base-1.
    # A degenerate law has only one joint assignment to check.
    if total == 1:
        return int(sum(next(iter(h)) for h in rounded_laws) >= 0)
    zero = -sum(min(h) for h in rounded_laws)
    number = prod(sorted(polys, key=int.bit_length))
    mask = (1 << stride) - 1
    assert total < mask and number % mask == total
    amount = (number >> (max(0, zero) * stride)) % mask
    if verify:
        brute = sum(
            prod(h[v] for h, v in zip(rounded_laws, z, strict=True))
            for z in product(*rounded_laws) if sum(z) >= 0
        )
        assert brute == amount
    return Fraction(amount, total)


def bracket(laws):
    grid = 1024
    while grid:
        try:
            lo = rounded(laws, grid, False)
            hi = rounded(laws, grid, True)
            assert 0 <= lo <= hi <= 1
            return grid, lo, hi
        except OverflowError:
            grid //= 2
    raise RuntimeError("No grid fits")


def outward(p, upper, digits=9):
    scale = 10**digits
    i, r = divmod(p.numerator * scale, p.denominator)
    i += upper and r > 0
    return f"{i // scale}.{i % scale:0{digits}d}"


def test_rounding():
    laws = [{Fraction(-1, 3): 2, Fraction(0): 1, Fraction(1, 2): 1},
            {Fraction(-1, 2): 1, Fraction(0): 2, Fraction(1, 3): 1}]
    exact = sum(laws[0][a] * laws[1][b] for a, b in product(*laws) if a + b >= 0)
    for grid in [1, 2, 3, 6, 1024]:
        lo, hi = [rounded(laws, grid, u, verify=True) for u in [False, True]]
        assert lo <= Fraction(exact, 16) <= hi
        if grid == 6:
            assert lo == hi
    assert outward(Fraction(1, 3), True) == "0.333333334"
