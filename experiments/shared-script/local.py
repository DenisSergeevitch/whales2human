"""T-4299. Sharp ranges over all common orders of the shared landmarks."""

import argparse
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import permutations, product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import script  # noqa: E402
import verify  # noqa: E402

NAMES = ("A", "B", "A only", "B only", "X", "H")
ZERO = (0,)*len(NAMES)


def need(links, rule):
    return [sum(1 << j for j, p in enumerate(links) if verify.precedes(p, q, rule)) for q in links]


def increment(a, b):
    if a is None:
        return ZERO
    x, y = a[0] != b[0], a[1] != b[1]
    return (x, y, x and not y, y and not x, x != y, x or y)


def optimize(labels, before):
    """Traverse all ideals of the precedence relation. Extrema need not coincide."""
    size = 0

    @lru_cache(None)
    def choices(mask):
        result = [k for k in script.bits(mask) if not (before[k] & mask)]
        if mask and not result:
            raise ValueError("contradictory time order")
        return result

    def visit():
        nonlocal size
        size += 1
        if size > 1_000_000:
            raise RuntimeError("state limit")

    @lru_cache(None)
    def changes(mask, previous):
        visit()
        if not mask:
            return ZERO, ZERO
        small = [len(labels)]*len(NAMES)
        large = list(ZERO)
        for k in choices(mask):
            current = labels[k]
            lo, hi = changes(mask ^ (1 << k), current)
            for i, d in enumerate(increment(previous, current)):
                small[i] = min(small[i], lo[i]+d)
                large[i] = max(large[i], hi[i]+d)
        return tuple(small), tuple(large)

    @lru_cache(None)
    def resets(mask, used):
        visit()
        if not mask:
            return 0
        best = len(labels)
        for k in choices(mask):
            left = mask ^ (1 << k)
            pair = labels[k]
            clashes = any((a == pair[0]) != (b == pair[1]) for a, b in used)
            if not clashes:
                best = min(best, resets(left, used | {pair}))
            if used:
                best = min(best, 1 + resets(left, frozenset([pair])))
        return best

    all_items = (1 << len(labels))-1
    result = (*changes(all_items, None), resets(all_items, frozenset()))
    changes.cache_clear()
    resets.cache_clear()
    choices.cache_clear()
    return result, size


def brute(labels, before):
    """Enumerate full orders. For each, the longest injective prefix is safe."""
    vectors = []
    cuts = []
    for order in permutations(range(len(labels))):
        if any(before[k] >> j & 1 for i, k in enumerate(order) for j in order[i+1:]):
            continue
        a = [labels[k][0] for k in order]
        b = [labels[k][1] for k in order]
        x = {j for j in range(1, len(a)) if a[j] != a[j-1]}
        y = {j for j in range(1, len(b)) if b[j] != b[j-1]}
        vectors.append(tuple(map(len, [x, y, x-y, y-x, x^y, x | y])))
        start = count = 0
        for end in range(1, len(order)+1):
            pairs = set(zip(a[start:end], b[start:end], strict=True))
            if len(pairs) > min(len(set(a[start:end])), len(set(b[start:end]))):
                start = end-1
                count += 1
        cuts.append(count)
    columns = list(zip(*vectors, strict=True))
    return tuple(map(min, columns)), tuple(map(max, columns)), min(cuts)


def audit(links, rule, exhaustive=False):
    labels = [z.labels for z in links]
    pred = need(links, rule)
    reverse = [sum(1 << j for j, v in enumerate(pred) if v >> i & 1) for i in range(len(links))]
    result, count = optimize(labels, pred)
    back, other = optimize(labels, reverse)
    assert result == back
    if exhaustive:
        assert result == brute(labels, pred)
    return result, max(count, other)


def tests():
    from random import Random
    rng = Random(4299)
    for n in range(1, 8):
        for _ in range(10):
            def span(i):
                t = i+rng.choice([0, 0, 1])
                return t, t+rng.randint(1, 3)
            block = [script.Link(span(i), span(i), (rng.randrange(3), rng.randrange(3)))
                     for i in range(n)]
            audit(block, "main", True)
    # Three labels versus two. Adjacent comparisons agree but distant ones clash.
    seq = [(0, 0), (1, 1), (2, 0)]
    lo, hi, cuts = optimize(seq, [0, 1, 2])[0]
    assert lo[4] == hi[4] == 0 and cuts == 1
    # In binary alphabets each lone switch toggles the only possible map.
    for seq in product(list(product(range(2), repeat=2)), repeat=4):
        lo, hi, cuts = optimize(seq, [0, 1, 2, 4])[0]
        assert lo[4] == hi[4] == cuts
    print("70 exhaustive examples, 256 binary paths, one three-class counterexample")


def report(dataset, rule, title):
    totals = defaultdict(Counter)
    largest = 0
    for (day, _, _), links in sorted(dataset.items()):
        if not links:
            continue
        (lo, hi, resets), peak = audit(links, rule)
        first = totals[day]
        first["edges"] += len(links)-1
        first["resets"] += resets
        for j, name in enumerate(NAMES):
            first[name, 0] += lo[j]
            first[name, 1] += hi[j]
        largest = max(largest, peak)
    print(title, "date edges", *NAMES, "resets")
    def show(label, row):
        print(label, row["edges"], *(f"{row[k, 0]}-{row[k, 1]}" for k in NAMES), row["resets"])
    for j, row in enumerate(totals.values(), 1):
        show(j, row)
    show("all", sum(totals.values(), Counter()))
    print("dates with forced disagreement", sum(v["X", 0] > 0 for v in totals.values()),
          "peak visited states", largest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s19a", type=Path)
    args = parser.parse_args()
    tests()
    groups = script.read(args.s19a)
    masses = defaultdict(Counter)
    for (day, tags, _), v in groups.items():
        masses[day][tags] += len(v)
    best = {d: min(row, key=lambda a: (-row[a], a)) for d, row in masses.items()}
    report(groups, "main", "primary")
    report(groups, "wide", "wide")
    report({k: v for k, v in groups.items() if k[1] == best[k[0]]}, "main", "one pair")
    report({k: [z for z in v if z.usual] for k, v in groups.items()}, "main", "usual")
    report({k: v for k, v in groups.items() if not any(t.endswith(script.FAULTS) for t in k[1])},
           "main", "drop faults")


if __name__ == "__main__":
    main()
