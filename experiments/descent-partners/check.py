"""Independent check by explicit row subsets and integer polynomial products."""
from collections import Counter
from fractions import Fraction
from functools import cache
from hashlib import sha256
from itertools import combinations, product
from math import prod
from pathlib import Path

report = Path(__file__).resolve().parents[1] / "descent-click-forecast/output.txt"
data = report.read_bytes()
if sha256(data).hexdigest() != "d297c804d39ca7e93aab8a299db50e08d1d9be8d2f0d2b7ced1237de0991c4f0":
    raise ValueError("Wrong input")
lines = data.decode().splitlines()

# Each digit counts assignments giving a particular score. No carry since
# even all binary vectors of the entire roster number less than the radix.
BASE = 2**96


@cache
def digit_counts(outcomes, count, previous=(), target=0):
    tally = Counter()
    for chosen in combinations(range(len(outcomes)), count):
        if previous and sum(previous[i] for i in chosen) != target:
            continue
        tally[sum(outcomes[i] for i in chosen)] += 1
    return sum(BASE**k * v for k, v in tally.items())


def enumerate_day(day, line):
    date, positive, negative = line.split()[:3]
    assert day.startswith(date)
    _, none, d, a, changes = map(int, day[11:].replace("[", "").replace("]", "").split())
    hits, total = map(int, positive.split("/"))
    z, empty = map(int, negative.split("/"))
    assert not none and a == total
    active = (1,) * hits + (0,) * (a - hits)
    zeros = (1,) * z + (0,) * (empty - z)
    coarse = digit_counts(active + zeros, a)
    # Choose which actual zero labels are deep. Collapse identical outcomes.
    worlds = set()
    for deep in {tuple(zeros[i] for i in ids) for ids in combinations(range(empty), d)}:
        now = (1,) * a + (0,) * d
        y = active + deep
        for changes_at in combinations(range(a + empty), changes):
            before = tuple(bit ^ (i in changes_at) for i, bit in enumerate(now))
            worlds.add(tuple(sorted(zip(now, y, before))))
    # Filter candidate assignments to those with the original count active
    # in BOTH minutes. As the recent total is fixed, this preserves both blocks.
    counts = set()
    for rows in worlds:
        x, y, old = zip(*rows)
        strict = digit_counts(y, a, old, sum(i * j for i, j in zip(x, old)))
        counts.add((strict, digit_counts(y, a), coarse))
    return hits, len(worlds), counts


@cache
def distribution(poly):
    values = {}
    i = 0
    while poly:
        poly, digit = divmod(poly, BASE)
        if digit:
            values[i] = digit
        i += 1
    return values


@cache
def evaluate(truth, reference, observed):
    f = distribution(truth)
    g = distribution(reference)
    assert observed in f and f.keys() <= g.keys()
    tail = lambda k: Fraction(sum(v for i, v in g.items() if i >= k), sum(g.values()))
    accept = {k for k in f if tail(k) <= Fraction(1, 20)}
    results = [tail(observed)]
    for odds in (1, 2, 4):
        weights = {k: v * odds**k for k, v in f.items()}
        results.append(Fraction(sum(weights[k] for k in accept), sum(weights.values())))
    if truth == reference:
        # Allocate .05 probability to the largest ratios in turn.
        left = Fraction(1, 20)
        best = Fraction()
        for k in sorted(f, reverse=True):
            used = min(left, Fraction(f[k], sum(f.values())))
            best += used * 4**k * sum(f.values()) / sum(weights.values())
            left -= used
        assert left == 0
        results.append(best)
    return tuple(results)


for label, start in (("raw", 6), ("deleted", 22)):
    days = [enumerate_day(lines[84+i], lines[start+i]) for i in range(7)]
    for omit in (None, 5, 3):
        hits, sizes, options = zip(*(day for i, day in enumerate(days) if i != omit))
        print(label, "omit index", omit, prod(sizes), "completions")
        results = [set(), set(), set()]
        for selection in product(*options):
            strict, depth, group = map(prod, zip(*selection))
            for collection, rule in zip(results, (strict, depth, group)):
                collection.add(evaluate(strict, rule, sum(hits)))
        for name, rows in zip(("history", "depth", "group"), results):
            p, size, double, four = [*zip(*rows)][:4]
            print(name, "min p, max size/x2/x4", min(p), max(size), max(double), max(four))
        print("best randomized x4", max(r[4] for r in results[0]))
