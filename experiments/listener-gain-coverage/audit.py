"""Enumerate the complete panel law, refitting on all but one date."""

from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from math import comb, lcm


def compositions(n, k):
    if k == 1:
        yield (n,), 1
        return
    for i in range(n + 1):
        for rest, ways in compositions(n - i, k - 1):
            yield (i,) + rest, comb(n, i) * ways


def panels(last, copies, p):
    # First ten dates each contain one or two independent signs.
    law = [comb(copies, i) * p**i * (1 - p) ** (copies - i) for i in range(copies + 1)]
    for counts, ways in compositions(10, len(law)):
        mass = F(ways)
        dates = ()
        for i, count in enumerate(counts):
            mass *= law[i] ** count
            dates += (F(2 * i, copies) - 1,) * count
        m = last * copies
        if not m:
            yield dates, mass
        else:
            for i in range(m + 1):
                yield (
                    dates + (F(2 * i, m) - 1,),
                    mass * comb(m, i) * p**i * (1 - p) ** (m - i),
                )


def mean(values):
    return sum(values) / len(values)


def gain(test, train):
    # Orthogonal columns. Both fits have history and context slopes 5/44.
    b = F(5, 44) * train
    return b * test / 2 - 2 * b**2


@lru_cache(None)
def fit(dates):
    total = sum(dates)
    return tuple(gain(z, (total - z) / (len(dates) - 1)) for z in dates)


def target(last, copies, p, fixed):
    n = 10 + bool(last)
    mu = 2 * p - 1
    # Mean variance of held-out folds' training averages.
    variance = (1 - mu**2) * (10 + (F(1, last) if last else 0)) / (copies * n * (n - 1))
    return gain(mu, mu) - (0 if fixed else 2 * F(5, 44) ** 2 * variance)


@lru_cache(None)
def draws(freq):
    distribution = []
    for counts, ways in compositions(sum(freq), len(freq)):
        for f, m in zip(freq, counts):
            ways *= f**m
        distribution.append((counts, ways))
    return distribution


def interval(scores):
    n = len(scores)
    hist = Counter(scores)
    denom = lcm(*(x.denominator for x in hist))
    units = [int(x * denom) for x in hist]
    sums = Counter()
    for counts, ways in draws(tuple(hist.values())):
        sums[sum(m * x for m, x in zip(counts, units))] += ways
    assert sum(sums.values()) == n**n
    cumulative = 0
    bounds = []
    for total, ways in sorted(sums.items()):
        cumulative += ways
        while len(bounds) < 2 and 40 * cumulative >= (1, 39)[len(bounds)] * n**n:
            bounds.append(F(total, denom * n))
    return bounds


def jackknife(dates, estimate, truth):
    n = len(dates)
    t = F(2228139 if n == 11 else 2262157, 1000000)
    deleted = [mean(fit(dates[:i] + dates[i + 1 :])) for i in range(n)]
    center = mean(deleted)
    radius2 = t**2 * F(n - 1, n) * sum((x - center) ** 2 for x in deleted)
    # Compare squared distances to avoid rounding endpoints.
    miss = (estimate - truth) ** 2 > radius2
    return (
        miss and estimate < truth,
        miss and estimate > truth,
        estimate > 0 and estimate**2 > radius2,
    )


def audit(last, copies, p):
    primary = (last, copies, p) == (10, 1, F(3, 4))
    digest = sha256()
    truth = target(last, copies, p, False)
    fixed_truth = target(last, copies, p, True)
    totals = {name: Counter() for name in ("date", "delete", "fixed")}
    for dates, mass in panels(last, copies, p):
        scores = fit(dates)
        estimate = mean(scores)
        low, high = interval(scores)
        fixed = tuple(gain(z, 2 * p - 1) for z in dates)
        a, b = interval(fixed)
        flags = {
            "date": (high < truth, low > truth, low > 0),
            "delete": jackknife(dates, estimate, truth),
            "fixed": (b < fixed_truth, a > fixed_truth, a > 0),
        }
        for name, (below, above, positive) in flags.items():
            row = totals[name]
            row["weight"] += mass
            row["average"] += mass * (mean(fixed) if name == "fixed" else estimate)
            row["below"] += mass * below
            row["above"] += mass * above
            row["positive"] += mass * positive
        if primary:
            digest.update(f"{scores} {low} {high} {mass}\n".encode())
            if sum(dates[:10]) in (0, 8) and dates[-1] == F(3, 5):
                print(
                    "example",
                    sum(z > 0 for z in dates[:10]),
                    8,
                    "gain, lo, hi",
                    *map(float, (estimate, low, high)),
                )
    if primary:
        print("primary digest", digest.hexdigest())
        print(
            "primary exact coverage",
            1 - totals["date"]["below"] - totals["date"]["above"],
        )
    for name, row in totals.items():
        expected = fixed_truth if name == "fixed" else truth
        assert row["weight"] == 1 and row["average"] == expected
        coverage = 1 - row["below"] - row["above"]
        rates = [row["below"], coverage, row["above"], row["positive"]]
        print(
            f"{last:2} {copies} {p} {name:6} {float(expected):+.8f}",
            *(f"{100 * float(r):9.5f}" for r in rates),
        )


if __name__ == "__main__":
    print(
        "D11_blocks independent_signs_per_block p method target below% cover% above% lower>0%"
    )
    for probability in (F(3, 4), F(1, 2)):
        for independent in (1, 2):
            for blocks in (10, 1, 0):
                audit(blocks, independent, probability)
