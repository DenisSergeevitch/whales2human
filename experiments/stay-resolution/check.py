"""Independent label-word check, with a circular shift stress."""
from fractions import Fraction as Q
from functools import cache
from itertools import combinations, product
from math import prod
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from resolution import capacity, save


@cache
def words(n, k):
    return [sum(2**i for i in bit) for bit in combinations(range(n), k)]


def options(x, n, circular):
    if not circular:
        return words(n, x.bit_count())
    mask = 2**n-1
    return sorted({(x >> i) | ((x << (n-i)) & mask) for i in range(n)})


def worst(labels, circular, errors):
    # One all-nondescending cell per date. Each string is in encounter order.
    observed = int("".join(labels), 2)
    candidates = [0]
    for row in labels:
        n = len(row)
        updates = options(int(row, 2), n, circular)
        candidates = [(prev << n)+v for prev in candidates for v in updates]
    assert observed in candidates and len(set(candidates)) == len(candidates)
    margins, tails = [], []
    for flip in [0]+([1 << i for i in range(sum(map(len, labels)))] if errors else []):
        y = observed ^ flip
        miss = (observed ^ y).bit_count()
        margins.append(y.bit_count()-miss)
        tails.append(Q(sum((z ^ y).bit_count() <= miss for z in candidates), len(candidates)))
    return max(tails), min(margins)


def direct_checks(out):
    rows = []
    for labels in (["111000"]*2, ["101010"]*2, ["1100"]*3, ["1100"]*3+["10"],
                   ["1010"]*3+["10"], ["10"]*7, ["111110000"]*2):
        for circular, errors in product((False, True), (0, 1)):
            results = []
            for omit in range(-1, len(labels)):
                kept = [row for i, row in enumerate(labels) if i != omit]
                p, d = worst(kept, circular, errors)
                if not circular:
                    assert (p, d) == capacity([(len(k), k.count("1"), 0) for k in kept], errors)
                results.append((p, d))
            rows.append(dict(fast_patterns=" ".join(labels), circular=circular, errors=errors,
                             worst_p=str(max(t[0] for t in results)),
                             smallest_margin=min(t[1] for t in results)))
    save(out, "rotations.csv", rows)
    for n in range(1, 15):
        for f in range(n+1):
            s = "1"*f+"0"*(n-f)
            for errors in (0, 1):
                assert worst([s], False, errors) == capacity([(n, f, 0)], errors)
    print("literal permutations and all one-answer reversals checked")


if __name__ == "__main__":
    direct_checks(Path(sys.argv[1]))
