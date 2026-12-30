"""Intervene on one neighbor in each shifted training read of T-2648."""

from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pulse-grid"))
import simulate as base
from score import unit

RATES = (10, 12.5)
OPS = ("D2", "I")
STEPS = (-2, 2, -5, 5)
ARMS = ("Full", "Drop", "Pair", "Focal", "Noise", "Unrelated")
RUNS = range(352, 384)


def windows(times, rate, step):
    at = times * rate
    i = np.floor(at).astype(int)
    # Eight raw samples cover five interpolated second differences.
    return i[..., None] + step + np.arange(-3, 5), (at - i)[..., None, None]


def read(raw, ix):
    if ix.min() < 0 or ix.max() >= len(raw):
        raise IndexError("read outside the record")
    return raw[ix]


def vectors(samples, fraction, op):
    series = np.diff(samples, 2, axis=-2) if op == "D2" else samples[..., 1:-1, :]
    x = series[..., :-1, :] * (1 - fraction) + series[..., 1:, :] * fraction
    if not np.isfinite(x).all():
        raise ValueError("nonfinite read")
    return unit(x.reshape(*x.shape[:-2], 15)).mean(axis=-2)


def interventions(raw, noise, ix, step):
    # The gap is at least three samples. No two planted supports coincide.
    center = ix[..., 3] - step
    neighbor = np.roll(center, -int(np.sign(step)), axis=1)
    neighbor[:, -1 if step > 0 else 0] = -2
    own = (ix == center[..., None]) | (ix == center[..., None] + 1)
    adjacent = (ix == neighbor[..., None]) | (ix == neighbor[..., None] + 1)
    full, empty = read(raw, ix), read(noise, ix)
    if abs(step) == 5 and own.any():
        raise ValueError("focal pulse in a five-sample read")
    yield full
    yield np.where(adjacent[..., None], empty, full)
    yield np.where((own | adjacent)[..., None], full, empty)
    yield np.where(own[..., None], full, empty)


def train(raw, noise, times, rate, step, op):
    def background(offset):
        ix, fraction = windows(times + offset, rate, step)
        return vectors(read(raw, ix), fraction, op)

    before, after = background(-17), background(17)
    ix, fraction = windows(times, rate, step)
    variants = (interventions(raw, noise, ix, step) if step and noise is not None
                else (read(raw, ix),))
    for samples in variants:
        central = vectors(samples, fraction, op)
        yield base.template(np.stack([central, before, after], axis=1))


def evaluate(raw, noise, listed, rate, op, steps):
    early, late = listed
    starts = np.stack((late[:, :-1], late[:, 1:]), axis=1)
    reversed_times = np.stack([base.reversed_gaps(t) for t in starts.reshape(-1, 48)])
    alternatives = np.stack((starts, reversed_times.reshape(starts.shape)), axis=2)
    ix, fraction = windows(alternatives, rate, 0)
    fixed = vectors(read(raw, ix), fraction, op)
    weights = np.stack([w for k in steps for w in train(raw, noise, early, rate, k, op)])
    scores = np.einsum("...i,wi->w...", fixed, weights)
    if not np.isfinite(scores).all():
        raise ValueError("nonfinite projection")
    return base.credit(scores)


def record(rep, rate, replay=False):
    listed = base.schedule(rep, 0)
    rng = np.random.default_rng([28122026, rep, int(2 * rate)])
    noise = rng.standard_normal((int(81 * 120 * rate), 3))
    full = base.plant(noise, listed, rate)
    if replay:
        return np.stack([evaluate(full, None, listed, rate, op, (0,))[0] for op in OPS])

    unrelated = base.plant(noise, base.schedule(rep, 1), rate)
    zero, shifted = [], []
    for op in OPS:
        a, b, c = [evaluate(raw, blank, listed, rate, op, (0, *STEPS))
                   for raw, blank in ((full, noise), (noise, None), (unrelated, None))]
        zero.append(np.stack([a[0], b[0], c[0]]))
        changed = a[1:].reshape(len(STEPS), 4, len(listed[1]), 2).swapaxes(0, 1)
        shifted.append(np.concatenate([changed, b[None, 1:], c[None, 1:]]))
    return np.stack(zero), np.stack(shifted)


def replay_parent():
    for rate, expected in zip(RATES, ([87.04427, 89.51823], [86.71875, 89.94141]), strict=True):
        votes = np.stack([record(r, rate, replay=True) for r in range(32)])
        pct = np.round(100 * votes.mean(axis=(0, 2, 3)), 5)
        if not np.array_equal(pct, expected):
            raise ValueError(f"#4653 replay failed at {rate} Hz: {pct}")
        print("#4653", rate, "D2 I", *pct)


def verdict(means, signs, lower):
    # Rows are arms, columns 2 and 5 samples, in percentage points.
    if np.any(np.abs(means[4:, 1] - 50) > 5):
        return "inconclusive"
    if (means[0, 1] >= 55 and means[0, 1] - means[0, 0] >= 5
            and means[0, 1] - means[1, 1] >= 5 and np.all(signs > 0)
            and np.all(lower > 0)):
        return "supported"
    return "unsupported"


def report(zero, votes):
    print("0 Full Noise Unrelated, %", np.round(100 * zero.mean(axis=(0, 2, 3)), 5),
          "ties", (zero == .5).sum(axis=(0, 2, 3)))
    # Pool sign counts before division so equal totals stay equal in each run.
    by_step = votes.sum(axis=(-2, -1))
    signed = 100 * by_step / (2 * base.LATE)
    totals = by_step.reshape(len(votes), len(ARMS), 2, 2).sum(axis=-1)
    values = 100 * totals / (4 * base.LATE)
    print("listed credit at 2 and 5, per arm, out of", len(votes) * 4 * base.LATE)
    print(totals.sum(axis=0))
    print("steps", *STEPS, "percent, ties and P(5)-P(2) [mean low high] pp")
    for j, name in enumerate(ARMS):
        print(name, np.round(signed[:, j].mean(0), 5), (votes[:, j] == .5).sum(axis=(0, 2, 3)),
              np.round(base.interval(values[:, j, 1] - values[:, j, 0]), 5))
    lower = []
    for a, b, j in ((0, 1, 0), (2, 3, 0), (2, 3, 1), (0, 1, 1), (0, 4, 1), (0, 5, 1)):
        interval = base.interval(values[:, a, j] - values[:, b, j])
        print(ARMS[a], "minus", ARMS[b], (2, 5)[j], np.round(interval, 5))
        if a == 0 and j == 1:
            lower.append(interval[1])
    d = values[:, 0, 1] - values[:, 1, 1]
    leave = (d.sum() - d) / (len(d) - 1)
    signs = (signed[:, 0, 2:] - signed[:, 1, 2:]).mean(0)
    print("Full minus Drop -5 +5", np.round(signs, 5), "positive runs", (d > 0).sum(),
          "omit", np.round([leave.min(), leave.max()], 5))
    worst = np.argmin(d)
    print("zero runs", (d == 0).sum(), "lowest run", RUNS[worst],
          "Full Drop at 5", *totals[worst, :2, 1])
    change = votes[:, 0, 2:] - votes[:, 1, 2:]
    for label, mask in (("gain", change == 1), ("loss", change == -1)):
        examples = np.argwhere(mask)
        if len(examples):
            r, s, row, start = examples[0]
            print(label, len(examples), "first run step row start",
                  RUNS[r], STEPS[2 + s], row + base.EARLY, start + 1)
        else:
            print(label, 0)
    print("tie transitions", (np.abs(change) == .5).sum(), "unchanged", (change == 0).sum())
    print("decision", verdict(values.mean(0), signs, np.array(lower)))


if __name__ == "__main__":
    replay_parent()
    for hz in RATES:
        zero, shifted = map(np.stack, zip(*(record(r, hz) for r in RUNS)))
        for j, operator in enumerate(OPS):
            print("runs 352-383 Hz", hz, operator)
            report(zero[:, j], shifted[:, j])
