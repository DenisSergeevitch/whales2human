"""Exact sensitivity of T-3362 to one false-positive reviewed sign."""
from fractions import Fraction
from functools import cache
from math import comb

N = 40
K = 27
BUDGETS = (5, 10, 20)


@cache
def samples(u, t, a):
    denominator = comb(u, a)
    return tuple((x, Fraction(comb(t, x) * comb(u - t, a - x), denominator))
                 for x in range(max(0, a - u + t), min(a, t) + 1))


@cache
def threshold(s, u, a):
    if s >= K:
        return 0
    tail = Fraction(0)
    for x, mass in reversed(samples(u, min(u, K - 1 - s), a)):
        tail += mass
        if 40 * tail > 1:
            return x + 1
    raise AssertionError("The entire distribution must cross the level")


def rates(weights):
    good = [[Fraction(0)] * 4 for _ in BUDGETS]
    baseline = oracle = total = 0
    for s in range(N + 1):
        for t in range(N - s + 1):
            for j in range(N - s - t + 1):
                k = N - s - t - j
                weight = (comb(N, s) * comb(N - s, t) * comb(N - s - t, j)
                          * weights[0]**s * weights[1]**t
                          * weights[2]**j * weights[3]**k)
                if not weight:
                    continue
                total += weight
                baseline += weight * (s >= K)
                oracle += weight * (s + t >= K)
                u = t + k
                for budget, result in zip(BUDGETS, good):
                    a = min(u, budget)
                    cutoff = threshold(s, u, a)
                    for x, mass in samples(u, t, a):
                        raised = min(a, x + 1)
                        corrected = max(0, raised - 1)
                        assert corrected <= x
                        for i, v in enumerate((x, max(0, x - 1), raised, corrected)):
                            if v >= cutoff:
                                result[i] += weight * mass
    assert total == sum(weights)**N
    return [float(Fraction(v, total)) for v in (baseline, oracle)], [
        [float(v / total) for v in row] for row in good
    ]


def worst_coverage(budget):
    totals = [Fraction(0), Fraction(0)]
    for positives in range(N + 1):
        maxima = [Fraction(0), Fraction(0)]
        for s in range(positives + 1):
            t = positives - s
            for missing_negatives in range(N - positives + 1):
                u = t + missing_negatives
                a = min(u, budget)
                cutoff = threshold(s, u, a)
                distribution = samples(u, t, a)
                for allowance in (0, 1):
                    passage = sum(
                        mass for x, mass in distribution
                        if max(0, min(a, x + 1) - allowance) >= cutoff
                    )
                    maxima[allowance] = max(maxima[allowance], passage)
        for allowance, maximum in enumerate(maxima):
            totals[allowance] += comb(N, positives) * maximum
    return [float(total / 2**N) for total in totals]


if __name__ == "__main__":
    assert sum(comb(N, i) for i in range(K, N + 1)) * 40 <= 2**N
    assert sum(comb(N, i) for i in range(K - 1, N + 1)) * 40 > 2**N
    for name, weights in [
        ("null equal", (3, 1, 3, 1)),
        ("null selective", (2, 0, 1, 1)),
        ("alternative equal", (9, 3, 3, 1)),
        ("alternative selective", (6, 0, 1, 1)),
    ]:
        base, table = rates(weights)
        print(name, "first-pass/full truth", *(f"{v:.5f}" for v in base))
        print("budget original corrected original+flip corrected+flip")
        for a, row in zip(BUDGETS, table):
            print(a, *(f"{x:.5f}" for x in row))
    print("worst null coverage budget 10 original+flip corrected+flip",
          *(f"{x:.5f}" for x in worst_coverage(10)))
