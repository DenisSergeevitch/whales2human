"""T-3972 post-review check of the scale a fixed catalogue panel can detect."""
from collections import defaultdict
from pathlib import Path
import random
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score

TRIALS = 200


def cell_scores(x, amplitudes, rng):
    """Expand the variance contrast in the added coefficient, in ms."""
    n, m = x.shape
    i = np.arange(m) - (m - 1) / 2
    q = (i**2 - np.mean(i**2)) / 2
    fitted = x @ q / (q @ q)
    variance = np.var(fitted, ddof=1)
    w = np.zeros((m, m))
    for (a, b), coefficient in score.coefficients(m)[0].items():
        w[a, b] = w[b, a] = coefficient / 2
    assert abs(q @ w @ q - 1) < 1e-9
    assert np.max(np.abs(w.sum(axis=1))) < 1e-12

    z = rng.normal(size=(n, TRIALS))
    centered = x - x.mean(axis=0)
    noise = z - z.mean(axis=0)
    baseline = ((centered @ w) * centered).sum() / (n - 1)
    cross = (centered @ w @ q) @ noise / (n - 1)
    square = (noise * noise).sum(axis=0) / (n - 1)
    simulated = [baseline + 2*a*cross + a*a*square for a in amplitudes]
    # Directly recompute one trial per cell and scale using the original code.
    assert abs(baseline - score.estimates(x)[0]) < 1e-7
    invalid = []
    for a, batch in zip(amplitudes, simulated):
        gaps = x[:, None, :] + a*z[:, :, None]*q
        # Restore positive gaps by a call-specific constant, which w kills.
        lift = np.maximum(0, 1 - gaps.min(axis=2))
        invalid.append((lift > 0).sum())
        gaps += lift[:, :, None]
        assert gaps.min() >= 1 - 1e-10
        assert abs(batch[0] - score.estimates(gaps[:, 0, :])[0]) < 1e-7
        gaps -= gaps.mean(axis=0)
        direct = ((gaps @ w)*gaps).sum(axis=(0, 2))/(n-1)
        assert np.max(np.abs(batch - direct)) < 1e-7
    return variance, np.concatenate(([baseline], *simulated)), invalid


def gate(src, scores):
    """Apply the original unit, year and cell omissions to all draws at once."""
    days = defaultdict(list)
    for key in scores:
        days[key[0]].append(key)
    groups = defaultdict(list)
    for day in sorted(days):
        groups[score.unit(src, day)].append(day)
    weights = {d: sum(scores[k][0] for k in keys) for d, keys in days.items()}
    daily = {d: sum(scores[k][0]*scores[k][1] for k in keys) / weights[d]
             for d, keys in days.items()}
    names = sorted(groups)
    units = np.array([np.mean([daily[d] for d in groups[k]], axis=0) for k in names])
    u = len(names)
    years = sorted({k[:4] for k in names})
    assert u >= 10 and len(years) >= 2
    total = units.sum(axis=0)
    drop_unit = (total - units.max(axis=0)) / (u - 1)
    drop_year = np.min([units[[k[:4] != y for k in names]].mean(axis=0)
                        for y in years], axis=0)
    drop_cell = np.full_like(total, np.inf)
    for key, (weight, value) in scores.items():
        d = key[0]
        group = score.unit(src, d)
        other = groups[group]
        if weights[d] == weight:
            rest = total - units[names.index(group)]
            if len(other) == 1:
                omitted = rest / (u - 1)
            else:
                omitted = (rest + np.mean([daily[t] for t in other if t != d], axis=0)) / u
        else:
            correction = (daily[d] - value)*weight/(len(other)*(weights[d] - weight))
            omitted = (total + correction) / u
        drop_cell = np.minimum(drop_cell, omitted)

    sampler = random.Random(35233555)
    bootstrap = np.array([np.bincount([sampler.randrange(u) for _ in range(u)],
                                      minlength=u) for _ in range(10000)]) / u
    ci = np.quantile(bootstrap @ units, [.025, .975], axis=0)
    print("original, interval, minima", *(round(float(v), 6) for v in
          (total[0]/u, *ci[:, 0], drop_unit[0], drop_year[0], drop_cell[0])))
    return (ci[0] > 0) & (drop_unit > 0) & (drop_year > 0) & (drop_cell > 0)


def evaluate(src, path, amplitudes):
    _, accepted = score.eligible(Path(path), src)
    cells = defaultdict(list)
    for day, group, label, length, gaps in accepted:
        if src == "S02" and day in score.COARSE:
            continue
        cells[day, group, label, length].append(np.array(gaps)*1000)
    rng = np.random.default_rng(20261227)
    fitted, scores = {}, {}
    invalid = np.zeros(len(amplitudes), dtype=int)
    for key, calls in sorted(cells.items()):
        if len(calls) >= 2:
            variance, estimates, counts = cell_scores(np.asarray(calls), amplitudes, rng)
            fitted[key] = (len(calls), variance)
            scores[key] = (len(calls)-1, estimates)
            invalid += counts
    values = list(score.units(src, fitted, 1).values())
    print(src, "fitted variance and interval",
          *(round(float(v), 6) for v in (np.mean(values), *score.interval(values))))
    passed = gate(src, scores)
    n = sum(n for n, v in fitted.values())
    for j, a in enumerate(amplitudes):
        trials = passed[1+j*TRIALS:1+(j+1)*TRIALS]
        print("SD", a, "passes", trials.sum(), "of", TRIALS,
              "calls lifted to keep gaps at least 1 ms", invalid[j], "of", n*TRIALS)


if __name__ == "__main__":
    evaluate("S02", sys.argv[1], (4.8, 10, 15))
    evaluate("S01", sys.argv[2], (3.4, 10, 15))
