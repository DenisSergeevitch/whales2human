"""Exact candidate probabilities under stated synthetic orders, never raw tags."""
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations, product
from math import comb
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from resolution import save


@cache
def conv(h1, h2):
    out = [0]*(len(h1)+len(h2)-1)
    for j, a in enumerate(h1):
        for k, b in enumerate(h2):
            out[j+k] += a*b
    return tuple(out)


def shift(a, n, i):
    return ((a << i) & (2**n-1)) | (a >> (n-i))


def hist(a, b, n):
    # With both margins n/2, correct count is twice the intersection.
    counts = Counter((shift(a, n, i) & b).bit_count() for i in range(n))
    return tuple(counts[j] for j in range(n//2+1))


def full_hist(n):
    return tuple(comb(n//2, j)**2 for j in range(n//2+1))


def runs(n, copy, test):
    # Fix cue phase by rotational symmetry.
    a = 2**(n//2)-1
    out = Counter()
    for i in range(n):
        b = shift(a, n, i)
        null = hist(a, b, n) if test == "circular" else full_hist(n)
        out[(a & b).bit_count(), null] += copy.denominator-copy.numerator+int(i == 0)*n*copy.numerator
    return out


def scatter(n, test):
    if test == "full":
        h = full_hist(n)
        return {(k, h): v for k, v in enumerate(h)}
    # The rotation distribution depends on the shape of both strings.
    # Average all balanced strings, counting an orbit of cues once with
    # its correct multiplicity. Every outcome word is kept.
    words = [sum(1 << i for i in s) for s in combinations(range(n), n//2)]
    seen, out = set(), Counter()
    for a in words:
        if a in seen:
            continue
        orbit = {shift(a, n, i) for i in range(n)}
        seen |= orbit
        for b in words:
            out[(a & b).bit_count(), hist(a, b, n)] += len(orbit)
    assert sum(out.values()) == len(words)**2
    return out


def join(one, rest):
    combined = Counter()
    for (i, a), w in one.items():
        for (j, b), v in rest.items():
            combined[i+j, conv(a, b)] += w*v
    return combined


def qualifies(k, h):
    # Sound correct 2k times. The all-zero descent rule has (len(h)-1)
    # hits. Include ties in the one-sided test and require a strict win.
    return 2*k > len(h)-1 and 20*sum(h[k:]) <= sum(h)


def probability(one, days):
    # All dates tie for largest. Delete the earliest, keeping the joint
    # distribution of the observed statistic and its reference histogram.
    remaining = one
    for _ in range(days-2):
        remaining = join(one, remaining)
    full, both = 0, 0
    for (i, a), w in one.items():
        for (j, b), v in remaining.items():
            if qualifies(i+j, conv(a, b)):
                full += w*v
                if qualifies(j, b):
                    both += w*v
    total = sum(one.values())**days
    return Fraction(full, total), Fraction(both, total)


def main(out):
    rows = []
    for days, test in product((2, 3, 4, 6, 12), ("full", "circular")):
        n = 24//days
        for model, copy in (("scatter", 0), ("runs", 0), ("runs", Fraction(1, 2)), ("runs", Fraction(3, 4))):
            one = scatter(n, test) if model == "scatter" else runs(n, Fraction(copy), test)
            full, both = probability(one, days)
            if model == "scatter" or (test == "circular" and not copy):
                assert both <= full <= Fraction(1, 20)
            rows.append(dict(dates=days, n=n, test=test, law=model, copy=float(copy),
                             initial=str(full), joint=str(both), p_initial=round(float(full), 8),
                             p_joint=round(float(both), 8)))
    save(out, "phase.csv", rows)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
