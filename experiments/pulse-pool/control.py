"""Two single-channel comparison rules without a key or group labels."""

import itertools
import sys
from pathlib import Path

import numpy as np
from scipy.signal import firwin

t = np.abs(np.arange(-96, 160))
w = (1 + np.cos(np.pi * np.clip(t - 32, 0, 48) / 48)) / 2
b = firwin(33, [1800, 7200], window="hann", pass_zero=False, fs=16000)
p = list(itertools.permutations(range(6), 3))
headers = ["p" + "".join(map(str, k)) for k in p]


def filtered(packet):
    a = w * np.convolve(packet - packet[0], b, mode="same")
    z = np.linalg.norm(a)
    return a / z if z > 0 and np.isfinite(z) else np.zeros_like(a)


def evaluate(row):
    x = [filtered(packet) for packet in row[:, :, 2]]
    sims = np.array(
        [
            [np.max(np.abs(np.correlate(a, c, mode="full")[191:320])) for c in x[3:]]
            for a in x[:3]
        ]
    )
    ordered = np.mean(sims[np.arange(3)[None, :], np.array(p)], axis=1)
    subsets = {k: np.mean(sims[:, k]) for k in itertools.combinations(range(6), 3)}
    unordered = [subsets[tuple(sorted(k))] for k in p]
    return ordered, unordered


def main(bank, out):
    arr = np.load(bank, mmap_mode="r", allow_pickle=False)
    if arr.shape[1:] != (9, 256, 4):
        raise ValueError(arr.shape)
    with (
        (out / "ordered.tsv").open("w") as a,
        (out / "unordered.tsv").open("w") as bfile,
    ):
        for fd in (a, bfile):
            print("row", *headers, sep="\t", file=fd)
        for i, row in enumerate(arr):
            for r, fd in zip(evaluate(row), (a, bfile), strict=True):
                print(i, *(f"{v:.12f}" for v in r), sep="\t", file=fd)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: python control.py MASKED.npy OUT")
    main(sys.argv[1], Path(sys.argv[2]))
