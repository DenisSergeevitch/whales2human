"""Sensitivity to the lag grid and bounds for arbitrary positions between samples."""

import math
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import choice as c  # noqa: E402
import confidence  # noqa: E402
import frontier  # noqa: E402

STEPS = (1, 2, 4, 8, 16, 32, 64)
ERROR = np.mean((2 * np.pi * c.F / c.RATE) ** 2) / (8 * 64**2) + 1e-10


def maxima(z, r, s, i, j):
    product = z[r, 0].conj() * z[i, 0] * z[s, 1] * z[j, 1].conj()
    rows = product.reshape(-1, len(c.F))
    out = np.empty((len(rows), len(STEPS)))
    offsets = np.arange(-19 * 64, 19 * 64 + 1)
    for a in range(0, len(rows), 128):
        batch = rows[a : a + 128]
        padded = np.zeros((len(batch), 129), complex)
        padded[:, c.BAND] = batch
        grid = np.fft.irfft(padded, n=256 * 64, norm="forward")[:, offsets] / (
            2 * len(c.F)
        )
        for k, step in enumerate(STEPS):
            out[a : a + len(batch), k] = grid[:, :: 64 // step].max(axis=1)
    curves = out.reshape(*product.shape[:-1], len(STEPS))
    assert np.max(abs(curves[..., 0] - c.agreement(z, r, s, i, j))) < 1e-10
    assert (np.diff(curves, axis=-1) >= 0).all()
    return curves.mean(axis=-2)


def moved_points(scores, favorable, width):
    up, down = (width, 0) if favorable else (0, width)
    for left, target, right in scores:
        for rival in (left, right):
            if target + up > rival + down:
                yield target + up, rival + down, 0
        high, low = max(left, right), min(left, right)
        if high + down > low + up:
            yield high + down, low + up, 1


def ceilings(s, minutes, width):
    groups = [s[minutes == m] for m in np.unique(minutes)]

    def limit(favorable):
        def solve(group):
            return confidence.boundary(
                moved_points(group, favorable, width), len(group)
            )

        return frontier.combine(groups, solve)

    lower, exact, upper = (
        limit(False),
        frontier.combine(groups, confidence.monotone),
        limit(True),
    )
    assert np.all(lower <= exact) and np.all(exact <= upper)
    cap = len(s) * 3 // 20
    print(
        "budget", cap, "monotone lower grid upper", lower[cap], exact[cap], upper[cap]
    )


def bounds(x, y, width=ERROR):
    return int(np.sum(x > y + width)), int(np.sum(x + width > y))


def report(k, all_data, width):
    starts, minutes, adj, values = all_data[k]
    calibration = np.concatenate(
        [
            a[:, ::2].max(axis=1)
            for m, (_, _, _, a) in all_data.items()
            if (m == 671) != (k == 671)
        ]
    )
    cut = np.sort(calibration, axis=0)[math.ceil(0.90 * len(calibration)) - 1]
    print("track", k, "adjacent", len(adj), "five", len(starts))
    print("grid per sample, adjacent wins, cutoff, top, right, wrong, abstain, false")
    for r, step in enumerate(STEPS):
        trial = c.evaluate(values[..., r], cut[r])
        wins = np.sum(adj[:, r] > 0) + 0.5 * np.sum(adj[:, r] == 0)
        print(step, wins, f"{cut[r]:.6f}", *trial.sum(axis=0)[:5])
    s = values[..., -1]
    target = s[:, 1]
    sides = s[:, ::2]
    high, low = sides.max(1), sides.min(1)
    print(
        "continuous: adjacent",
        *bounds(adj[:, -1], 0),
        "top",
        *bounds(target, high, width),
        "right",
        *bounds(target[:, None], np.maximum(sides, cut[-1]), width),
        "false",
        sum((high > low + width) & (high > cut[-1] + width)),
        sum(high + width > cut[-1]),
    )
    ceilings(s, minutes, width)
    print("finest grid: n top right wrong abstain false always")
    for minute in np.unique(minutes):
        print("minute", minute, *c.summary(trial[minutes == minute]))
    print("disjoint", *c.summary(trial[starts % 5 == 0]))
    if k == 306:
        print("without 19", *c.summary(trial[(starts > 19) | (starts + 4 < 19)]))


def main(folder):
    print("upper error including numerical allowance", f"{ERROR:.12f}")
    data, contrast = {}, {}
    for track, marks, audio in c.inputs(folder):
        ticks = np.rint(marks).astype(int)
        times = marks[:, 0, 1] / c.RATE
        wave, good = c.cuts(audio, ticks)
        z = c.features(wave)[0][:, 0]
        i = c.groups(ticks, times, good, 2)
        adj = maxima(z, i, i, i + 1, i + 1) - maxima(z, i, i + 1, i + 1, i)
        idx = c.groups(ticks, times, good, 5)
        j = idx[:, None]
        options = j + np.arange(1, 4)
        scores = sum(maxima(z, a, a, j + 2, options) for a in (j, j + 4)) / 2
        swapped = sum(maxima(z, a, options, j + 2, a) for a in (j, j + 4)) / 2
        minutes = np.floor(times[idx] / 60).astype(int)
        data[track] = idx, minutes, adj, scores
        contrast[track] = idx, minutes, adj, scores - swapped
    for track in data:
        report(track, data, ERROR)
    print("Subtract swapped agreement from each candidate score")
    for track in contrast:
        report(track, contrast, 2 * ERROR)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
