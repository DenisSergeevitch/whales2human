"""Rebuild #929 through its independent reader and solve the dual problem."""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import catch_up_check as replay


def ceiling(terms, budget):
    # A piecewise linear minimum occurs at a knot (or at zero).
    assert 0 < budget <= math.fsum(cap for cap, _ in terms)
    return min(z * budget + math.fsum(cap * (rate-z) for cap, rate in terms if rate > z)
               for z in {0.0, *(r for _, r in terms)})


def synthetic():
    """Direct normalization checks both common-factor calculations."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from run import bounds

    rng = random.Random(929)
    for _ in range(120):
        pairs = []
        for _ in range(12):
            p = rng.random()
            pairs.append((p, rng.random() * (1-p)))
        for boost in (False, True):
            factor = rng.uniform(.05, .95)
            spill = budget = 0.0
            terms = []
            for p, q in pairs:
                weights = (p, q/factor, 1-p-q) if boost else (p*factor, q, 1-p-q)
                dp = p - weights[0]/sum(weights)
                dq = weights[1]/sum(weights) - q
                budget += dq if boost else dp
                spill += dp if boost else dq
                terms.append((1-q, p/(1-q)) if boost else (p, q/(1-p)))
            low, common, high = bounds(pairs, budget, boost)
            assert abs(common - spill) < 1e-10
            assert abs(high - ceiling(terms, budget)) < 1e-10
            assert low <= common + 1e-10 and common <= high + 1e-10


def verify(root):
    payload, books = replay.inputs(root)
    a, first, _ = replay.cohort(*replay.load_s19(payload))
    b, second, _ = replay.cohort(replay.load_s04(payload, books), replay.DATE, s04=True)
    waits = first + second
    tags = a | b
    risks = replay.risk_sets(waits, tags)
    design = replay.design(risks, replay.histories(tags))
    beta = replay.fit(design)
    counts, expected, ratio, _ = replay.counts(design, beta)
    assert (len(waits), sum(iv.event for iv in waits), counts[1:3]) == (1246, 1193, [121, 287])
    d = expected[1] - counts[1]
    late = counts[2] - expected[2]
    down, up = [], []
    for _, events, vectors in design:
        # Keep the three unnormalized totals separate, including tied starts.
        early_weight = late_weight = rest = 0.0
        for row, n in vectors.items():
            w = n * math.exp(math.fsum(row[j]*beta[j] for j in range(4, 9)))
            if row[1]:
                early_weight += w
            elif row[2]:
                late_weight += w
            else:
                rest += w
        total = early_weight + late_weight + rest
        k = sum(events.values())
        if late_weight + rest > 0:
            down.append((k * early_weight / total, late_weight / (late_weight + rest)))
        if late_weight > 0 and early_weight + rest > 0:
            up.append((k * (early_weight + rest) / total, early_weight / (early_weight + rest)))
    early_limit = ceiling(down, d) / d
    late_limit = ceiling(up, late)
    print("D L C", d, late, ratio)
    print("max early-only C", early_limit)
    print("max late-only dip", late_limit)
    # Regression targets from the primary replay, added after scoring.
    for actual, expected in zip((d, late, ratio, early_limit, late_limit),
                                (35.461499, 44.239816, 1.247545, .419457, 19.750343)):
        assert abs(actual - expected) < 1e-6


if __name__ == "__main__":
    assert ceiling([(.5, 1), (.5, 0)], .75) == .5
    assert ceiling([(.5, .25), (.25, .75)], .5) == .25
    if sys.argv[1:] == ["--test"]:
        synthetic()
        print("dual checks and 240 normalization tests passed")
    else:
        verify(Path(sys.argv[1]))
