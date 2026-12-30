"""Pair nearest-sample pulses with the original split pulses of T-2648."""

from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pulse-grid"))
import simulate as base

RATES = (10, 12.5)
LEVELS = (.5, .5 * np.sqrt(2 / 3))
PARENT_D = {10: [45.84961, 39.89258], 12.5: [41.97591, 34.27734]}


def replay(rate):
    scores = np.stack([base.simulate(r, rate) for r in range(base.REPEATS)])
    votes = base.credit(scores)
    m, d = base.summarize(votes)
    np.testing.assert_allclose(100 * d[:, 1].mean(axis=0), PARENT_D[rate], atol=1e-5, rtol=0)
    if np.any(votes == .5) or any(base.decide(m[:, :, j], d[:, :, j]) != ("yes", "yes")
                                  for j in range(2)):
        raise ValueError("split baseline differs from #4653")
    return scores


def locations(times, rate):
    at = np.concatenate([part.ravel() for part in times]) * rate
    i = np.floor(at).astype(int)
    u = at - i
    # Resolve a midpoint toward the later sample, including for even i.
    return i + (u >= .5), u


def plant(noise, indices, level):
    raw = noise.copy()
    np.add.at(raw[:, 0], indices, level)
    return raw


def additional(rep, rate):
    listed = base.schedule(rep, 0)
    sites = [locations(times, rate) for times in (listed, base.schedule(rep, 1))]
    rng = np.random.default_rng([28122026, rep, int(2 * rate)])
    noise = rng.standard_normal((int(81 * 120 * rate), 3))
    stats = [[.5 * np.maximum(u, 1 - u).mean(), .25 * (u**2 + (1 - u)**2).mean()]
             for _, u in sites]
    arms = []
    for level in LEVELS:
        for indices, _ in sites:
            raw = plant(noise, indices, level)
            # Only planting uses rounded indices. Read both arms at the listed times.
            arms.append([base.grid(d, rate, *listed) for d in (np.diff(raw, 2, axis=0), raw[1:-1])])
    if not np.isfinite(arms).all():
        raise ValueError("nonfinite nearest projection")
    return np.stack(arms), stats


def contrast(name, values):
    print(name, "pp", np.round(100 * base.interval(values), 5))


def compare(votes):
    """Listed pulses only, placement order split, nearest, lower."""
    m, d = base.summarize(votes)
    contrast("D nearest minus split", d[:, 1] - d[:, 0])
    contrast("D lower minus split", d[:, 2] - d[:, 0])
    contrast("D lower minus nearest", d[:, 2] - d[:, 1])
    for row, col in ((0, 0), (1, 2), (2, 1)):
        contrast(f"nearest minus split at {base.STEPS[row]} {base.STEPS[col]}",
                 m[:, 1, row, col] - m[:, 0, row, col])
    diff = votes[:, 1, 0, 0] - votes[:, 0, 0, 0]
    gains, losses = np.argwhere(diff == 1), np.argwhere(diff == -1)
    print("center changed, gains, losses, total", np.count_nonzero(diff), len(gains),
          len(losses), diff.size, "first gain/loss", gains[:1].tolist(), losses[:1].tolist())


def report(rate, scores, stats):
    print("Hz", rate, "mean split peak and energy, listed then unrelated")
    print(np.round(np.mean(stats, axis=0), 8))
    # Column 0 is shared noise. Each placement (split, nearest, lower)
    # contributes a pair of columns in listed, unrelated order.
    for name, index, level in zip(("nearest", "lower"), (3, 5), LEVELS, strict=True):
        print(name, "both schedules, peak and energy", round(level, 8), round(level**2, 8))
        base.report(rate, scores[:, [0, index, index + 1]])
    for j, op in enumerate(("D2", "I")):
        print("paired", rate, op, "mean and 95% interval")
        compare(base.credit(scores[:, [1, 3, 5], j]))


def run():
    split = {rate: replay(rate) for rate in RATES}
    print("#4653 split checked at both rates")
    for rate in RATES:
        extra, stats = zip(*(additional(r, rate) for r in range(base.REPEATS)))
        scores = np.concatenate([split[rate], np.stack(extra)], axis=1)
        report(rate, scores, stats)


if __name__ == "__main__":
    run()
