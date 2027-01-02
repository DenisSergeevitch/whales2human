"""Recount conditional signs from the published line pairs without importing score.py."""

import csv
import hashlib
import math
import sys
from decimal import Decimal
from pathlib import Path

import numpy as np
from scipy.io import loadmat

EXP = Path(__file__).resolve().parents[1]
# a rows, corresponding b row offset, opposing bearings under one constant clock
CASES = [
    ([2609, 2610, 2611, 2612], 91, (230, 5.8)),
    ([2616, 2621], 91, (197.4, 0)),
    ([2659, 2660, 2661, 2662, 2663], 70, (16.6, 156.1)),
    ([2665, 2668, 2670, 2672], 70, (283.4, 38.6)),
    ([2687, 2689, 2691, 2693, 2695], 70, (220.4, 72.8)),
    ([2697, 2699], 70, (228.3, 48.3)),
]


SAME_HISTORY = {2609: [(230, 5.8)], 2665: [(284.8, 292.8)], 2697: [(168.9, 338.9), (158.9, 0)]}


def read(data, file, key):
    path = data / file
    if (
        hashlib.sha256(path.read_bytes()).hexdigest() + "  " + key
        not in (EXP / "inputs.sha256").read_text().splitlines()
    ):
        raise ValueError(file)
    return path


def course(d, tag, ticks, stays):
    """Integrate as complex numbers. Rebuild a's compass from A, M and the stay."""
    t = ticks[0]
    if tag == "a":
        (row,) = [
            r
            for r in stays
            if r["tag"] == "sw15_091a"
            and float(r["from_s"]) * 10 <= t - 59
            and float(r["to_s"]) * 10 > t + 200
        ]
        axes = np.array([[float(row[k + "_" + i]) for i in "xyz"] for k in ("forward", "right", "up")])
        unit = []
        for j in range(t - 50, t + 200):
            x, y, z = axes @ d["A"][j]
            a, b, c = axes @ d["M"][j]
            h = math.hypot(y, z)
            north = (a * h - x * (b * y + c * z) / h) / math.hypot(x, h)
            east = (c * y - b * z) / h
            unit.append(complex(north, east) / math.hypot(north, east))
    else:
        unit = [complex(math.cos(x), math.sin(x)) for x in d["head"].flatten()[t - 50 : t + 200]]
    depth = [math.fsum(d["p"].ravel()[j - 9 : j + 1]) / 10 for j in ticks]
    return (
        np.array([0.05 * sum(unit[50 : 50 + j - t]) for j in ticks]),
        np.array(depth),
        0.01 * sum(unit[:50]),
        0.01 * sum(unit[70:120]),
    )


def main(data):
    with read(data, "codas.csv", "retag.csv").open(encoding="utf-8-sig") as f:
        rows = dict(enumerate(csv.DictReader(f), 2))
    with (EXP / "nose-axis/stays.csv").open() as f:
        stays = list(csv.DictReader(f))
    mats = [
        loadmat(read(data, name, "S06/" + name)) for name in ("sw15_091aprh10.mat", "sw15_091bprh10.mat")
    ]
    grid = np.exp(1j * np.radians(np.arange(3600) / 10))
    for ids, offset, bearings in CASES:
        times = [[Decimal(rows[i + k]["TsTo"]) for i in ids] for k in (0, offset)]
        a, b = [
            course(d, tag, [int(x * 10) for x in ts], stays) for d, tag, ts in zip(mats, "ab", times)
        ]
        distances = np.hypot(abs(10 * grid[:, None] + b[0] - a[0]), b[1] - a[1])
        lag = np.array([1500 * float(y - x) for x, y in zip(*times)])
        s = 1 if Decimal(rows[ids[0]]["Focal"]) else -1
        for direction in (s, -s):
            B, A = (b, a) if direction > 0 else (a, b)
            r = direction * lag - distances
            lo, hi = r[:, 0] - 1.5, r[:, 0] + 1.5
            fit = lo < hi
            for i in range(1, len(ids)):
                drift = 0.075 * float(times[0][i] - times[0][i - 1])
                lo = np.maximum(lo - drift, r[:, i] - 1.5)
                hi = np.minimum(hi + drift, r[:, i] + 1.5)
                fit &= lo < hi
            later = -direction * (grid.conj() * B[3]).real
            prior = -direction * (grid.conj() * B[2]).real
            caller = direction * (grid.conj() * A[3]).real
            for v in (later, prior, caller) if direction == s else (later,):
                if not v[fit].min() < 0 < v[fit].max():
                    raise ValueError(ids)
            if direction == s:
                i, j = (round(x * 10) for x in bearings)
                width = 3 - np.ptp(r[[i, j]])
                if not (width > 0 and later[i] < 0 < later[j]):
                    raise ValueError(bearings)
                for pair in SAME_HISTORY.get(ids[0], []):
                    k, l = (round(x * 10) for x in pair)
                    if not (
                        np.ptp(r[[k, l]]) < 3 and later[k] < 0 < later[l] and prior[k] * prior[l] > 0
                    ):
                        raise ValueError(pair)
                print(
                    ids[0],
                    "shared width m, later and prior m/s",
                    *(f"{v:.6f}" for v in (width, later[i], later[j], prior[i], prior[j])),
                )
    print("Both signs verified for 6/6 in all four comparisons")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
