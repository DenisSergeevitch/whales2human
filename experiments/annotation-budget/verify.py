"""Second check of the four sole survivors and all eligibility decisions."""

from pathlib import Path
import numpy as np
from scipy.stats import binomtest, t


def primary():
    # Rebuild the primary stratum samples without batch arrays or the first scorer.
    sizes = np.array([60, 48, 40, 30, 20]) // 2
    limits = t.ppf(0.975, sizes - 1)
    hits = np.zeros(5, int)
    for i in range(5000):
        rng = np.random.default_rng(196000 + i)
        exposed = np.tile([0] * 6 + [1] * 6, 240)
        truth = (rng.random(2880) < 0.5 + 0.05 * exposed).astype(int)
        overwrite = rng.random(2880) < np.repeat([0.30, 0.05], [720, 2160])
        early = np.where(overwrite, exposed, truth)
        rng.random(960)
        blind1 = truth ^ (rng.random(2880) < 0.02)
        blind2 = truth ^ (rng.random(2880) < 0.02)
        reviewed = (blind1 + blind2) / 2
        rng.random(960)
        rng.permutation(2880)
        order = rng.permutation(240)
        change = (reviewed - early).reshape(240, 12)
        shifts = change[:, 6:].mean(1) - change[:, :6].mean(1)

        def contrast(vals):
            return vals[exposed == 1].mean() - vals[exposed == 0].mean()

        bias = contrast(early) - contrast(truth)
        estimate = 0.0
        variance = 0.0
        for group in (order[order < 60], order[order >= 60]):
            n = len(group)
            x = shifts[group][:30]
            mean = x.cumsum()[sizes - 1] / sizes
            sq = (x * x).cumsum()[sizes - 1]
            estimate = estimate + n / 240 * mean
            variance = variance + (n / 240) ** 2 * (sq - mean**2 * sizes) / (
                sizes - 1
            ) * (1 / sizes - 1 / n)
        hits += abs(estimate + bias) <= limits * np.sqrt(np.maximum(0, variance))
    return dict(zip(2 * sizes, hits))


def main():
    hits = primary()
    scores = Path(__file__).with_name("scores.txt").read_text().splitlines()[7:127]
    assert len(scores) == 120
    survivors = []
    for row in scores:
        initial, blind, design, _, sample, _, _, coverage, upper, passed = row.split()
        count = round(float(coverage) * 5000)
        bound = binomtest(count, 5000).proportion_ci(method="wilson").high
        assert abs(bound - float(upper)) < 0.00000051
        assert (bound >= 0.95) == bool(int(passed))
        if initial == "mark" and blind == "0" and design == "scene_strata":
            assert count == hits[int(sample)]
        if bound >= 0.95:
            survivors.append((initial, blind, design, sample, count))
    print("Individually eligible designs", survivors)
    assert len(survivors) == 4


if __name__ == "__main__":
    main()
