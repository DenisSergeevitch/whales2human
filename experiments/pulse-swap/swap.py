"""Swap the two amplitudes of a split pulse without moving any read."""

from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "readout-stages"))
import stages
from stages import base, readout

# Each listed arm is followed by its unrelated control. Arm zero is shared noise.
ARMS = {"original": 1, "swapped": 3, "block": 5, "free": 7}
# D and H in points for the original split in #4685, LL NL LN NN then H.
PREVIOUS = {
    10: [[45.84961, 43.97786, 44.10807, 44.12435, .13021],
         [39.89258, 35.77474, 40.99935, 37.12565, 5.22461]],
    12.5: [[41.97591, 41.69922, 42.65951, 42.31771, .96029],
           [34.27734, 30.55013, 36.39323, 33.00781, 5.84310]],
}


def check_energy(actual, expected):
    np.testing.assert_allclose(actual, expected, rtol=1e-12, atol=1e-12)


def pulses(at, width):
    """Rows contain mark positions in sample units within a padded block."""
    i = np.floor(at).astype(int)
    q = readout.nearest(at)
    gaps = np.diff(i, axis=1)
    if i.min() < 2 or i.max() + 3 >= width or gaps.min() < 3 or np.diff(q, axis=1).min() < 3:
        raise ValueError("invalid spacing or insufficient padding")
    u = at - i
    x, y = .5 * (1 - u), .5 * u
    raw = x**2 + y**2
    energy = 6 * raw - 8 * x * y
    # At gap three only the last and first filtered samples overlap.
    touch = gaps == 3
    before = np.where(touch, 2 * y[:, :-1] * x[:, 1:], 0.)
    after = np.where(touch, 2 * x[:, :-1] * y[:, 1:], 0.)
    check_energy(after - before, np.where(touch, .5 * np.diff(u, axis=1), 0.))
    free = np.ones_like(i, dtype=bool)
    free[:, :-1] &= ~touch
    free[:, 1:] &= ~touch

    isolated = energy.sum(axis=1)
    original = isolated + before.sum(axis=1)
    swapped = isolated + after.sum(axis=1)
    scale = np.sqrt(original / swapped)
    signal = np.zeros((4, len(at), width))
    row = np.arange(len(at))[:, None]
    for arm, a, b in ((0, x, y), (1, y, x),
                      (3, np.where(free, y, x), np.where(free, x, y))):
        check_energy(np.maximum(a, b), np.maximum(x, y))
        check_energy(a**2 + b**2, raw)
        check_energy(a**2 + (b - 2*a)**2 + (a - 2*b)**2 + b**2, energy)
        signal[arm, row, i] = a
        signal[arm, row, i + 1] = b
    signal[2] = signal[1] * scale[:, None]
    total = raw.sum(axis=1)
    check_energy((signal**2).sum(axis=-1), [total, total, total * scale**2, total])
    measured = (np.diff(signal, n=2, axis=-1)**2).sum(axis=-1)
    check_energy(measured, [original, swapped, original, original])
    stats = [at.size, free.sum(), touch.size, touch.sum(), len(at), touch.any(axis=1).sum(),
             before.sum(), after.sum(), *measured.sum(axis=1), scale.min(), scale.max()]
    return signal, np.array(stats)


def schedule_signals(times, rate):
    width = int(120 * rate)
    # Retain the empty slot between the 32 early and 48 late blocks.
    signal = np.zeros((4, 81, width))
    summaries = []
    for marks, start in zip(times, (0, base.EARLY + 1), strict=True):
        rows = np.arange(start, start + len(marks))
        # Multiply before subtracting the block offset to preserve #4685 fractions.
        local = rate * marks - rows[:, None] * width
        signal[:, rows], stats = pulses(local, width)
        summaries.append(stats)
    return signal.reshape(4, -1), np.stack(summaries)


def simulate(rate):
    runs, summaries = [], []
    for rep in range(base.REPEATS):
        times = base.schedule(rep, 0)
        noise = next(readout.records(rep, rate))
        listed, a = schedule_signals(times, rate)
        other, b = schedule_signals(base.schedule(rep, 1), rate)
        summaries.append([a, b])
        train, test, _ = readout.indices(*times, rate)
        inputs = rate, *times, train[0], test[:, :, :2]

        def score(raw):
            return np.stack([stages.grid(d, *inputs) for d in readout.operators(raw)])

        scores = [score(noise)]
        for pair in zip(listed, other, strict=True):
            for signal in pair:
                raw = noise.copy()
                raw[:, 0] += signal
                scores.append(score(raw))
        runs.append(np.moveaxis(np.stack(scores), 2, 0))
    # run, method, arm, operator, fit, test, block, start, alternative
    out = np.stack(runs)
    if not np.isfinite(out).all():
        raise ValueError("nonfinite projection")
    return out, np.array(summaries)


def gap(values):
    return values[:, 2] - values[:, 1]  # LN minus NL in credit counts


def replay(rate, votes):
    original = votes[:, :, :3]
    if (original == .5).any():
        raise ValueError("unexpected #4685 tie")
    m, d = base.summarize(original)
    means = d[:, :, 1].mean(axis=0)
    observed = np.column_stack([means.T, means[2] - means[1]])
    np.testing.assert_allclose(100 * observed, PREVIOUS[rate], rtol=0, atol=1e-5)
    for k in range(len(stages.METHODS)):
        for j in range(2):
            if base.decide(m[:, k, :, j], d[:, k, :, j]) != ("yes", "yes"):
                raise ValueError("verdict differs from #4685")


def energy_report(rate, stats):
    for name, data in zip(("listed", "unrelated"), stats.transpose(1, 0, 2, 3), strict=True):
        marks, free, pairs, hits, blocks, affected, c, new_c, *energies = data[..., :-2].sum(axis=(0, 1))
        print("Hz", rate, name, "gap three", int(hits), "of", int(pairs), "pairs in",
              int(affected), "of", int(blocks), "blocks, free", int(free), "of", int(marks))
        print("cross % original swapped", f"{100 * c / energies[0]:.7f}",
              f"{100 * new_c / energies[1]:.7f}", "scale min max",
              f"{data[..., -2].min():.8f}", f"{data[..., -1].max():.8f}")
        print("mean D2 energy per mark in original swapped block free order",
              *(f"{v / marks:.8f}" for v in energies))


def direction(interval, neutral):
    if not neutral:
        return "inconclusive"
    if interval[2] < 0:
        return "smaller"
    if interval[1] > 0:
        return "larger"
    return "unresolved"


def compare(votes):
    n = votes.shape[-2] * votes.shape[-1]
    counts = votes.sum(axis=(-2, -1))
    neutral = {name: all(base.neutral(p) for arm in (0, i + 1)
                         for p in counts[:, :, arm].mean(axis=0) / n)
               for name, i in ARMS.items()}
    measures = {"D": base.lead(counts), "E": base.lead(counts.swapaxes(-2, -1)),
                "center": counts[..., 0, 0], "shifted": counts[..., 1:, 0].mean(axis=-1)}
    old, new = ARMS["original"], ARMS["swapped"]
    for k, method in enumerate(stages.METHODS):
        print(method, "swapped minus original")
        for label in ("D", "center"):
            y = measures[label][:, k]
            print(label, stages.points(base.interval((y[:, new] - y[:, old]) / n)))
        diff = votes[:, k, new, 0, 0] - votes[:, k, old, 0, 0]
        gain, loss = np.argwhere(diff > 0), np.argwhere(diff < 0)
        print("center gains losses unchanged", len(gain), len(loss), (diff == 0).sum(),
              "first gain/loss", gain[:1].tolist(), loss[:1].tolist())

    for a, b in (("swapped", "original"), ("block", "original"),
                 ("block", "swapped"), ("free", "original")):
        print(a, "minus", b)
        for name, y in measures.items():
            x = gap(y[:, :, ARMS[a]] - y[:, :, ARMS[b]])
            ci = base.interval(x / n)
            print(name, "H", stages.points(ci), direction(ci, neutral[a] and neutral[b]))
            if name == "D":
                omit = (x.sum() - x) / ((len(x) - 1) * n)
                print("positive zero negative", (x > 0).sum(), (x == 0).sum(), (x < 0).sum(),
                      "omit", stages.points((omit.min(), omit.max())),
                      "first positive", np.flatnonzero(x > 0)[:1].tolist())

    # Added after scoring to compare the two swap rules directly.
    d = measures["D"]
    change = gap(d[:, :, new] - d[:, :, ARMS["free"]])
    print("Post hoc swapped minus free D H", stages.points(base.interval(change / n)))


def run():
    results = {}
    for rate in readout.parent.RATES:
        scores, stats = simulate(rate)
        votes = base.credit(scores)
        replay(rate, votes)
        results[rate] = votes, stats
    print("#4685 original split checked. LL NL LN NN, training first.")
    print("Matrices in percent, row order, fit and test 0 -1 +1. Contrasts in points, mean and 95% interval.")
    for rate, (votes, stats) in results.items():
        energy_report(rate, stats)
        for j, op in enumerate(("D2", "I")):
            for name, i in ARMS.items():
                print("Hz", rate, op, name)
                stages.report(votes[:, :, [0, i, i + 1], j])
            print("Hz", rate, op, "paired placements")
            compare(votes[:, :, :, j])


if __name__ == "__main__":
    run()
