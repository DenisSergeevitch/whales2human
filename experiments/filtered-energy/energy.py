"""Compare split pulses with single pulses matched before or after second differences."""

from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "readout-stages"))
import stages
from stages import base, readout

# Each listed arm is followed by its unrelated control. Arm zero is shared noise.
ARMS = {"split": 1, "raw": 3, "isolated": 5, "block": 7}
PREVIOUS_H = {10: [[.13021, 5.22461], [7.66602, 10.93750]],
              12.5: [[.96029, 5.84310], [8.91927, 12.36979]]}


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
    check_energy(x**2 + (y - 2*x)**2 + (x - 2*y)**2 + y**2, energy)
    # At gap three only the last and first filtered samples overlap.
    cross = np.where(gaps == 3, 2 * y[:, :-1] * x[:, 1:], 0.)
    isolated = energy.sum(axis=1)
    total = isolated + cross.sum(axis=1)
    scale = np.sqrt(total / isolated)
    amp = np.sqrt(energy / 6)
    check_energy(6 * amp**2, energy)

    signal = np.zeros((4, len(at), width))
    row = np.arange(len(at))[:, None]
    signal[0, row, i] = x
    signal[0, row, i + 1] = y
    signal[1, row, q] = np.sqrt(raw)
    signal[2, row, q] = amp
    signal[3, row, q] = amp * scale[:, None]
    measured = (np.diff(signal, n=2, axis=-1)**2).sum(axis=-1)
    check_energy(measured, [total, 6 * raw.sum(axis=1), isolated, total])
    stats = [at.size, cross.size, (cross > 0).sum(), len(at), (cross > 0).any(axis=1).sum(),
             cross.sum(), *measured.sum(axis=1), scale.max()]
    return signal, np.array(stats)


def schedule_signals(times, rate):
    width = int(120 * rate)
    # Retain the empty slot between the 32 early and 48 late blocks.
    signal = np.zeros((4, 81, width))
    summaries = []
    for marks, start in zip(times, (0, base.EARLY + 1), strict=True):
        rows = np.arange(start, start + len(marks))
        # Multiply before subtracting the block offset to preserve #4684 fractions.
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
    if (votes[:, :, :5] == .5).any():
        raise ValueError("unexpected #4684 tie")
    n = votes.shape[-2] * votes.shape[-1]
    for i, expected in zip((1, 3), PREVIOUS_H[rate], strict=True):
        h = gap(base.lead(votes[:, :, i].sum(axis=(-2, -1))))
        np.testing.assert_allclose(100 * h.mean(axis=0) / n, expected, rtol=0, atol=1e-5)
        for k, name in enumerate(stages.METHODS):
            m, d = base.summarize(votes[:, k, [0, i, i + 1]])
            for j in range(2):
                miss = i == 3 and name == "LN" and (rate == 12.5 or j == 0)
                if base.decide(m[:, :, j], d[:, :, j]) != ("yes", "no" if miss else "yes"):
                    raise ValueError("verdict differs from #4684")


def energy_report(rate, stats):
    for name, data in zip(("listed", "unrelated"), stats.transpose(1, 0, 2, 3), strict=True):
        marks, pairs, hits, blocks, affected, extra, *energies = data[..., :-1].sum(axis=(0, 1))
        print("Hz", rate, name, "overlaps", int(hits), "of", int(pairs), "pairs in",
              int(affected), "of", int(blocks), "blocks")
        print("cross %", f"{100 * extra / energies[0]:.7f}", "max scale", f"{data[..., -1].max():.8f}")
        print("mean D2 energy over", int(marks), "marks in split raw isolated block order",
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
    # Descriptive check added after scoring. Equal leads can hide changed choices.
    changed = votes[:, :, ARMS["isolated"]] != votes[:, :, ARMS["block"]]
    print("block vs isolated listed choices changed", changed.sum(), "of", changed.size,
          "first [run, method, fit, test, late, start]", np.argwhere(changed)[:1].tolist())
    counts = votes.sum(axis=(-2, -1))
    neutral = {name: all(base.neutral(p) for arm in (0, i + 1)
                         for p in counts[:, :, arm].mean(axis=0) / n)
               for name, i in ARMS.items()}
    measures = {"D": base.lead(counts), "E": base.lead(counts.swapaxes(-2, -1)),
                "center": counts[..., 0, 0], "shifted": counts[..., 1:, 0].mean(axis=-1)}
    for a, b in (("split", "isolated"), ("split", "block"), ("isolated", "raw"),
                 ("block", "isolated"), ("split", "raw")):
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


def run():
    results = {}
    for rate in readout.parent.RATES:
        scores, stats = simulate(rate)
        votes = base.credit(scores)
        replay(rate, votes)
        results[rate] = votes, stats
    print("#4684 split and raw match checked. LL NL LN NN, training first.")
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
