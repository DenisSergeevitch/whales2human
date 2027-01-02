"""Reconstruct the primary panel from binary labels and convolve date scores."""

from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from hashlib import sha256
from itertools import product
from math import comb, lcm


def rows(sign):
    for h, c, x in product((-1, 1), repeat=3):
        for r in range(8):
            yield (1, h, c, x), int(r < 4 + h + c + sign * x)


@lru_cache(None)
def regression(positive, width):
    # Solve each model's penalized normal equations on the training
    # mixture. Both directions repeat each block.
    matrix = [[Q(0)] * (width + 1) for _ in range(width)]
    for sign, weight in ((1, positive), (-1, 1 - positive)):
        for features, label in rows(sign):
            for i, a in enumerate(features[:width]):
                for j, b in enumerate((*features[:width], label)):
                    matrix[i][j] += weight * a * b / 64
    for i in range(1, width):
        matrix[i][i] += Q(1, 10)
    for i in range(width):
        pivot = matrix[i][i]
        matrix[i] = [v / pivot for v in matrix[i]]
        for k in range(width):
            if k != i:
                matrix[k] = [a - matrix[k][i] * b for a, b in zip(matrix[k], matrix[i])]
    return [row[-1] for row in matrix]


@lru_cache(None)
def loss(training, sign, width):
    beta = regression(training, width)
    total = Q(0)
    for features, label in rows(sign):
        prediction = sum(a * b for a, b in zip(features, beta))
        assert 0 < prediction < 1
        total += 2 * (prediction - label) ** 2
    return total / 64


def score(panel, i):
    training = sum(panel[:i] + panel[i + 1 :]) / 10
    return sum(
        weight * (loss(training, sign, 3) - loss(training, sign, 4))
        for sign, weight in ((1, panel[i]), (-1, 1 - panel[i]))
    )


def bounds(scores):
    scale = lcm(*(x.denominator for x in scores))
    single = Counter(int(x * scale) for x in scores)
    dist = {0: 1}
    for _ in range(11):
        new = Counter()
        for value, count in dist.items():
            for x, freq in single.items():
                new[value + x] += count * freq
        dist = new
    assert sum(dist.values()) == 11**11

    # 11**11 is odd, so neither tail can equal 1/40.
    def tail(reverse):
        remaining = 11**11 // 40
        for value in sorted(dist, reverse=reverse):
            remaining -= dist[value]
            if remaining < 0:
                return Q(value, 11 * scale)

    return tail(False), tail(True)


def check():
    digest = sha256()
    outcomes = []
    for a in range(10, -1, -1):
        for b in range(11):
            panel = [Q(0)] * (10 - a) + [Q(1)] * a + [Q(b, 10)]
            scores = tuple(score(panel, i) for i in range(11))
            low, high = bounds(scores)
            mass = Q(comb(10, a) * comb(10, b) * 3 ** (a + b), 4**20)
            outcomes.append((sum(scores) / 11, low, high, mass))
            digest.update(f"{scores} {low} {high} {mass}\n".encode())
    truth = sum(x * w for x, _, _, w in outcomes)
    coverage = sum(w for _, lo, hi, w in outcomes if lo <= truth <= hi)
    print("primary digest", digest.hexdigest())
    print("target", truth, "coverage", coverage)
    assert sum(w for _, _, _, w in outcomes) == 1
    assert (
        digest.hexdigest()
        == "510fd467cc1f7998f03dcf5c0cce7b9dba37e1a9fb5c90c68b594c5a906f0847"
    )
    assert coverage == Q(208554794337, 274877906944)


if __name__ == "__main__":
    check()
