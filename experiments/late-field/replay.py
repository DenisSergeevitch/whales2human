"""Recompute the aggregate table from a permitted local copy of S130."""

import csv
import hashlib
from pathlib import Path
import sys
import numpy as np
from scipy import ndimage, signal
from scipy.io.wavfile import read

SHA = "8845db49dc93f85a4994c48af97a41d3b9b6bba0da34d954101bceda9f512b83"
SEEDS = np.array([17.63426171875, 17.7509921875, 17.978875, 18.5090859375])
OFFSETS = np.arange(-25, 31)
GATES = OFFSETS[:, None] * 256 + np.arange(256)


def delays(block, k):
    ref = block[k - 128 : k + 128, 0]
    shifts = [0]
    for ch in [1, 2]:
        samples = block[k - 218 : k + 218, ch]
        energy = np.convolve(samples**2, np.ones(256), mode="valid")
        similarity = np.correlate(samples, ref) / np.sqrt(
            (ref @ ref) * np.maximum(energy, 1e-8)
        )
        lag = int(np.argmax(similarity)) - 90
        candidate = block[k + lag - 128 : k + lag + 128, ch]
        centred = candidate - candidate.mean()
        baseline = ref - ref.mean()
        if (
            not (
                baseline @ centred
                >= 0.5 * np.linalg.norm(centred) * np.linalg.norm(baseline)
            )
            or not centred.any()
        ):
            return None
        shifts.append(lag)
    return np.array(shifts[1:])


def scores(block, k, shift):
    data = np.stack([block[k + GATES + off, j] for j, off in enumerate(shift)])
    unit = data / np.linalg.norm(data, axis=2, keepdims=True)
    return np.mean(
        [np.sum(unit[i] * unit[j], axis=1) for i, j in [(0, 1), (0, 2), (1, 2)]], axis=0
    )


def replay(path):
    with path.open("rb") as src:
        if hashlib.file_digest(src, "sha256").hexdigest() != SHA:
            raise ValueError("Different input version")
    rate, x = read(path, mmap=True)
    if rate != 256000 or x.shape != (24714720, 5) or x.dtype != np.int16:
        raise ValueError("Unexpected WAV layout")
    sos = signal.butter(4, [5000, 45000], fs=rate, btype="bandpass", output="sos")
    groups = {}
    exclusions = dict(total=0, edge=0, weak=0, middle=0)
    for start in range(0, len(x), 20 * rate):
        lo = max(0, start - rate)
        y = signal.sosfilt(
            sos, x[lo : start + 21 * rate, [0, 1, 4]].astype(float), axis=0
        )
        y[:, 2] *= -1
        power = ndimage.uniform_filter1d(y[:, 0] ** 2, 48)
        peaks = signal.find_peaks(
            np.sqrt(np.maximum(0, power)), height=1000, distance=6400
        )[0]
        for k in peaks:
            if not start <= lo + k < start + 20 * rate:
                continue
            exclusions["total"] += 1
            t = (lo + k) / rate
            if not 0.03 < t < len(x) / rate - 0.04:
                exclusions["edge"] += 1
                continue
            lag = delays(y, k)
            if lag is None:
                exclusions["weak"] += 1
                continue
            distance = np.linalg.norm(lag - [10, -48])
            if 10 < distance < 20:
                exclusions["middle"] += 1
                continue
            direction = "same" if distance <= 10 else "different"
            group = "after" if t >= 20.91 else "near" if t >= 17.3 else "before"
            if np.min(abs(t - SEEDS)) < 0.001:
                group = "four"
            groups.setdefault((direction, group), []).append(
                [scores(y, k, [0, -7, -32]), scores(y, k, [0, 10, -48])]
            )
    print(exclusions, file=sys.stderr)
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["gate", "split", "n", "late15", "primary15", "rank15", "best_ms"])
    for key, items in sorted(groups.items()):
        late, primary = np.mean(items, axis=0)
        if not np.isfinite([late, primary]).all():
            raise ValueError("Undefined score")
        out.writerow(
            [
                *key,
                len(items),
                f"{late[40]:.6f}",
                f"{primary[40]:.6f}",
                int(sum(late >= late[40])),
                OFFSETS[late.argmax()],
            ]
        )


if __name__ == "__main__":
    replay(Path(sys.argv[1]))
