"""Exact date-block bootstrap of the pooled difference. Enumerate count vectors."""

from fractions import Fraction
from collections import Counter
from math import factorial, prod
from pathlib import Path

block = (
    Path(__file__)
    .with_name("result.txt")
    .read_text()
    .split("Common\n", 1)[1]
    .split("pooled")[0]
)
pairs = []
for line in block.splitlines():
    left, right = (list(map(int, p.split())) for p in line.split(" ", 1)[1].split("|"))
    if left[0]:
        pairs.append((left[0], left[4] - right[4], left[-1] - right[-1]))


def compositions(n, k):
    if k == 1:
        yield (n,)
        return
    for i in range(n + 1):
        for tail in compositions(n - i, k - 1):
            yield (i,) + tail


k = len(pairs)
for label, penalty in [("substitutions", 0), ("including neighbour losses", 1)]:

    def score(w):
        return Fraction(
            sum(t * (a + b * penalty) for t, (_, a, b) in zip(w, pairs)),
            sum(t * n for t, (n, _, _) in zip(w, pairs)),
        )

    hist = Counter()
    for w in compositions(k, k):
        hist[score(w)] += factorial(k) // prod(map(factorial, w))
    assert sum(hist.values()) == k**k

    def quantile(p):
        total = 0
        for x, count in sorted(hist.items()):
            total += count
            if 1000 * total >= p * k**k:
                return round(float(x) * 100, 3)

    print(
        label,
        "pp, date bootstrap 95%",
        round(float(score([1] * k)) * 100, 3),
        quantile(25),
        quantile(975),
    )
