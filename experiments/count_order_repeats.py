"""Counts under composition shuffling, a descriptive follow-up to count_order."""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import pairwise
import json
from math import factorial, prod
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import count_order as co


@lru_cache(maxsize=None)
def histogram(counts, last=-1):
    """Count distinct completions by how many neighboring labels coincide."""
    if sum(counts) == 0:
        return Counter({0: 1})
    out = Counter()
    for x, n in enumerate(counts):
        if n:
            left = counts[:x] + (n-1,) + counts[x+1:]
            for ties, multiplicity in histogram(left, x).items():
                out[ties + (x == last)] += multiplicity
    return out


def describe(blocks):
    total = observed = 0
    mean = Fraction()
    dist = Counter({0: 1})
    for b in blocks:
        seq = b.seq
        total += len(seq)-1
        observed += sum(x == y for x, y in pairwise(seq))
        counts = tuple(sorted(Counter(seq).values()))
        mean += Fraction(sum(n*(n-1) for n in counts), len(seq))
        hist = histogram(counts)
        assert hist.total() == factorial(len(seq)) // prod(map(factorial, counts))
        updated = Counter()
        for u, m in dist.items():
            for v, n in hist.items():
                updated[u+v] += m*n
        dist = updated
    size = dist.total()
    assert sum(k*v for k, v in dist.items()) == mean*size
    assert dist[observed] > 0

    def percentile(q):
        cum = 0
        for k, v in sorted(dist.items()):
            cum += v
            if cum*40 >= q*size:
                return k

    return dict(blocks=len(blocks), pairs=total, observed=observed, expected=float(mean),
                range95=[percentile(1), percentile(39)], orders=size)


def report(blocks):
    return dict(all=describe(blocks), mixed=describe([b for b in blocks if len(set(b.seq)) > 1]),
                days={d: describe([b for b in blocks if b.day == d])
                      for d in sorted({b.day for b in blocks})})


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('s01', type=Path)
    parser.add_argument('s19a', type=Path)
    args = parser.parse_args()
    print(json.dumps(dict(main=report(co.load(args.s01, co.S01)[0]),
                          transfer=report(co.load(args.s19a, co.S19A)[0])), indent=2))
