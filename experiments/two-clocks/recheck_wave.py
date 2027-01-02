"""Separate time domain code and float control checks. Inputs from raw archive, no research imports."""

import numpy as np
import scipy.signal as sig
import soundfile as sf
import sys
import json
import csv
import math
from pathlib import Path
from collections import Counter

base = Path(sys.argv[1])
folder = Path(sys.argv[2])
run = Path(sys.argv[3])
p = base / "experiments/ble-missing-middle"


def table(path):
    return list(csv.DictReader(path.open()))


m = table(base / "experiments/whale-minutes/recorders.csv")
records = {
    int(r["amar"].replace("AMAR", "")): r
    for r in m
    if r["recorder"] in ("BLE2018-384", "BLE2019-705")
}


def basis(d):
    r = records[d]
    a, b, c = [float(r[k]) * 160 / 1500 for k in ["x_cm", "y_cm", "up_cm"]]
    return np.array([[0.0, 0.0, c], [a, 0, 0], [0.0, 0.0, 0.0], [0.0, b, 0.0]])


filt = sig.butter(4, [2500 / 8000, 7200 / 8000], btype="bandpass", output="sos")
# Finite Fourier-series cardinal interpolation of a zero-padded 192-sample correlation,
# constructed from the real time-domain cross-correlation with no fast Fourier transform.
grid = np.linspace(-9, 9, 289)
distance = grid[:, None] - np.arange(-95, 96)
arg = distance * np.pi / 192
kernel = np.ones_like(arg)
nonzero = arg != 0
kernel[nonzero] = np.sin(192 * arg[nonzero]) / (192 * np.tan(arg[nonzero]))
tri = [(j, k) for j in range(4) for k in range(j + 1, 4)]


def single(d, s, t):
    x = sf.read(folder / f"AMAR{d}.{s}.flac", start=t - 3200, frames=6400)[0]
    y = sig.sosfiltfilt(filt, x, axis=0)
    anchors = basis(d)
    design = np.array([anchors[j] - anchors[i] for i, j in tri])
    out = []
    for mid in (24, 48):
        interval = slice(3200 - mid, 3296 - mid)
        samples = y[interval] * np.hanning(96)[:, None]
        norm = np.sqrt((samples * samples).sum(axis=0))
        corr = np.array(
            [
                np.correlate(samples[:, i], samples[:, j], "full") / (norm[i] * norm[j])
                for i, j in tri
            ]
        )
        real = kernel @ corr.T
        dt = grid[real.argmax(axis=0)]
        vec = np.linalg.inv(design.T @ design) @ design.T @ dt
        length = math.hypot(*vec)
        bad = (
            real.max(axis=0).min() < 0.4
            or abs(length - 1) >= 0.12
            or sum((design @ vec - dt) ** 2) > 1.5
        )
        bad = bad or np.max(x[interval]) >= 1 - 2**-23 or np.min(x[interval]) <= -1
        out.append(None if bad else vec / length)
    return out


records1 = [z for z in table(p / "cases.csv") if int(z["shift"]) == 0]
L = []
for line in (p / "echo-cases.txt").read_text().split("R-A R-B\n")[1].splitlines():
    if "/" in line or "-" in line:
        continue
    num, *t = map(int, line.split())
    r = records1[num - 1]
    if int(r["target"]) == 384:
        t = t[-2:] + t[:2]
    L.append(("close", num, r, t))
for r in table(p / "echo-pairs.csv"):
    t = [int(r[f"table_{k}_1"]) for k in ("a", "b", "c", "d")]
    L.append((r["reference"], int(r["pair"]), r, t))


def sep(p, q):
    return math.degrees(2 * math.asin(min(1, math.dist(p, q) / 2)))


ref = {(r["group"], r["index"]): r for r in json.loads((run / "corrected.json").read_text())}
deltas = []
n = Counter()
for k, i, r, t in L:
    rays = [
        single(384 if j < 2 else 705, r["file384" if j < 2 else "file705"], v)
        for j, v in enumerate(t)
    ]
    expect = ref[k, i]
    assert expect["ticks"] == t
    for slot, field in enumerate(["main", "center"]):
        present = all(r[slot] is not None for r in rays)
        assert present == (field in expect)
        if present:
            n[k, field] += 1
            out = [sep(rays[j][slot], rays[j + 1][slot]) for j in [0, 2]]
            deltas.extend(abs(x - y) for x, y in zip(out, expect[field]))
print("Time-domain peaks:", 4 * len(L), "agreement on all", len(L) * 2, "eligibility flags.", n)
print("Angle pairs tested", len(deltas), "max abs deviation deg", max(deltas))
assert max(deltas) < 1e-8
