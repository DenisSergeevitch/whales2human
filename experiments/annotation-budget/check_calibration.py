"""Check fresh raw counts, all Wilson decisions, and the complete 60-scene example."""
from collections import Counter
from pathlib import Path
import sys

import numpy as np
from scipy.stats import binomtest, t

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run

METHODS = ("raw", "oracle", "low", "high")
RATES = np.array([0., .02, .05, .10, .20])


def primary(seed):
    # Flat mark indices, original permutations and two 30-scene strata.
    rng = np.random.default_rng(seed)
    side = np.arange(2880) % 12 >= 6
    truth = (rng.random(2880) < .5 + .05*side).astype(int)
    replaced = rng.random(2880) < np.repeat([.30, .05], [720, 2160])
    early = np.where(replaced, side, truth)
    rng.random(960)
    first = truth ^ (rng.random(2880) < .02)
    second = truth ^ (rng.random(2880) < .02)
    overrides = rng.random(960)
    rng.permutation(2880)
    order = rng.permutation(240)
    difference = early-truth
    estimate = difference[side].mean() - difference[~side].mean()
    variance = 0.
    for group in (order[order < 60], order[order >= 60]):
        idx = group[:30, None]*12 + np.arange(12)
        common = overrides[idx//3] < RATES[:, None, None]
        updated = np.where(common, side[idx], (first[idx]+second[idx])*.5)
        correction = updated - early[idx]
        y = correction[:, :, 6:].mean(2) - correction[:, :, :6].mean(2)
        weight = len(group)/240
        estimate = estimate + weight*y.mean(1)
        ss = (y*y).sum(1)-y.sum(1)**2/30
        variance += weight**2*(1/30-1/len(group))*ss/29
    # Mean contrasts of .048 without a shared override and 1 with one.
    rates = np.stack((RATES, np.maximum(RATES-.01, 0), RATES+.01))
    shifts = np.vstack((np.zeros(5), .048*(1-rates)+rates-.05))
    return estimate-shifts, variance


def main():
    lines = (HERE/"calibration.txt").read_text().splitlines()
    raw = Counter()
    for start in range(100000, 105000, 100):
        estimates, _ = run.frame(start)
        for (unit, n, scheme), (_, mask) in estimates.items():
            for i, initial in enumerate(("mark", "triple")):
                for j, b in enumerate(RATES):
                    raw[initial, b, unit, n, scheme] += mask[i, j].sum()
    assert len(raw) == 120
    cutoff = next(k for k in range(4600, 4800)
                  if binomtest(k, 5000).proportion_ci(method="wilson").high >= .95)
    assert cutoff == 4720
    assert run.upper(4719/5000) < .95 <= run.upper(4720/5000)
    eligible = Counter()
    settings = Counter()
    primary_hits = {}
    for line in lines[1:121]:
        initial, blind, unit, size, scheme, *counts = line.split()
        b, n = float(blind), int(size)
        assert raw.pop((initial, b, unit, n, scheme)) == int(counts[0])
        if (initial, unit, n, scheme) == ("mark", "scene", 60, "strata"):
            primary_hits[b] = list(map(int, counts))
        for method, count in zip(METHODS, counts, strict=True):
            if int(count) >= cutoff:
                eligible[method] += 1
                for sample in (60, 48, 40, 30, 20):
                    if unit == "mark" or n == sample:
                        settings[method, initial, b, sample] += 1
    assert not raw
    for j, method in enumerate(METHODS):
        vals = [v for k, v in settings.items() if k[0] == method]
        expected = [eligible[method], 50-len(vals), vals.count(1), sum(v >= 2 for v in vals)]
        assert lines[122+j].split() == [method, *map(str, expected)]
    errors, v = map(np.stack, zip(*(primary(i) for i in range(296000, 301000))))
    cover = abs(errors) <= t.isf(.025, 29)*np.sqrt(v[:, None, :])
    for j, b in enumerate(RATES):
        assert cover[:, :, j].sum(0).tolist() == primary_hits[b]
        for k, method in enumerate(METHODS):
            x = errors[:, k, j]
            delta = cover[:, k, j].astype(int) - cover[:, 0, j]
            result = [x.mean(), np.linalg.norm(x)/np.sqrt(5000), cover[:, k, j].mean(),
                      delta.mean(), delta.std(ddof=1)/np.sqrt(5000)]
            label, rate, *values = lines[127+5*k+j].split()
            assert label == method and float(rate) == b
            assert np.allclose(result, list(map(float, values)), rtol=0, atol=5.1e-8)
    print("120 raw counts, 480 decisions and 20 primary rows agree, minimum hits", cutoff)


if __name__ == "__main__":
    main()
