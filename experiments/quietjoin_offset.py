"""T-789. Fit one common crop origin on the ten neighboring clips."""
from itertools import accumulate
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import maximum_filter1d
from numpy.lib.stride_tricks import sliding_window_view

sys.path.insert(0, str(Path(__file__).resolve().parent))
from recipient.clips import components
from quietjoin_edges import KNOWN, powers, SEC, wham
from quietjoin_rival import OLDER, candidates, orders


def curve(number, folder, gaps, grid):
    rate, data = wham.pcm(folder, number)
    power, check = powers(data, rate)
    radius = round(.002*rate)
    first = grid*rate
    offsets = np.cumsum([0, *gaps], dtype=np.int64)*rate
    # Nearest integer sample, with ties to even.
    centers = np.rint((first[:, None]+offsets)/SEC).astype(int)
    valid = (centers[:, 0] >= radius) & (centers[:, -1] + radius < len(data))
    x = power[:, 0]
    scale = np.median(x)+np.finfo(float).eps
    peaks = maximum_filter1d(x, size=2*radius+1)
    scores = np.full(len(grid), -np.inf)
    scores[valid] = np.log1p(peaks[centers[valid]]/scale).mean(axis=1)
    # Recheck frame positions with scalar rounding and explicit sliding maxima.
    other = check[:, 0]
    window = sliding_window_view(other, 2*radius+1)
    audit = []
    for t in accumulate(gaps, initial=0):
        pos = np.array([round((int(v)+t)*rate/SEC) for v in grid[valid]])
        peak = window[pos-radius].max(axis=1)
        audit.append(np.log1p(peak/(np.median(other)+np.finfo(float).eps)))
    np.testing.assert_allclose(scores[valid], np.mean(audit, axis=0), rtol=0, atol=1e-6)
    return scores


def main(table, folder):
    wham.check(folder)
    _, calls = candidates(table)
    controls = [i for i in range(488, 500) if i not in OLDER]
    for group in components(folder).values():
        if set(group) & set(range(488, 500)):
            print("PCM group", sorted(group))

    grid = np.arange(20, 9981, dtype=np.int64)*1000
    training = {i: curve(i, folder, calls[i+824], grid) for i in controls}
    locations = {}
    for drop in [None, *controls]:
        values = np.mean([v for i, v in training.items() if i != drop], axis=0)
        j = np.argmax(values)
        if not np.isfinite(values[j]):
            raise ValueError("No eligible origin")
        origin = int(grid[j])
        locations[drop] = origin
        print("omit", drop, "origin", origin/SEC, "score", round(values[j], 7))
    for i, key in OLDER.items():
        rate, data = wham.pcm(folder, i)
        x, z = powers(data, rate)
        radius = round(.002*rate)
        for start in sorted(set(locations.values())):
            if round((start+sum(calls[key]))*rate/SEC)+radius >= len(x):
                print(i, start/SEC, "abstain")
                continue
            answer = [orders(a, b, rate, calls[key], start) for a, b in zip(x.T, z.T)]
            print(i, start/SEC, *answer)
    for i, key in KNOWN.items():
        rate, data = wham.pcm(folder, i)
        x, z = powers(data, rate)
        print("first five", i, orders(x[:, 0], z[:, 0], rate, calls[key][:4]))


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
