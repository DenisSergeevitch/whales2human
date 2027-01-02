"""Exact diagnostic for independent copying at q = 3/10, after the MC check."""
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import accumulate, product, permutations
from math import factorial, lcm, prod
from pathlib import Path
import runpy
import sys


def distribution(x, h):
    """Count every X order against fixed H, weighting each coin 7:3.

    Add sum_i freq_H(X_i) to the score, then multiply by n. A coin left
    off adds n for an original match and 0 otherwise. A coin on adds
    n + count_H(X_i) - count_H(H_i). All contributions are nonnegative.
    """
    n = len(x)
    freq, pool = Counter(h), Counter(x)
    den = 10**n * factorial(n) // prod(map(factorial, pool.values()))
    # One integer encodes a polynomial. Each coefficient fits in this many
    # bytes because each prefix extends to at least one full order.
    width = (den.bit_length() + 7) // 8
    bits = width * 8
    states = {tuple(pool.values()): 1}
    for heard in h:
        out = defaultdict(int)
        for left, poly in states.items():
            for j, kind in enumerate(pool):
                if left[j]:
                    rest = left[:j] + (left[j] - 1,) + left[j+1:]
                    keep = 7 * poly << (bits * n * (kind == heard))
                    copy = 3 * poly << (bits * (n + freq[kind] - freq[heard]))
                    out[rest] += keep + copy
        states = out
    poly, = states.values()
    raw = poly.to_bytes(((poly.bit_length()+bits-1)//bits)*width, "little")
    counts = {k//width: int.from_bytes(raw[k:k+width], "little") for k in range(0, len(raw), width)}
    assert sum(counts.values()) == den
    return {s: v for s, v in counts.items() if v}


def check():
    x, h = "abca", "bbad"
    freq = Counter(h)
    brute = Counter()
    for order in set(permutations(x)):
        for flips in product([0, 1], repeat=len(x)):
            y = [b if z else a for a, b, z in zip(order, h, flips)]
            score = sum(len(x) * (a == b) - freq[a] for a, b in zip(y, h))
            brute[score + sum(freq[a] for a in x)] += 3**sum(flips)*7**(len(x)-sum(flips))
    assert brute == distribution(x, h)


def combine(pieces):
    scale = lcm(*(n for n, _ in pieces))
    mass = {0: 1}
    for n, counts in sorted(pieces, key=lambda p: -len(p[1])):
        enlarged = defaultdict(int)
        for j, k in counts.items():
            shift = j * (scale // n)
            for i, old in mass.items():
                enlarged[i + shift] += old * k
        mass = enlarged
    return scale, mass


def exact(cases, conditioned):
    blocks = defaultdict(list)
    for c in cases:
        blocks[c.tag, c.p.kind if conditioned else None].append(c)
    halves = [[], []]
    for block in blocks.values():
        n = len(block)
        counts = distribution([c.x.kind for c in block], [c.h.kind for c in block])
        # Arithmetic shortcut: keep the factors 7 and 11 off the other grid.
        halves[n % 7 == 0 or n % 11 == 0].append((n, counts))
    u, a = combine(halves[0])
    v, b = combine(halves[1])
    grid = sorted(b)
    cumulative = [0, *accumulate(b[i] for i in grid)]
    # Observed score plus its constant offset is the raw match count.
    matches = sum(c.x.kind == c.h.kind for c in cases)
    num = sum(m * cumulative[bisect_right(grid, (matches*u - i)*v // u)] for i, m in a.items())
    return Fraction(num, sum(a.values()) * sum(b.values()))


if __name__ == "__main__":
    check()
    source = Path(__file__).resolve()
    reader = runpy.run_path(str(source.with_name("second.py")))
    file = source.parents[1] / "behaviour-labels" / "deployments.csv"
    sample = reader["select"](sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else file)
    if len(sample) != 145:
        raise ValueError("check selection before scoring")
    for conditional in (True, False):
        p = exact(sample, conditional)
        print("tag + P" if conditional else "tag", "iid", float(p), p)
