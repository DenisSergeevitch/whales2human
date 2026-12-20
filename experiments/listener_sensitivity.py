"""F05 arithmetic and a synthetic, day-clustered planning example. No external files."""

import argparse
from collections import Counter
from math import comb, sqrt
from random import Random
from statistics import mean

# Eligible fast / slow windows and events, in order of March date in F05.
OBSERVED = ((1, 12, 2), (1, 4, 0), (2, 5, 0), (5, 7, 0))


def simulate_day(rng, index, effect):
    # Both classes share this latent daily risk. Some days have no contrast.
    risk = rng.choice((0.01, 0.04, 0.12))
    fast, slow, _ = OBSERVED[index % len(OBSERVED)]
    if rng.random() < 0.2:
        slow += fast
        fast = 0
    hits = [
        sum(rng.random() < risk + d for _ in range(n))
        for d, n in ((0, slow), (effect, fast))
    ]
    return slow, fast, *hits


def brier(day, p, q):
    ns, nf, ys, yf = day
    return (
        ys * (1 - p) ** 2 + (ns - ys) * p**2 + yf * (1 - q) ** 2 + (nf - yf) * q**2
    ) / (ns + nf)


def decide(days):
    # Hold out an entire day. Train constant and two-bin risk models on
    # precisely the same remaining windows. Add one hit and one miss.
    if (
        sum(a + b > 0 for _, _, a, b in days) < 2
        or sum(f > 0 and s > 0 for s, f, _, _ in days) < 2
    ):
        return "unsupported"
    totals = tuple(map(sum, zip(*days)))
    gains = []
    for day in days:
        s, f, a, b = [t - x for t, x in zip(totals, day)]
        history = (a + b + 1) / (s + f + 2)
        slow, fast = (a + 1) / (s + 2), (b + 1) / (f + 2)
        if fast <= slow:
            return "miss"
        gains.append(brier(day, history, history) - brier(day, slow, fast))
    # One-sided exact sign test on non-ties as a decision heuristic.
    # Shared training folds make it essential to measure null crossings.
    n = sum(v != 0 for v in gains)
    positive = sum(v > 0 for v in gains)
    tail = sum(comb(n, k) for k in range(positive, n + 1)) / 2**n
    return "detect" if mean(gains) >= 0.01 and tail <= 0.05 else "miss"


def run(repeats, seed):
    zero = mean(y / (s + f) for f, s, y in OBSERVED)
    misses = sum(y for _, _, y in OBSERVED)
    print(f"F05 zero Brier {zero:.8f}, missed {misses} events")
    print("days added_risk detect miss unsupported detect_rate MC_SE")
    for n in (4, 12, 24):
        for effect in (0, 0.1, 0.3):
            # Same random numbers across effects at a given sample size.
            rng = Random(seed + n)
            counts = Counter(
                decide([simulate_day(rng, i, effect) for i in range(n)])
                for _ in range(repeats)
            )
            p = counts["detect"] / repeats
            print(
                n,
                effect,
                counts["detect"],
                counts["miss"],
                counts["unsupported"],
                f"{p:.4f}",
                f"{sqrt(p * (1 - p) / repeats):.4f}",
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=int, default=2000)
    parser.add_argument("--seed", type=int, default=140)
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("--repeats must be positive")
    run(args.repeats, args.seed)
