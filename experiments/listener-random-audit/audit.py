"""Exact operating characteristics of a two-stage sign test."""

from fractions import Fraction as F
from functools import cache
from math import comb


N = 40
BUDGETS = (0, 5, 10, 20)
HALF_LEVEL = F(1, 40)


@cache
def fair_tail(n, k):
    return F(sum(comb(n, i) for i in range(k, n + 1)), 2**n)


K = next(k for k in range(N + 1) if fair_tail(N, k) <= HALF_LEVEL)


@cache
def hyper_tail(u, positives, audited, at_least):
    return F(
        sum(
            comb(positives, x) * comb(u - positives, audited - x)
            for x in range(max(at_least, audited - (u - positives)), min(positives, audited) + 1)
        ),
        comb(u, audited),
    )


@cache
def certification(s, u, budget):
    """Minimum number of sampled positives required to pass."""
    if s >= K:
        return 0
    audited = min(u, budget)
    boundary = min(u, K - 1 - s)
    cutoff = next(
        x for x in range(audited + 2)
        if hyper_tail(u, boundary, audited, x) <= HALF_LEVEL
    )
    assert hyper_tail(u, boundary, audited, cutoff) <= HALF_LEVEL
    return cutoff


def direct_cohorts(n, probabilities):
    a, b, c, d = probabilities
    for s in range(n + 1):
        for m in range(n - s + 1):
            for t in range(n - s - m + 1):
                missing_negative = n - s - m - t
                ways = comb(n, s) * comb(n - s, m) * comb(n - s - m, t)
                yield (s, m, t), ways * a**s * b**m * c**t * d**missing_negative


def sequential_cohorts(n, probabilities):
    distribution = {(0, 0, 0): F(1)}
    for _ in range(n):
        next_distribution = {}
        for (s, m, t), mass in distribution.items():
            for counts, probability in zip(
                ((s + 1, m, t), (s, m + 1, t), (s, m, t + 1), (s, m, t)), probabilities
            ):
                next_distribution[counts] = next_distribution.get(counts, F(0)) + mass * probability
        distribution = next_distribution
    return distribution.items()


def summarize(cohorts):
    complete_case = oracle = total = F(0)
    pass_rates = dict.fromkeys(BUDGETS, F(0))
    mean_loads = dict.fromkeys(BUDGETS, F(0))
    for (s, m, t), weight in cohorts:
        total += weight
        u = N - s - m
        if fair_tail(s + m, s) <= F(1, 20):
            complete_case += weight
        if s + t >= K:
            oracle += weight
        for budget in BUDGETS:
            audited = min(budget, u)
            pass_rates[budget] += weight * hyper_tail(u, t, audited, certification(s, u, budget))
            mean_loads[budget] += weight * audited
    assert total == 1
    return pass_rates, mean_loads, oracle, complete_case


def main():
    print(f"N={N}, positive threshold K={K}, null tail={float(fair_tail(N, K)):.6f}")
    print("p q+ q- | audited-rule pass at budget 0, 5, 10, 20 | loads | oracle | complete case")
    results = {}
    for p in (F(1, 2), F(3, 4)):
        for plus, minus in ((F(3, 4), F(3, 4)), (F(1), F(1, 2))):
            probabilities = (p * plus, (1 - p) * minus, p * (1 - plus), (1 - p) * (1 - minus))
            result = summarize(direct_cohorts(N, probabilities))
            assert result == summarize(sequential_cohorts(N, probabilities))
            rates, loads, oracle, complete_case = result
            results[p, plus, minus] = rates
            rates_text = " ".join(f"{float(v):.5f}" for v in rates.values())
            loads_text = " ".join(f"{float(v):.2f}" for v in loads.values())
            print(f"{p} {plus} {minus} | {rates_text} | {loads_text} | {float(oracle):.5f} | {float(complete_case):.5f}")
    for s in range(K):
        for u in range(N - s + 1):
            for budget in BUDGETS:
                certification(s, u, budget)
    target = results[F(3, 4), F(3, 4), F(3, 4)]
    controlled = all(max(v.values()) <= F(1, 20) for (p, _, _), v in results.items() if p == F(1, 2))
    print(f"Budget 10 power gain: {float(target[10] - target[0]):.5f}")
    print("Gate:", "pass" if controlled and target[10] - target[0] >= F(1, 10) else "miss")
    print("Exact recurrence and boundary false-certification checks passed.")


if __name__ == "__main__":
    main()
