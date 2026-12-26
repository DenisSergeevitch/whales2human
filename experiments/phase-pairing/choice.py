"""Try to recover the timing partner, including when we have taken it away."""

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import frontier  # noqa: E402
from arrivals import RATE, inputs  # noqa: E402

FREQUENCY = np.fft.rfftfreq(256, 1 / RATE)
BAND = (FREQUENCY >= 1750) & (FREQUENCY < 4500)
F = FREQUENCY[BAND]
DELAY = np.exp(2j * np.pi * F[:, None] * np.arange(-19, 20) / RATE) / len(F)


def cuts(audio, ticks):
    # Shape: link, displacement, front, receiver, sample
    out = np.zeros((len(ticks), 3, 2, 4, 80), dtype=np.int16)
    good = (ticks[:, 1] - ticks[:, 0] >= 80).all(axis=1)
    for i, marks in enumerate(ticks):
        ix = (
            marks[None, :, :, None]
            + np.array([0, -1221, 1221])[:, None, None, None]
            + np.arange(-40, 40)
        )
        if ix.min() < 0 or ix.max() >= len(audio):
            good[i] = False
            continue
        audio.seek(int(ix.min()))
        data = audio.read(int(np.ptp(ix)) + 1, dtype="int16")
        out[i] = data[ix - ix.min(), np.arange(4)[:, None]]
        good[i] &= out[i].min() > -32768 and out[i].max() < 32767
    print("links", len(out), "usable", sum(good))
    return out, good


def groups(ticks, time, good, width):
    rows = np.arange(len(ticks) - width + 1)[:, None] + np.arange(width)
    minute = np.floor(time / 60)
    centers = ticks[rows].reshape(len(rows), -1, 4)
    ok = np.ones(len(rows), bool)
    counts = [len(rows)]
    for test in (
        good[rows].all(axis=1),
        minute[rows[:, 0]] == minute[rows[:, -1]],
        (np.diff(time[rows], axis=1) <= 5).all(axis=1),
        (np.diff(np.sort(centers, axis=1), axis=1) >= 80).all(axis=(1, 2)),
    ):
        ok &= test
        counts.append(int(ok.sum()))
    print("group", width, "all usable minute gap disjoint", *counts)
    return rows[ok, 0]


def features(wave):
    x = (wave - wave.mean(axis=-1, keepdims=True)) * np.hanning(82)[1:-1]
    z = np.fft.rfft(x, n=256)[..., BAND]
    power = abs(z[:, 0]) ** 2
    bins = np.arange(1750, 4500, 250)
    select = (F[:, None] >= bins) & (F[:, None] < bins + 250)
    p = np.log1p(power @ select.astype(float)).mean(axis=2)
    level = p.mean(axis=-1, keepdims=True)
    u = np.arange(-5, 6)
    shape = p - level - (p @ u)[..., None] * u / (u @ u)
    phase = np.divide(z, abs(z), out=np.zeros_like(z), where=abs(z) > 0)
    return phase, level, shape


def agreement(z, r, s, i, j):
    """Pair r with s as a reference for pairing i with j."""
    product = z[r, 0].conj() * z[i, 0] * z[s, 1] * z[j, 1].conj()
    return (product @ DELAY).real.max(-1)


def replay(z, level, i):
    def wins(d):
        return float((d > 0).sum() + 0.5 * (d == 0).sum())

    scores = []
    for data in z.transpose(1, 0, 2, 3, 4):
        same = agreement(data, i, i, i + 1, i + 1)
        reverse = agreement(data, i, i + 1, i + 1, i)
        scores.append((same - reverse).mean(axis=1))
    d = level[i + 1, :, 0] - level[i, :, 0]
    volume = d[:, 0] * d[:, 1]
    print(
        "adjacent",
        len(i),
        "phase earlier later",
        *[wins(d) for d in scores],
        "level",
        wins(volume),
        "phase when level wrong",
        wins(scores[0][volume < 0]),
        "/",
        sum(volume < 0),
    )


def candidates(z, level, shape, i):
    mid = i + 2
    options = mid[:, None] + np.arange(-1, 2)

    def fit_phase(data):
        return (
            sum(
                agreement(data, ref[:, None], ref[:, None], mid[:, None], options)
                for ref in (i, i + 4)
            )
            / 2
        )

    def fit_level(x, ignore=False):
        base = (x[i] + x[i + 4]) / 2
        predicted = base[:, 1].copy()
        if not ignore:
            predicted += x[mid, 0] - base[:, 0]
        return -np.linalg.norm(x[options, 1] - predicted[:, None], axis=-1)

    full = fit_phase(z[:, 0])
    return {
        "phase": full.mean(-1),
        "level": fit_level(level),
        "shape": fit_level(shape),
        "late": fit_level(shape, ignore=True),
        "deep": full[..., 2:].mean(-1),
        "earlier": fit_phase(z[:, 1]).mean(-1),
        "later": fit_phase(z[:, 2]).mean(-1),
    }


def evaluate(scores, threshold):
    target = scores[:, 1:2]
    sides = scores[:, ::2]
    won = (target > sides).all(axis=1)
    right = ((target > sides) & (target > threshold)).sum(axis=1)
    wrong = ((sides > target) & (sides > threshold)).sum(axis=1)
    unique = sides[:, 0] != sides[:, 1]
    false = unique & (sides.max(axis=1) > threshold)
    return np.column_stack((won, right, wrong, 2 - right - wrong, false, unique))


def summary(values):
    return (len(values), *values.sum(axis=0).tolist())


def display(track, sample, all_data):
    starts, minutes, methods = sample
    print("track", track, "groups", len(starts), "minutes", len(set(minutes)))
    print("method cut n top right wrong abstain false always")
    reports = {}
    for name, scores in methods.items():
        # A different list from July is not an independent calibration date.
        training = np.concatenate(
            [
                other[name][:, ::2].max(axis=1)
                for k, (_, _, other) in all_data.items()
                if (k == 671) != (track == 671)
            ]
        )
        cut = (
            np.sort(training)[math.ceil(0.9 * len(training)) - 1]
            if len(training)
            else np.inf
        )
        result = reports[name] = evaluate(scores, cut)
        print(name, f"{cut:.6f}", *summary(result))
        if name == "phase":
            phase = result
    print("phase by minute: n top right wrong abstain false always")
    deleted = []
    for minute in np.unique(minutes):
        group = minutes == minute
        print("minute", minute, *summary(phase[group]))
        if not group.all():
            n, w, r, _, _, f, _ = summary(phase[~group])
            deleted.append((w / n, r / (2 * n), f / n))
    if deleted:
        print(
            "leave one out: top right false",
            *[f"{min(x):.4f}..{max(x):.4f}" for x in zip(*deleted)],
        )
    print("disjoint starts", *summary(phase[starts % 5 == 0]))
    if track == 306:
        print("without 19", *summary(phase[(starts > 19) | (starts + 4 < 19)]))
    # A single example using the strongest absent candidate, earliest tie.
    if len(starts):
        strength = methods["phase"][:, ::2].max(axis=1)
        i = strength.argmax()
        print(
            "strongest absent: start and left middle right",
            starts[i],
            *[f"{x:.6f}" for x in methods["phase"][i]],
        )

    frontier.report(starts, minutes, methods, reports)


def main(folder):
    data = {}
    for track, marks, audio in inputs(folder):
        ticks = np.rint(marks).astype(int)
        time = marks[:, 0, 1] / RATE
        wave, good = cuts(audio, ticks)
        z, level, shape = features(wave)
        replay(z, level, groups(ticks, time, good, 2))
        starts = groups(ticks, time, good, 5)
        minutes = np.floor(time[starts] / 60).astype(int)
        data[track] = starts, minutes, candidates(z, level, shape, starts)
    for k, v in data.items():
        display(k, v, data)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
