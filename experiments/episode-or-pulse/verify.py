"""Independent direct-convolution checks for an optional blind run. No answer key."""

import csv
import sys
from itertools import permutations

import numpy as np
from scipy.signal import resample

ORDER = list(permutations(range(3)))
HEADER = ["row"] + [f"p{i}{j}{k}" for i, j, k in ORDER]


def reference(row):
    """Build the same packets via a windowed sinc and scalar linear convolutions."""
    if not np.isfinite(row).all():
        return None
    n = np.arange(-16, 17)
    f = (0.9 * np.sinc(0.9 * n) - 0.225 * np.sinc(0.225 * n)) * np.hanning(33)
    f /= f @ np.cos(2 * np.pi * n * 4500 / 16000)
    taper = np.ones(256)
    for k in range(256):
        d = abs(k - 96)
        if d > 32:
            taper[k] = np.cos(np.pi * (d - 32) / 96) ** 2 if d < 80 else 0
    z = np.zeros_like(row)
    for side in range(2):
        for slot in range(3):
            block = z[side, slot]
            for mic, x in enumerate(row[side, slot].T):
                block[:, mic] = np.convolve(x - x[0], f, "same") * taper
            power = np.linalg.norm(block)
            if power == 0:
                return None
            block /= power
    return z


def direct(z):
    """Explicit products, joint sample-domain correlations and fractional lags."""
    waves = np.empty((3, 3, 16, 511))
    for i, x in enumerate(z[0]):
        for j, y in enumerate(z[1]):
            waves[i, j] = [np.convolve(a, b) for a in x.T for b in y.T]
    norms = np.sqrt(np.sum(waves * waves, axis=(-2, -1)))
    if np.min(norms) == 0:
        return None
    cc = np.zeros((6, 3, 1024))
    for m, p in enumerate(ORDER):
        for edge, (i, j) in enumerate(((0, 1), (0, 2), (1, 2))):
            a, b = waves[i, p[j]], waves[j, p[i]]
            full = sum(np.correlate(v, u, "full") for u, v in zip(a, b))
            cc[m, edge, :1021] = full / (norms[i, p[j]] * norms[j, p[i]])
    return resample(cc, 4096, axis=-1)[..., 4 * (510 - 64) : 4 * (510 + 64) + 1]


def exhaustive(r):
    """Evaluate every allowed pair of shifts. Optimize the two signs analytically."""
    n = r.shape[-1]
    h = n // 2
    # Relative sign +1 has optimum |a+b|+c. Relative sign -1 gives |a-b|-c.
    highest = -np.inf
    b = r[1]
    windows = np.lib.stride_tricks.sliding_window_view(
        np.pad(r[2], (h, h), constant_values=np.nan), n
    )[::-1]
    for i in range(0, n, 48):
        a = r[0, i : i + 48, None]
        c = windows[i : i + 48]
        highest = max(highest, np.nanmax(abs(a + b) + c), np.nanmax(abs(a - b) - c))
    return highest / 3


def scores(row):
    z = reference(row)
    corr = None if z is None else direct(z)
    if corr is None:
        return np.zeros(6)
    return np.array([exhaustive(r) for r in corr])


def run(path, submission):
    data = np.load(path, mmap_mode="r", allow_pickle=False)
    assert data.shape[1:] == (2, 3, 256, 4)
    with open(submission, encoding="ascii") as f:
        lines = csv.reader(f, delimiter="\t")
        assert next(lines) == HEADER
        for i, (row, line) in enumerate(zip(data, lines, strict=True)):
            assert len(line) == 7 and int(line[0]) == i
            actual = np.asarray(line[1:], dtype=float)
            assert np.max(abs(actual - scores(row))) < 1e-10
    print("All submitted scores agree with direct convolution and full-grid search within 1e-10.")


if __name__ == "__main__":
    run(*sys.argv[1:])
