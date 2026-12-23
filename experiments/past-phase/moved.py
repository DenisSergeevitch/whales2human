"""Sensitivity to simulated beats on displaced tracks. See moved-plan.md."""

import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
import score

SHIFTS = [i for i in range(-10, 11) if abs(i) >= 2]
SIZES = np.array([0, 2, 3, 4, 10])


def gain_matrix(train, test):
    # Both ridge fits are linear in the target. Fit once to the observed
    # response, a unit cosine and a unit sine. Their linear combination
    # gives exactly the refit at any planted amplitude and offset.
    n = len(train)
    y, a, b, phase, _ = np.array(train + test).T
    x = np.column_stack((np.ones(len(y)), a, b))
    z = score.circle(2 * np.pi * phase)
    targets = np.column_stack((y, z))
    e = targets - x @ score.fit(x[:n], targets[:n], [0, 10, 10])
    z -= z[:n].mean(0)
    f = e - z @ score.fit(z[:n], e[:n], [50, 50])
    return e[n:].T @ e[n:] - f[n:].T @ f[n:]


def displaced(folder, day):
    tracks = {}
    for stamp, data, _ in score.minutes(folder, day, Counter()):
        seconds = int(stamp[:2]) * 3600 + int(stamp[2:4]) * 60 + int(stamp[4:])
        tracks[seconds] = check.tracked(*data.T)
    scenarios = []
    for shift in SHIFTS:
        blocks, used, total = [], 0, 0
        for t, receivers in tracks.items():
            senders = tracks.get(t + shift * 60, [])
            before = len(blocks)
            for train, test in check.pairs(senders, receivers):
                blocks.append(gain_matrix(train, test))
                total += len(test)
            used += len(blocks) > before
        print(day, shift, used, len(blocks), total, flush=True)
        scenarios.append((np.array(blocks).reshape(-1, 3, 3), total, used >= 10 and total >= 100))
    return scenarios


def simulate(days):
    rng = np.random.default_rng(1350)
    gains = []
    supported = 0
    for _ in range(1000):
        results, enough = [], True
        for day in days:
            matrices, total, ok = day[rng.integers(len(day))]
            enough &= ok
            if total:
                phi = rng.uniform(0, 2 * np.pi, len(matrices))
                # cos(phase + phi) = cos(phase) cos(phi) - sin(phase) sin(phi)
                c = np.outer(SIZES, np.cos(phi))
                s = np.outer(SIZES, -np.sin(phi))
                weights = np.stack((np.ones_like(c), c, s), axis=-1)
                results.append(np.einsum("spi,pij,spj->s", weights, matrices, weights) / total)
        supported += enough
        if len(results) == len(days):
            gains.append(results)
    print("complete", len(gains), "support", supported, "of 1000")
    if not gains:
        return
    overall = np.mean(gains, axis=1)
    print("ms mean_gain p05 p95 >=1 also_positive_every_day (counts of 1000)")
    for size, column, minimum in zip(SIZES, overall.T, np.min(gains, axis=1).T):
        meets = column >= 1
        lo, hi = np.percentile(column, [5, 95])
        print(size, f"{column.mean():.6f} {lo:.6f} {hi:.6f}", meets.sum(), (meets & (minimum > 0)).sum())


if __name__ == "__main__":
    print("date A_minus_B_min minutes directed_pairs forecasts")
    simulate([displaced(Path(sys.argv[1]), date) for date in score.DATES])
