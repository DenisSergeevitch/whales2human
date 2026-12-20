"""Measure a regular tetrahedron's effective scale from released reference signals."""

import csv
from math import sqrt

import numpy as np
from scipy import signal
from signals import HERE, verify
from tetra import FIR, RATE


def lag(pulse, section):
    corr = abs(signal.correlate(section, pulse, mode="valid", method="fft"))
    power = np.r_[0.0, np.cumsum(section**2)]
    local = power[len(pulse) :] - power[: -len(pulse)]
    corr /= np.sqrt(np.maximum(1e-30, local * (pulse @ pulse)))
    k = int(corr.argmax())
    if k in (0, len(corr) - 1) or corr[k] < 0.08:
        return None
    a, b, c = corr[k - 1 : k + 2]
    corr[max(k - 6, 0) : k + 7] = 0
    if b - corr.max() < 0.02 or a + c >= 2 * b:
        return None
    return k + (a - c) / (2 * (a + c - 2 * b))


def measure(x, expected, method):
    rows = []
    for i in range(10000, 90000, 10000):
        j = i + expected
        if method == "phones":
            width = 50
            template = x[1, j : j + 10000]
        else:
            width = 1500
            t = i + (RATE if method == "decoy" else 0)
            template = x[0, t : t + 10000]
        delays = [lag(template, ch[j - width : j + 10000 + width]) for ch in x[1:]]
        if None not in delays:
            rows.append(np.array(delays) - delays[0])
    if len(rows) < 4:
        return len(rows), None
    dt = np.median(rows, axis=0) / RATE
    return len(rows), sqrt(2) * np.linalg.norm(dt - dt.mean()) * 1470


def run(folder):
    values = {}
    with (HERE / "calibration.csv").open() as f:
        for row in csv.DictReader(f):
            name = row["file"]
            verify(folder / name, row["sha256"])
            channels = np.fromfile(folder / name, "<f4").reshape(5, 2 * RATE)
            x = np.array([np.convolve(y, FIR, mode="same") for y in channels], float)
            print(name, end="")
            for method in ("drive", "decoy", "phones"):
                n, length = measure(x, int(row["expected"]), method)
                print(f" {method} {n}/8", "NA" if length is None else f"{length:.5f} m", end="")
                if length is not None:
                    values.setdefault((row["recording"], row["station"], method), []).append(length)
            print()
    for k, v in sorted(values.items()):
        print(
            *k,
            len(v),
            "usable, medians at 1440, 1470, 1510 m/s",
            *(f"{np.median(v) * s / 1470:.5f}" for s in (1440, 1470, 1510)),
        )
